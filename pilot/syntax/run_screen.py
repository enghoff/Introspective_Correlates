"""Tokenizer preflight, guarded inference and raw-artifact audit for syntax v1."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
ROOT = PILOT.parent
sys.path[:0] = [str(HERE), str(PILOT), str(PILOT/'redesign'), str(PILOT/'tests')]
from screen import DATA, fingerprint, load, plan, replay, summarize, validate


def preflight(reader, scenarios):
    from continuations import encode_answer_pair
    from modeling import verify_prefix
    encoded = {}
    errors = []
    for item in plan(scenarios):
        natural, _ = reader.tokens(item['passage'])
        entries = []
        for view in item['views']:
            prefix = reader.render(item['passage'], view['question'])
            try:
                prompt, sequences, targets = encode_answer_pair(reader.tokenizer, prefix, view['candidates'])
                verify_prefix(natural, prompt)
                positions = list(range(len(prompt)-1, len(sequences[0])-1))
                entries.append(dict(tokens=sequences, targets=targets, positions=positions))
            except ValueError as error:
                errors.append(dict(row=item['id'], candidates=view['candidates'], error=str(error),
                                   lengths=[len(reader.tokenizer.encode(prefix+a, add_special_tokens=False))
                                            for a in view['candidates']]))
        encoded[item['id']] = dict(natural_tokens=natural, views=entries)
    if errors:
        raise ValueError(json.dumps(errors, indent=2))
    # Exact same answer strings must have exact same tails across paired arms
    # and their no-passage baseline, not merely match token lengths.
    for scenario in scenarios:
        reference = encoded[scenario['id']+'/baseline']['views']
        for arm in (0, 1):
            for a, b in zip(reference, encoded[f"{scenario['id']}/{arm}"]['views'], strict=True):
                if a['targets'] != b['targets']:
                    raise ValueError('Candidate token identity changed across contexts')
    return encoded


def verify_encoded(measured, item, encoded):
    expected = encoded[item['id']]
    if measured['natural_tokens'] != expected['natural_tokens'] or len(measured['scores']) != len(expected['views']):
        raise ValueError('Natural/question view layout differs from tokenizer preflight')
    for score, view in zip(measured['scores'], expected['views'], strict=True):
        if ([a['tokens'] for a in score['answers']] != view['tokens'] or
                [a['targets'] for a in score['answers']] != view['targets'] or
                any(a['positions'] != view['positions'] for a in score['answers'])):
            raise ValueError('Candidate ordering, token identity or causal position differs from preflight')


def read_rows(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()] if path.exists() else []


def audit(output):
    # No model imports, model load or inference is needed for reconstruction.
    import hashlib
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    manifest = json.loads((output/'manifest.json').read_text(encoding='utf-8'))
    signature = manifest['signature']
    assert signature['dataset_sha256'] == sha(DATA)
    assert signature['protocol_sha256'] == sha(ROOT/signature.get('protocol_relative', 'docs/syntax-screen-v1.md'))
    assert signature['planned_sha256'] == fingerprint(plan(load()))
    for relative, digest in signature['source_sha256'].items():
        current = ROOT/relative
        snapshot = output/'source-snapshot'/relative
        assert ((current.exists() and sha(current) == digest) or
                (snapshot.exists() and sha(snapshot) == digest)), relative
    assert sha(HERE/'screen.py') == signature['source_sha256']['pilot/syntax/screen.py']
    assert manifest['events_sha256'] == sha(output/'events.jsonl')
    assert signature['encoded_plan_sha256'] == sha(output/'encoded-plan.json')
    encoded = json.loads((output/'encoded-plan.json').read_text(encoding='utf-8'))
    rows = read_rows(output/'events.jsonl')
    for row in rows:
        verify_encoded(row, row['item'], encoded)
        if row['item']['repeat']:
            verify_encoded(row['repeat'], row['item'], encoded)
    rebuilt = summarize(rows, load())
    assert rebuilt == json.loads((output/'summary.json').read_text(encoding='utf-8'))
    return dict(artifact_consistent=True, **rebuilt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model-dir', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--preflight', action='store_true')
    parser.add_argument('--resume', action='store_true')
    parser.add_argument('--checkpoint', choices=('qwen05', 'qwen15'), default='qwen05')
    parser.add_argument('--audit', type=Path)
    args = parser.parse_args()
    if args.audit:
        print(json.dumps(audit(args.audit), indent=2))
        return 0
    if not args.model_dir or (not args.preflight and not args.output):
        parser.error('Provide --model-dir and --output or --preflight')
    scenarios = load()
    from fixture import controls
    controls()
    import resources
    resources.limit_threads()
    import torch
    from continuation_fixture import continuation_controls
    from continuations import score_answer_pair
    from filelock import FileLock
    from modeling import Reader, SEED
    from run import append_event, git, sha, write_json
    from checkpoints import build_signature, make_reader
    from transformers import AutoTokenizer
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(SEED)
    continuation_controls()
    reader = Reader.__new__(Reader)
    reader.tokenizer = AutoTokenizer.from_pretrained(args.model_dir, local_files_only=True, use_fast=True)
    encoded = preflight(reader, scenarios)
    encoded_bytes = (json.dumps(encoded, indent=2, allow_nan=False)+'\n').encode()
    print(f'Tokenizer preflight passed for {len(encoded)} rows and 216 views.', flush=True)
    if args.preflight:
        return 0
    protocol = ROOT/('docs/syntax-screen-capacity-v1.md' if args.checkpoint == 'qwen15' else 'docs/syntax-screen-v1.md')
    if not protocol.is_file():
        raise ValueError('Freeze reviewed screen protocol before inference')
    guard = resources.start_guard()
    import hashlib
    import shutil
    profile = build_signature(args.model_dir, args.checkpoint)
    profile.update(dataset_sha256=sha(DATA), protocol_sha256=sha(protocol), precision='bfloat16',
                   planned_sha256=fingerprint(plan(scenarios)),
                   protocol_relative=protocol.relative_to(ROOT).as_posix(),
                   encoded_plan_sha256=hashlib.sha256(encoded_bytes).hexdigest(),
                   patch_layers_zero_indexed=[], patch_width=None, probe_layer_zero_indexed=None)
    profile['source_sha256'].update({p.relative_to(ROOT).as_posix(): sha(p) for p in
        [*HERE.glob('*.py'), PILOT/'redesign/continuations.py', PILOT/'tests/continuation_fixture.py']})
    profile = json.loads(json.dumps(profile))
    if args.checkpoint == 'qwen15':
        reference = Path('D:/ic-data/syntax-v1-qwen05')
        if audit(reference)['passed']:
            raise ValueError('Larger-model branch requires the frozen 0.5B screen failure')
        prior = json.loads((reference/'manifest.json').read_text(encoding='utf-8'))
        for key in ('dataset_sha256', 'planned_sha256', 'encoded_plan_sha256'):
            if profile[key] != prior['signature'][key]:
                raise ValueError('Capacity comparison changed data, plan or encoded inputs')
        for name in ('tokenizer.json', 'tokenizer_config.json'):
            if profile['model_files_sha256'][name] != prior['signature']['model_files_sha256'][name]:
                raise ValueError('Capacity comparison changed tokenizer files')
        profile['comparison_reference_events_sha256'] = prior['events_sha256']
    if not args.resume:
        args.output.mkdir(parents=True, exist_ok=False)
    with FileLock(str(args.output/'.run.lock'), timeout=0):
        event_path = args.output/'events.jsonl'
        manifest_path = args.output/'manifest.json'
        rows = read_rows(event_path)
        validate(rows, scenarios, complete=False)
        manifest = dict(signature=profile, attempts=[])
        if args.resume:
            manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
            if manifest['signature'] != profile or 'events_sha256' in manifest:
                raise ValueError('Resume requires an incomplete matching run')
        manifest['attempts'].append(dict(commit=git('rev-parse', 'HEAD'), status=git('status', '--porcelain'),
            utc=datetime.now(timezone.utc).isoformat(), arguments=sys.argv, completed_before=len(rows)))
        manifest['tokenizer'] = dict(chat_template=reader.tokenizer.chat_template,
                                    tokenizer_class=type(reader.tokenizer).__name__)
        write_json(manifest_path, manifest)
        (args.output/'encoded-plan.json').write_bytes(encoded_bytes)
        for relative in profile['source_sha256']:
            destination = args.output/'source-snapshot'/relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            if destination.exists() and sha(destination) != profile['source_sha256'][relative]:
                raise ValueError('Measured source snapshot changed')
            shutil.copy2(ROOT/relative, destination)
        started = time.monotonic()
        reader = make_reader(args.model_dir, args.checkpoint)

        def measure(item):
            scores = []
            for view in item['views']:
                value = score_answer_pair(reader, reader.render(item['passage'], view['question']), view['candidates'])
                scores.append(dict(view=view, **value))
            measured = dict(natural_tokens=reader.tokens(item['passage'])[0], scores=scores)
            verify_encoded(measured, item, encoded)
            return measured

        for item in plan(scenarios)[len(rows):]:
            row = dict(item=item, **measure(item))
            if item['repeat']:
                row['repeat'] = measure(item)
                row['replay'] = replay(row, row['repeat'], item)
            append_event(event_path, row)
            rows.append(row)
            print(f"{len(rows)}/36 {item['id']}", flush=True)
        result = summarize(rows, scenarios)
        manifest.update(events_sha256=sha(event_path), elapsed_seconds=time.monotonic()-started,
                        resources=guard.read(), analysis=f'python pilot/syntax/run_screen.py --audit {args.output}')
        write_json(args.output/'summary.json', result)
        write_json(manifest_path, manifest)
        print(json.dumps(result, indent=2))
        return 0 if result['passed'] else 2


if __name__ == '__main__':
    sys.exit(main())
