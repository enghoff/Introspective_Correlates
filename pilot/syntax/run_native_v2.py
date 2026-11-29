"""Guarded raw-prefix prediction and a full-vocabulary native artifact audit."""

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
PROTOCOL = ROOT/'docs/native-syntax-benchmark-v2.md'
sys.path[:0] = [str(HERE), str(PILOT)]
from native_screen_v2 import DATA, fingerprint, load, metrics, plan, preflight, strict_loads, summarize

from native64 import normalize_projection, project_prefix

PROFILE = dict(renderer='raw_prefix_no_special_tokens', add_special_tokens=False,
    system=None, generation=None, full_log_probability_vectors=True,
    vocabulary_projection_precision='bfloat16', log_softmax_precision='float64',
    saved_log_probability_precision='float64', saved_projection_precision='bfloat16',
    normalization_input='unmodified_bfloat16_vocabulary_projection', use_cache=False)

LIVE_SOURCES = frozenset(('pilot/syntax/run_native_v2.py', 'pilot/syntax/native_screen_v2.py',
    'pilot/syntax/native64.py',
    'pilot/modeling.py', 'pilot/syntax/checkpoints.py', 'pilot/resources.py', 'pilot/run.py'))


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()


def vector_path(item, repeat=False):
    return 'vectors/'+item['id'].replace('/', '__')+('__repeat' if repeat else '')+'.safetensors'


def tokenizer_layout(model_dir):
    from transformers import AutoTokenizer
    config = strict_loads((model_dir/'config.json').read_text(encoding='utf-8'))
    tokenizer = AutoTokenizer.from_pretrained(model_dir, local_files_only=True, use_fast=True,
                                             trust_remote_code=False)
    return tokenizer, preflight(tokenizer, load(), config['vocab_size'])


def projection_path(item, repeat=False):
    return 'raw-projections/'+item['id'].replace('/', '__')+('__repeat' if repeat else '')+'.safetensors'


def save_tensor(output, relative, name, tensor):
    from safetensors.torch import save_file
    path = output/relative
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() or path.with_suffix('.pending').exists():
        raise ValueError('Refuse to replace retained native tensor')
    pending = path.with_suffix('.pending')
    save_file({name: tensor}, str(pending))
    pending.replace(path)
    return dict(path=relative, sha256=sha(path), shape=list(tensor.shape),
                dtype=str(tensor.dtype).removeprefix('torch.'))


def measure(reader, item, layout, output, repeat=False):
    import torch
    actual = reader.tokenizer.encode(item['text'], add_special_tokens=False)
    if actual != layout['tokens'] or layout['position'] != len(actual)-1:
        raise ValueError('Executed raw prefix differs from native preflight')
    projected = project_prefix(reader, actual)
    # Raw evidence survives every subsequent normalization/metric failure.
    projection = save_tensor(output, projection_path(item, repeat), 'projected_logits', projected)
    if tuple(projected.shape) != (layout['vocab_size'],):
        raise ValueError('Vocabulary projection differs from configured model size')
    tensor = normalize_projection(projected)
    descriptor = save_tensor(output, vector_path(item, repeat), 'log_probs', tensor)
    vector = tensor.tolist()
    reconstructed = metrics(vector, layout['target_ids'])
    return dict(layout=layout, metrics=reconstructed, vector=descriptor, projection=projection), vector


