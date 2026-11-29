"""Real-tokenizer synthetic BF16 projection/FP64 artifact and failure controls.

No model weights or model inference. Exercise production measurement and audit.
"""

from copy import deepcopy
import json
from pathlib import Path
import tempfile
import types

import run_native_v2 as runner
from native64 import normalize_projection
from native_screen_v2 import load, metrics, plan, summarize


def controls(model_dir):
    import resources
    resources.limit_threads()
    import torch
    torch.set_num_threads(4)
    from safetensors.torch import load_file, save_file
    tokenizer, encoded = runner.tokenizer_layout(model_dir)
    scenarios = load()
    lookup = {tuple(encoded[item['id']]['tokens']): item for item in plan(scenarios)}
    calls, cached = [], {}

    class Trunk(torch.nn.Module):
        def forward(self, input_ids, use_cache):
            assert use_cache is False
            tokens = input_ids[0].tolist()
            item = lookup[tuple(tokens)]
            layout = encoded[item['id']]
            assert tokens == tokenizer.encode(item['text'], add_special_tokens=False)
            assert not set(tokens) & set(tokenizer.all_special_ids)
            calls.append(tokens)
            key = (tuple(layout['target_ids']), item['expected'])
            if key not in cached:
                raw = torch.full((layout['vocab_size'],), -16., dtype=torch.bfloat16)
                a, b = ((-1., -1.) if item['expected'] is None else
                        (-0.375, -2.3125) if item['expected'] == 0 else (-2.3125, -0.375))
                raw[layout['target_ids'][0]], raw[layout['target_ids'][1]] = a, b
                cached[key] = raw
            hidden = torch.zeros((1, len(tokens), layout['vocab_size']), dtype=torch.bfloat16)
            hidden[0, -1] = cached[key]
            return types.SimpleNamespace(last_hidden_state=hidden)

    reader = types.SimpleNamespace(tokenizer=tokenizer, device=torch.device('cpu'),
        model=types.SimpleNamespace(model=Trunk(), lm_head=torch.nn.Identity()))
    original_protocol = runner.PROTOCOL
    runner.PROTOCOL = runner.ROOT/'docs/native-syntax-benchmark-v2-proposal.md'
    try:
        data_root = Path('D:/ic-data').resolve()
        with tempfile.TemporaryDirectory(prefix='native-v2-synthetic-', dir=data_root) as directory:
            output = Path(directory).resolve()
            assert output.parent == data_root  # Bound recursive temporary cleanup.

            def write(name, value):
                (output/name).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf-8')

            rows, vectors = [], {}
            for item in plan(scenarios):
                observed, vector = runner.measure(reader, item, encoded[item['id']], output)
                row = dict(item=item, **observed)
                vectors[item['id']] = vector
                if item['repeat']:
                    row['repeat'], vectors[item['id']+'#repeat'] = runner.measure(
                        reader, item, encoded[item['id']], output, repeat=True)
                rows.append(row)
            assert len(calls) == 32
            result = summarize(rows, scenarios, encoded, vectors)
            assert result['passed'] and result['qualified_sets'] == 8
            write('encoded-plan.json', encoded)
            write('summary.json', result)
            signature = dict(synthetic=True, model='synthetic-transition-no-model', **runner.PROFILE,
                source_sha256={relative: runner.sha(runner.ROOT/relative) for relative in runner.LIVE_SOURCES},
                dataset_sha256=runner.sha(runner.DATA), protocol_sha256=runner.sha(runner.PROTOCOL),
                planned_sha256=runner.fingerprint(plan(scenarios)), encoded_plan_sha256=runner.sha(output/'encoded-plan.json'),
                model_files_sha256={name: runner.sha(model_dir/name) for name in ('config.json', 'tokenizer.json', 'tokenizer_config.json')})
            manifest = dict(synthetic=True, inference_performed=False, signature=signature, model_dir=str(model_dir))

            def events(values, m):
                (output/'events.jsonl').write_text(''.join(json.dumps(r, allow_nan=False)+'\n' for r in values), encoding='utf-8')
                m['events_sha256'] = runner.sha(output/'events.jsonl')
                write('manifest.json', m)

            events(rows, manifest)
            trusted = runner.sha(output/'manifest.json')
            assert runner.audit(output, trusted)['trusted_manifest_checked']
            base_manifest, base_rows = deepcopy(manifest), deepcopy(rows)
            kinds = ('tokens', 'position', 'target', 'input_label', 'path', 'missing_row',
                'metadata', 'dtype', 'shape', 'normalization', 'nan', 'stale_checksum',
                'full_replay', 'live_source', 'missing_source', 'encoded', 'summary',
                'raw_dtype', 'raw_shape', 'raw_nan', 'raw_changed', 'raw_path',
                'raw_stale_checksum', 'profile', 'extra_raw', 'pending')
            rejected = 0
            for kind in kinds:
                r, m = deepcopy(base_rows), deepcopy(base_manifest)
                restored, created = {}, []

                def replace_tensor(record, field, name, tensor, rebound=True):
                    path = output/record[field]['path']
                    restored.setdefault(path, path.read_bytes())
                    save_file({name: tensor}, str(path))
                    if rebound: record[field]['sha256'] = runner.sha(path)

                if kind == 'tokens': r[0]['layout']['tokens'][0] += 1
                if kind == 'position': r[0]['layout']['position'] -= 1
                if kind == 'target': r[0]['layout']['target_ids'][0] += 1
                if kind == 'input_label': r[0]['item']['text'] += ' expected=0'
                if kind == 'path': r[0]['vector']['path'] = '../outside.safetensors'
                if kind == 'missing_row': r.pop()
                if kind == 'metadata': r[0]['metrics']['margin_nats'] += 0.1
                if kind in ('dtype', 'shape', 'normalization', 'nan', 'stale_checksum'):
                    value = load_file(str(output/r[0]['vector']['path']))['log_probs'].clone()
                    if kind == 'dtype': value = value.float()
                    if kind == 'shape': value = value.unsqueeze(0)
                    if kind == 'normalization': value -= 0.1
                    if kind == 'nan': value[0] = torch.nan
                    if kind == 'stale_checksum': value[0] -= 0.1
                    replace_tensor(r[0], 'vector', 'log_probs', value, rebound=kind != 'stale_checksum')
                if kind.startswith('raw_') and kind != 'raw_path':
                    value = load_file(str(output/r[0]['projection']['path']))['projected_logits'].clone()
                    if kind == 'raw_dtype': value = value.float()
                    if kind == 'raw_shape': value = value.unsqueeze(0)
                    if kind == 'raw_nan': value[0] = torch.nan
                    if kind in ('raw_changed', 'raw_stale_checksum'): value[0] += 1
                    replace_tensor(r[0], 'projection', 'projected_logits', value, rebound=kind != 'raw_stale_checksum')
                if kind == 'raw_path': r[0]['projection']['path'] = '../outside.safetensors'
                if kind == 'full_replay':
                    record = r[0]['repeat']
                    raw = load_file(str(output/record['projection']['path']))['projected_logits'].clone()
                    unused = next(i for i in range(len(raw)) if i not in r[0]['layout']['target_ids'])
                    raw[unused] += 0.125
                    value = normalize_projection(raw)
                    replace_tensor(record, 'projection', 'projected_logits', raw)
                    replace_tensor(record, 'vector', 'log_probs', value)
                    record['metrics'] = metrics(value.tolist(), record['layout']['target_ids'])
                if kind == 'live_source':
                    relative = 'pilot/syntax/run_native_v2.py'
                    path = output/'source-snapshot'/relative
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text('# Different archived runner.\n', encoding='utf-8')
                    m['signature']['source_sha256'][relative] = runner.sha(path)
                if kind == 'missing_source': del m['signature']['source_sha256']['pilot/modeling.py']
                if kind == 'profile': m['signature']['log_softmax_precision'] = 'float32'
                if kind == 'encoded':
                    changed = deepcopy(encoded)
                    changed[r[0]['item']['id']]['tokens'][0] += 1
                    write('encoded-plan.json', changed)
                    m['signature']['encoded_plan_sha256'] = runner.sha(output/'encoded-plan.json')
                if kind == 'summary':
                    changed = deepcopy(result)
                    changed['decision'] = 'stop_native_proxy'
                    write('summary.json', changed)
                if kind in ('extra_raw', 'pending'):
                    path = output/('raw-projections/extra.safetensors' if kind == 'extra_raw' else 'incomplete.pending')
                    path.write_bytes(b'extra')
                    created.append(path)
                events(r, m)
                try:
                    runner.audit(output)
                except (ValueError, KeyError):
                    rejected += 1
                else:
                    raise AssertionError(f'Native v2 inconsistent artifact accepted: {kind}')
                finally:
                    for path, content in restored.items(): path.write_bytes(content)
                    for path in created: path.unlink()
                    write('encoded-plan.json', encoded)
                    write('summary.json', result)
                    events(base_rows, deepcopy(base_manifest))

            # Coherently changed raw projection, probabilities and derived data:
            # internal consistency accepts; independently saved original hash rejects.
            r, m, changed_vectors = deepcopy(base_rows), deepcopy(base_manifest), dict(vectors)
            row = next(row for row in r if row['item']['id'] == 'npz-technician/gp')
            raw_path, path = output/row['projection']['path'], output/row['vector']['path']
            raw = load_file(str(raw_path))['projected_logits'].clone()
            unused = next(i for i in range(len(raw)) if i not in row['layout']['target_ids'])
            raw[unused] += 0.125
            value = normalize_projection(raw)
            save_file({'projected_logits': raw}, str(raw_path))
            save_file({'log_probs': value}, str(path))
            row['projection']['sha256'], row['vector']['sha256'] = runner.sha(raw_path), runner.sha(path)
            row['metrics'] = metrics(value.tolist(), row['layout']['target_ids'])
            changed_vectors[row['item']['id']] = value.tolist()
            write('summary.json', summarize(r, scenarios, encoded, changed_vectors))
            events(r, m)
            assert runner.audit(output)['artifact_consistent']
            try: runner.audit(output, trusted)
            except ValueError: pass
            else: raise AssertionError('Original digest accepted coherent replacement')

            # Available raw outputs survive normalization, metric and vector-write
            # failures. The primitive rejects unexpected profile before return;
            # retention begins only after a BF16 one-dimensional return.
            item = plan(scenarios)[0]
            layout = encoded[item['id']]
            key = (tuple(layout['target_ids']), item['expected'])
            original_raw, original_norm, original_save = cached[key].clone(), runner.normalize_projection, runner.save_tensor
            for stage in ('normalization', 'metrics', 'vector_write'):
                failure_dir = output/('failure-'+stage)
                cached[key] = original_raw.clone()
                try:
                    if stage == 'normalization': cached[key][0] = torch.nan
                    if stage == 'metrics': runner.normalize_projection = lambda raw: original_norm(raw)-0.1
                    if stage == 'vector_write':
                        def fail_vector(dest, relative, name, tensor):
                            if name == 'log_probs': raise OSError('deliberate vector-write failure')
                            return original_save(dest, relative, name, tensor)
                        runner.save_tensor = fail_vector
                    try: runner.measure(reader, item, layout, failure_dir)
                    except (ValueError, OSError): pass
                    else: raise AssertionError('Deliberate measurement fault did not stop')
                    raw_path = failure_dir/runner.projection_path(item)
                    assert raw_path.is_file()
                    assert set(load_file(str(raw_path))) == {'projected_logits'}
                    assert (failure_dir/runner.vector_path(item)).exists() == (stage == 'metrics')
                finally:
                    cached[key], runner.normalize_projection, runner.save_tensor = original_raw.clone(), original_norm, original_save
            print(f'Native v2 synthetic: 32 BF16 projections/FP64 vectors; {rejected} inconsistencies rejected; trusted digest detects coherent replacement; three raw-retention failure paths pass. No model inference.')
    finally:
        runner.PROTOCOL = original_protocol


if __name__ == '__main__':
    import sys
    controls(Path(sys.argv[1]))
