"""Preflight, guarded execution and token-bound audit for the readout diagnostic."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
ROOT = PILOT.parent
PROTOCOL = ROOT/'docs/syntax-readout-diagnostic-v1.md'
LIVE_AUDIT_SOURCES = frozenset((
    'pilot/syntax/run_readout.py', 'pilot/syntax/readout.py', 'pilot/syntax/screen.py',
    'pilot/modeling.py', 'pilot/redesign/continuations.py'))
sys.path[:0] = [str(HERE), str(PILOT), str(PILOT/'redesign'), str(PILOT/'tests')]
from readout import DATA, MAX_TOKENS, PRIMARY, greedy, load, plan, strict_loads, summarize, validate_row
from screen import fingerprint


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()


def preflight(reader, scenarios):
    from continuations import encode_answer_pair
    from modeling import verify_prefix
    encoded = {}
    for item in plan(scenarios):
        natural, _ = reader.tokens(item['passage'])
        entries = []
        prompts = []
        for view in item['views']:
            rendered = reader.render(item['passage'], view['question'])
            prompt, sequences, targets = encode_answer_pair(reader.tokenizer, rendered, view['candidates'])
            verify_prefix(natural, prompt)
            entries.append(dict(tokens=sequences, targets=targets,
                                positions=list(range(len(prompt)-1, len(sequences[0])-1))))
            prompts.append(prompt)
        if prompts[0] != prompts[1] or prompts[2] != prompts[3] or len({tuple(prompts[i]) for i in PRIMARY}) != 4:
            raise ValueError('Unique-prompt layout differs from planned answer-form sharing')
        encoded[item['id']] = dict(natural_tokens=natural, views=entries)
    for scenario in scenarios:
        a, b = [encoded[f"{scenario['id']}/{arm}"] for arm in (0, 1)]
        if any(x['targets'] != y['targets'] for x, y in zip(a['views'], b['views'], strict=True)):
            raise ValueError('Candidate token identities changed across passage arms')
    eos = reader.tokenizer.eos_token_id
    if type(eos) is not int or eos < 0:
        raise ValueError('Expected one explicit tokenizer EOS ID')
    return encoded, eos


def validate_decoding(measured, tokenizer, eos):
    for output in measured['generation']:
        tokens = output['generated_tokens']
        visible = tokens[:-1] if output['stop'] == 'eos' else tokens
        if (output['raw_text'] != tokenizer.decode(tokens, skip_special_tokens=False) or
                output['text'] != tokenizer.decode(visible, skip_special_tokens=False)):
            raise ValueError('Recorded answer text differs from raw token decoding')
        if output['stop'] == 'eos' and (not tokens or tokens[-1] != eos):
            raise ValueError('EOS decoding mismatch')


def measure(reader, item, encoded, eos):
    from continuations import score_answer_pair
    measured = dict(natural_tokens=reader.tokens(item['passage'])[0], scores=[], generation=[])
    for view in item['views']:
        measured['scores'].append(dict(view=view, **score_answer_pair(
            reader, reader.render(item['passage'], view['question']), view['candidates'])))
    for index in PRIMARY:
        expected = encoded[item['id']]['views'][index]
        prompt = expected['tokens'][0][:-len(expected['targets'][0])]
        relevant = (index, index+1) if index < 4 else (index,)
        first = [answer['targets'][0] for other in relevant
                 for answer in measured['scores'][other]['answers']]
        measured['generation'].append(greedy(reader, prompt, first, eos))
    return measured


def audit(output):
    """No weights or model inference: reconstruct text with the pinned tokenizer."""
    manifest = strict_loads((output/'manifest.json').read_text(encoding='utf-8'))
    signature = manifest['signature']
    if not LIVE_AUDIT_SOURCES.issubset(signature['source_sha256']):
        raise ValueError('Missing executable audit source identities')
    for relative, digest in signature['source_sha256'].items():
        current, snapshot = ROOT/relative, output/'source-snapshot'/relative
        if relative in LIVE_AUDIT_SOURCES and (not current.is_file() or sha(current) != digest):
            raise ValueError(f'Live audit dependency differs from measured source: {relative}')
        if not ((current.is_file() and sha(current) == digest) or
                (snapshot.is_file() and sha(snapshot) == digest)):
            raise ValueError(f'Measured source is unavailable: {relative}')
    if (sha(HERE/'readout.py') != signature['source_sha256']['pilot/syntax/readout.py'] or
            sha(DATA) != signature['dataset_sha256'] or sha(PROTOCOL) != signature['protocol_sha256'] or
            fingerprint(plan(load())) != signature['planned_sha256'] or
            sha(output/'encoded-plan.json') != signature['encoded_plan_sha256'] or
            sha(output/'events.jsonl') != manifest['events_sha256']):
        raise ValueError('Source, protocol, plan or artifact hash mismatch')
    model_dir = Path(manifest['model_dir'])
    for name in ('tokenizer.json', 'tokenizer_config.json'):
        if sha(model_dir/name) != signature['model_files_sha256'][name]:
            raise ValueError('Tokenizer source hash changed')
    from transformers import AutoTokenizer
    from modeling import Reader
    reader = Reader.__new__(Reader)
    reader.tokenizer = AutoTokenizer.from_pretrained(model_dir, local_files_only=True, use_fast=True,
                                                    trust_remote_code=False)
    encoded = strict_loads((output/'encoded-plan.json').read_text(encoding='utf-8'))
    rebuilt_encoded, eos = preflight(reader, load())
    if encoded != rebuilt_encoded or eos != signature['generation']['eos_token_id']:
        raise ValueError('Pinned tokenizer does not reproduce the measured layout')
    rows = [strict_loads(line) for line in (output/'events.jsonl').read_text(encoding='utf-8').splitlines()]
    for row in rows:
        validate_decoding(row, reader.tokenizer, eos)
        if row['item']['repeat']:
            validate_decoding(row['repeat'], reader.tokenizer, eos)
    rebuilt = summarize(rows, load(), encoded, eos)
    if rebuilt != strict_loads((output/'summary.json').read_text(encoding='utf-8')):
        raise ValueError('Saved summary differs from raw reconstruction')
    return dict(artifact_consistent=True, decoded_text_bound=True, finite_numeric_fields=True, **rebuilt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model-dir', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--preflight', action='store_true')
    parser.add_argument('--audit', type=Path)
    args = parser.parse_args()
    if args.audit:
        result = audit(args.audit)
        print(json.dumps({k: result[k] for k in ('artifact_consistent', 'decoded_text_bound',
                                                'finite_numeric_fields', 'decision', 'totals')}, indent=2))
        return 0
    if not args.model_dir or (not args.preflight and not args.output):
        parser.error('Provide --model-dir and --output or --preflight')
    import resources
    resources.limit_threads()
    import torch
    from readout_fixture import controls, generation_controls
    from continuation_fixture import continuation_controls
    from checkpoints import build_signature, make_reader
    from filelock import FileLock
    from modeling import Reader, SEED
    from run import append_event, write_json
    from transformers import AutoTokenizer
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(SEED)
    controls()
    generation_controls()
    continuation_controls()
    scenarios = load()
    reader = Reader.__new__(Reader)
    reader.tokenizer = AutoTokenizer.from_pretrained(args.model_dir, local_files_only=True, use_fast=True,
                                                    trust_remote_code=False)
    encoded, eos = preflight(reader, scenarios)
    encoded_bytes = (json.dumps(encoded, indent=2, allow_nan=False)+'\n').encode()
    print(f'Tokenizer preflight passed: 12 endpoints, 72 candidate views, 48 unique generation prompts; EOS {eos}.', flush=True)
    if args.preflight:
        return 0
    if not PROTOCOL.is_file():
        raise ValueError('Freeze diagnostic protocol before model inference')
    if git('status', '--porcelain'):
        raise ValueError('Commit the exact executable snapshot before inference')
    guard = resources.start_guard()
    started = guard.started
    signature = build_signature(args.model_dir, 'qwen15')
    signature.update(dataset_sha256=sha(DATA), protocol_sha256=sha(PROTOCOL),
                     planned_sha256=fingerprint(plan(scenarios)),
                     encoded_plan_sha256=hashlib.sha256(encoded_bytes).hexdigest(),
                     generation=dict(max_new_tokens=MAX_TOKENS, eos_token_id=eos, do_sample=False,
                                     use_cache=False, tie_rule='lowest_token_id', implementation='Reader.forward'))
    signature['source_sha256'].update({p.relative_to(ROOT).as_posix(): sha(p) for p in
        (HERE/'readout.py', HERE/'readout_fixture.py', HERE/'run_readout.py', HERE/'screen.py',
         HERE/'fixture.py', HERE/'checkpoints.py', PILOT/'redesign/continuations.py',
         PILOT/'tests/continuation_fixture.py')})
    signature = json.loads(json.dumps(signature))
    args.output.mkdir(parents=True, exist_ok=False)
    with FileLock(str(args.output/'.run.lock'), timeout=0):
        manifest = dict(signature=signature, commit=git('rev-parse', 'HEAD'), status='',
                        model_dir=str(args.model_dir.resolve()), arguments=sys.argv,
                        utc=datetime.now(timezone.utc).isoformat(),
                        tokenizer=dict(chat_template=reader.tokenizer.chat_template,
                                       tokenizer_class=type(reader.tokenizer).__name__))
        write_json(args.output/'manifest.json', manifest)
        (args.output/'encoded-plan.json').write_bytes(encoded_bytes)
        for relative, digest in signature['source_sha256'].items():
            destination = args.output/'source-snapshot'/relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT/relative, destination)
            if sha(destination) != digest:
                raise ValueError('Source changed while snapshot was captured')
        reader = make_reader(args.model_dir, 'qwen15')

        rows = []
        for item in plan(scenarios):
            row = dict(item=item, **measure(reader, item, encoded, eos))
            if item['repeat']:
                row['repeat'] = measure(reader, item, encoded, eos)
            # Retain a completed raw row before validity checks, including any
            # invalid comparison that blocks interpretation of this batch.
            append_event(args.output/'events.jsonl', row)
            rows.append(row)
            validate_decoding(row, reader.tokenizer, eos)
            validate_row(row, item, encoded[item['id']], eos)
            if item['repeat']:
                validate_decoding(row['repeat'], reader.tokenizer, eos)
                validate_row(row['repeat'], item, encoded[item['id']], eos)
            print(f"{len(rows)}/12 {item['id']}", flush=True)
        result = summarize(rows, scenarios, encoded, eos)
        manifest.update(events_sha256=sha(args.output/'events.jsonl'),
                        elapsed_seconds=time.monotonic()-started, resources=guard.read(),
                        analysis=f'python pilot/syntax/run_readout.py --audit {args.output}')
        write_json(args.output/'summary.json', result)
        write_json(args.output/'manifest.json', manifest)
        print(json.dumps(dict(decision=result['decision'], totals=result['totals']), indent=2))
        return 0


if __name__ == '__main__':
    sys.exit(main())