def audit(output, expected_manifest_sha256=None):
    """Consistency audit; trusted-manifest comparison is explicit and optional."""
    manifest_path = output/'manifest.json'
    if expected_manifest_sha256 is not None and sha(manifest_path) != expected_manifest_sha256:
        raise ValueError('Manifest differs from independently supplied original digest')
    manifest = strict_loads(manifest_path.read_text(encoding='utf-8'))
    signature = manifest['signature']
    if any(signature.get(key) != value for key, value in PROFILE.items()):
        raise ValueError('Changed native numerical/input profile')
    if not LIVE_SOURCES.issubset(signature['source_sha256']):
        raise ValueError('Missing required executable source identity')
    for relative, digest in signature['source_sha256'].items():
        current, snapshot = ROOT/relative, output/'source-snapshot'/relative
        if relative in LIVE_SOURCES and (not current.is_file() or sha(current) != digest):
            raise ValueError(f'Live native dependency differs from measured source: {relative}')
        if not ((current.is_file() and sha(current) == digest) or
                (snapshot.is_file() and sha(snapshot) == digest)):
            raise ValueError(f'Missing measured source bytes: {relative}')
    if (sha(DATA) != signature['dataset_sha256'] or sha(PROTOCOL) != signature['protocol_sha256'] or
            fingerprint(plan(load())) != signature['planned_sha256'] or
            sha(output/'encoded-plan.json') != signature['encoded_plan_sha256'] or
            sha(output/'events.jsonl') != manifest['events_sha256']):
        raise ValueError('Changed data, protocol, planned input or artifact bytes')
    model_dir = Path(manifest['model_dir'])
    for name in signature['model_files_sha256']:
        if sha(model_dir/name) != signature['model_files_sha256'][name]:
            raise ValueError('Pinned tokenizer/config file changed')
    _tokenizer, rebuilt = tokenizer_layout(model_dir)
    encoded = strict_loads((output/'encoded-plan.json').read_text(encoding='utf-8'))
    if encoded != rebuilt:
        raise ValueError('Tokenizer does not reproduce native input layout')
    rows = [strict_loads(line) for line in (output/'events.jsonl').read_text(encoding='utf-8').splitlines()]
    planned = plan(load())
    if len(rows) != len(planned):
        raise ValueError('Incomplete or duplicated native artifact')
    from safetensors.torch import load_file
    import torch
    vectors, files, projection_files = {}, set(), set()
    for row, item in zip(rows, planned, strict=True):
        if row['item'] != item or row['layout'] != encoded[item['id']]:
            raise ValueError('Native row/input differs from preflight')
        for repeated in ([False, True] if item['repeat'] else [False]):
            record = row['repeat'] if repeated else row
            relative = vector_path(item, repeated)
            descriptor = record['vector']
            if (descriptor['path'] != relative or descriptor['dtype'] != 'float64' or
                    descriptor['shape'] != [encoded[item['id']]['vocab_size']]):
                raise ValueError('Changed vector name, shape or dtype metadata')
            path = output/relative
            if descriptor['sha256'] != sha(path):
                raise ValueError('Full vector checksum changed')
            values = load_file(str(path), device='cpu')
            if set(values) != {'log_probs'}:
                raise ValueError('Unexpected tensor keys')
            tensor = values['log_probs']
            if tensor.dtype != torch.float64 or tuple(tensor.shape) != tuple(descriptor['shape']):
                raise ValueError('Actual vector shape or dtype differs from plan')
            raw_relative = projection_path(item, repeated)
            raw_descriptor = record['projection']
            if (raw_descriptor['path'] != raw_relative or raw_descriptor['dtype'] != 'bfloat16' or
                    raw_descriptor['shape'] != descriptor['shape']):
                raise ValueError('Changed raw projection metadata')
            raw_path = output/raw_relative
            if raw_descriptor['sha256'] != sha(raw_path):
                raise ValueError('Raw projection checksum changed')
            raw_values = load_file(str(raw_path), device='cpu')
            if set(raw_values) != {'projected_logits'}:
                raise ValueError('Unexpected projection tensor keys')
            projected = raw_values['projected_logits']
            if tuple(projected.shape) != tuple(descriptor['shape']):
                raise ValueError('Raw projection vocabulary size changed')
            if not torch.equal(normalize_projection(projected), tensor):
                raise ValueError('Saved probabilities differ from direct raw projection normalization')
            projection_files.add(Path(raw_relative).name)
            vectors[item['id']+('#repeat' if repeated else '')] = tensor.tolist()
            files.add(Path(relative).name)
    if {p.name for p in (output/'vectors').glob('*.safetensors')} != files:
        raise ValueError('Missing or unplanned vector files')
    if {p.name for p in (output/'raw-projections').glob('*.safetensors')} != projection_files:
        raise ValueError('Missing or unplanned raw projection files')
    if list(output.rglob('*.pending')):
        raise ValueError('Incomplete pending native tensor')
    result = summarize(rows, load(), encoded, vectors)
    if result != strict_loads((output/'summary.json').read_text(encoding='utf-8')):
        raise ValueError('Native summary differs from complete-vector reconstruction')
    return dict(artifact_consistent=True, full_vectors_checked=len(vectors),
                trusted_manifest_checked=expected_manifest_sha256 is not None,
                coherent_substitution_authenticity='requires_trusted_digest_or_independent_replay', **result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model-dir', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--preflight', action='store_true')
    parser.add_argument('--audit', type=Path)
    parser.add_argument('--manifest-sha256')
    args = parser.parse_args()
    if args.audit:
        result = audit(args.audit, args.manifest_sha256)
        print(json.dumps({k: result[k] for k in ('artifact_consistent', 'full_vectors_checked',
            'trusted_manifest_checked', 'passed', 'qualified_sets', 'decision')}, indent=2))
        return 0
    if not args.model_dir or (not args.output and not args.preflight):
        parser.error('Provide --model-dir and --output or --preflight')
    import resources
    resources.limit_threads()
    import torch
    from native_fixture_v2 import controls
    from checkpoints import build_signature, make_reader
    from filelock import FileLock
    from modeling import SEED
    from run import write_json, append_event
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(SEED)
    controls()
    tokenizer, encoded = tokenizer_layout(args.model_dir)
    encoded_bytes = (json.dumps(encoded, indent=2, allow_nan=False)+'\n').encode()
    print('Native v2 preflight passed: 28 raw prefixes, 4 repeats, single-token targets.', flush=True)
    if args.preflight:
        return 0
    if not PROTOCOL.is_file() or git('status', '--porcelain'):
        raise ValueError('Freeze protocol and commit clean executable sources before inference')
    guard = resources.start_guard()
    signature = build_signature(args.model_dir, 'qwen15')
    signature.update(dataset_sha256=sha(DATA), protocol_sha256=sha(PROTOCOL),
        planned_sha256=fingerprint(plan(load())), encoded_plan_sha256=hashlib.sha256(encoded_bytes).hexdigest(),
        **PROFILE)
    additional = {HERE/name for name in ('native_screen_v2.py', 'native_fixture_v2.py',
        'run_native_v2.py', 'native64.py', 'checkpoints.py', 'native_artifact_fixture_v2.py')}
    additional.add(PILOT/'tests/native64_fixture.py')
    signature['source_sha256'].update({p.relative_to(ROOT).as_posix(): sha(p) for p in additional})
    if not LIVE_SOURCES.issubset(signature['source_sha256']):
        raise ValueError('Signature omitted executable source')
    signature = json.loads(json.dumps(signature))
    args.output.mkdir(parents=True, exist_ok=False)
    with FileLock(str(args.output/'.run.lock'), timeout=0):
        manifest = dict(signature=signature, commit=git('rev-parse', 'HEAD'), status='',
            model_dir=str(args.model_dir.resolve()), arguments=sys.argv, utc=datetime.now(timezone.utc).isoformat(),
            tokenizer=dict(tokenizer_class=type(tokenizer).__name__, chat_template=tokenizer.chat_template,
                           chat_template_applied=False))
        write_json(args.output/'manifest.json', manifest)
        (args.output/'encoded-plan.json').write_bytes(encoded_bytes)
        for relative, digest in signature['source_sha256'].items():
            destination = args.output/'source-snapshot'/relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT/relative, destination)
            if sha(destination) != digest:
                raise ValueError('Source changed during snapshot capture')
        reader = make_reader(args.model_dir, 'qwen15')
        rows, vectors = [], {}
        for item in plan(load()):
            value, vector = measure(reader, item, encoded[item['id']], args.output)
            row = dict(item=item, **value)
            vectors[item['id']] = vector
            if item['repeat']:
                row['repeat'], vectors[item['id']+'#repeat'] = measure(
                    reader, item, encoded[item['id']], args.output, repeat=True)
            append_event(args.output/'events.jsonl', row)
            rows.append(row)
            print(f"{len(rows)}/28 {item['id']}", flush=True)
        result = summarize(rows, load(), encoded, vectors)
        manifest.update(events_sha256=sha(args.output/'events.jsonl'),
            elapsed_seconds=time.monotonic()-guard.started, resources=guard.read(),
            analysis=f'python pilot/syntax/run_native_v2.py --audit {args.output}')
        write_json(args.output/'summary.json', result)
        write_json(args.output/'manifest.json', manifest)
        print(json.dumps(dict(passed=result['passed'], qualified_sets=result['qualified_sets'],
                             decision=result['decision'], manifest_sha256=sha(args.output/'manifest.json')), indent=2))
        return 0


if __name__ == '__main__':
    sys.exit(main())
