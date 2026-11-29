"""Run the v3 assignment instrument; no manipulation or self-report collection."""

import argparse
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
PILOT = HERE.parents[1]
ROOT = PILOT.parent
sys.path[:0] = [str(HERE), str(PILOT), str(PILOT / 'redesign'), str(PILOT / 'tests')]

from local_ledger import fingerprint, plan, summarize, validate_ledger, replay
from stimuli import DATA, load_families, preflight


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model-dir', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--resume', action='store_true')
    parser.add_argument('--preflight', action='store_true')
    parser.add_argument('--analyze', type=Path)
    args = parser.parse_args()
    families = load_families()
    if args.analyze:
        rows = [json.loads(line) for line in args.analyze.read_text(encoding='utf-8').splitlines()]
        print(json.dumps(summarize(rows, families), indent=2))
        return 0
    if not args.model_dir or (not args.preflight and not args.output):
        parser.error('Provide --model-dir and --output (or --preflight)')
    from ledger_fixture import controls
    from decision_fixture import test_crossed_scores
    from audit import audit
    if audit()['planned_ledger_sha256'] != '32cbc4d18bdb305ccf4b4715c854f60201e2ffb5fda4732230d6a1b9c11bb9a1':
        raise ValueError('Rendered ledger differs from the pre-inference truth audit')
    controls()
    test_crossed_scores()
    import resources
    resources.limit_threads()
    import torch
    from continuation_fixture import continuation_controls
    from continuations import score_answer_pair
    from filelock import FileLock
    from modeling import Reader, PROBE_LAYER, SEED, probe_score
    from run import append_event, git, sha, signature, write_json
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(SEED)
    continuation_controls()
    # Exercise probe degeneracy without loading weights.
    vector, other = torch.tensor([1., 0.]), torch.tensor([0., 1.])
    assert probe_score(vector, (vector, vector))['sense'] is None
    assert probe_score(vector, (vector, other))['sense'] == 0
    assert probe_score(other, (vector, other))['sense'] == 1
    preflight(args.model_dir)
    if args.preflight:
        return 0
    protocol = ROOT / 'docs/p4-instrument-v3.md'
    if not protocol.is_file():
        raise ValueError('Freeze the reviewed protocol before inference')
    guard = resources.start_guard()
    profile = signature(args.model_dir, 'cpu', None)
    profile.update(precision='bfloat16', dataset_sha256=sha(DATA), protocol_sha256=sha(protocol),
                   planned_ledger_sha256=fingerprint(plan(families)), patch_layers_zero_indexed=[], patch_width=None)
    profile['source_sha256'].update({p.relative_to(ROOT).as_posix(): sha(p) for p in
                                    [*HERE.glob('*.py'), PILOT/'redesign/continuations.py', PILOT/'tests/continuation_fixture.py']})
    profile = json.loads(json.dumps(profile))
    if not args.resume:
        args.output.mkdir(parents=True, exist_ok=False)
    events = args.output / 'events.jsonl'
    manifest_path = args.output / 'manifest.json'
    with FileLock(str(args.output / '.run.lock'), timeout=0):
        rows = [json.loads(x) for x in events.read_text(encoding='utf-8').splitlines()] if events.exists() else []
        validate_ledger(rows, families, complete=False)
        manifest = dict(signature=profile, attempts=[], analysis=f'python pilot/redesign/v3/qualify.py --analyze {events}')
        if args.resume:
            manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
            if manifest['signature'] != profile or 'events_sha256' in manifest:
                raise ValueError('Resume requires unfinished output with identical fingerprints')
        manifest['attempts'].append(dict(commit=git('rev-parse', 'HEAD'), status=git('status', '--porcelain'),
                                         arguments=sys.argv, completed_before=len(rows)))
        write_json(manifest_path, manifest)
        started = time.monotonic()
        reader = Reader(args.model_dir, 'cpu', dtype=torch.bfloat16)
        # Store tokenizer identity in the manifest without changing resume signature.
        manifest['tokenizer'] = dict(chat_template=reader.tokenizer.chat_template,
                                    tokenizer_class=type(reader.tokenizer).__name__)
        prototypes = {}
        prototype_hashes = {}
        anchor_record = {}
        for family in families:
            anchors = [[text for phase in ('early', 'late') for text in family['anchors'][phase][sense]]
                       for sense in (0, 1)]
            values = reader.prototypes(anchors)
            prototypes[family['word']] = values
            saved = [x.detach().cpu().tolist() for x in values]
            prototype_hashes[family['word']] = fingerprint(saved)
            anchor_record[family['word']] = dict(texts=anchors, prototypes=saved,
                                                prototype_sha256=prototype_hashes[family['word']])
        prototype_path = args.output/'prototypes.json'
        if prototype_path.exists() and json.loads(prototype_path.read_text(encoding='utf-8')) != anchor_record:
            raise ValueError('Recomputed prototypes differ from the interrupted run')
        write_json(prototype_path, anchor_record)

        def measure(item):
            passage = item['passage']
            ids, _ = reader.tokens(passage)
            if reader.tokenizer.decode(ids[-1:]) != '.':
                raise ValueError('Probe extraction must be a terminal period')
            captured, _, _ = reader.forward(ids, capture={PROBE_LAYER: (-1,)})
            family = next(f for f in families if f['word'] == item['family'])
            answers = [[score_answer_pair(reader, reader.render(passage, question), pair)
                        for pair in family['answers']] for question in item['questions']]
            return dict(natural_tokens=ids, probe_index=len(ids)-1,
                        probe=probe_score(captured[PROBE_LAYER][0], prototypes[item['family']]),
                        prototype_sha256=prototype_hashes[item['family']], answers=answers,
                        raw_nats=[[v['margin_nats'] for v in stem] for stem in answers])

        planned = plan(families)
        for item in planned[len(rows):]:
            row = dict(**item, **measure(item))
            if item['kind'] == 'null':
                row['repeat'] = measure(item)
                row['replay'] = replay(row, row['repeat'])
            append_event(events, row)
            rows.append(row)
            print(f"{len(rows)}/{len(planned)} {item['id']}", flush=True)
        result = summarize(rows, families)
        manifest.update(events_sha256=sha(events), prototypes_sha256=sha(args.output/'prototypes.json'),
                        elapsed_seconds=time.monotonic()-started, resources=guard.read())
        write_json(args.output/'summary.json', result)
        write_json(manifest_path, manifest)
        print(json.dumps(result, indent=2))
        return 0 if result['passed'] else 2


if __name__ == '__main__':
    sys.exit(main())
