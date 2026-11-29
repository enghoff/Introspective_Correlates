"""Real-tokenizer/full-vector synthetic execution and native artifact checks.

No model weights are loaded. All temporary artifacts are explicitly synthetic.
"""

from copy import deepcopy
import json
from pathlib import Path
import tempfile
import types

import run_native as runner
from native_screen import load, metrics, plan, summarize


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

    def forward(self, tokens, score_at):
        item = lookup[tuple(tokens)]
        layout = encoded[item['id']]
        assert score_at == [len(tokens)-1] == [layout['position']]
        assert tokens == tokenizer.encode(item['text'], add_special_tokens=False)
        assert not set(tokens) & set(tokenizer.all_special_ids)
        calls.append((list(tokens), list(score_at)))
        key = (tuple(layout['target_ids']), item['expected'])
        if key not in cached:
            vector = torch.full((layout['vocab_size'],), 0.2/(layout['vocab_size']-2), dtype=torch.float64)
            a, b = ((0.4, 0.4) if item['expected'] is None else
                    (0.7, 0.1) if item['expected'] == 0 else (0.1, 0.7))
            vector[layout['target_ids'][0]], vector[layout['target_ids'][1]] = a, b
            cached[key] = torch.log(vector).float().unsqueeze(0)
        return {}, cached[key], {}

    reader = types.SimpleNamespace(tokenizer=tokenizer)
    reader.forward = types.MethodType(forward, reader)
    original_protocol = runner.PROTOCOL
    runner.PROTOCOL = runner.ROOT/'docs/native-syntax-benchmark-proposal.md'
    try:
        data_root = Path('D:/ic-data').resolve()
        with tempfile.TemporaryDirectory(prefix='native-synthetic-', dir=data_root) as directory:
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
            signature = dict(synthetic=True, model='synthetic-transition-reader-no-model',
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
            rejected = 0
            for kind in ('tokens', 'position', 'target', 'input_label', 'path', 'missing_row',
                         'metadata', 'dtype', 'shape', 'normalization', 'nan', 'stale_checksum',
                         'full_replay', 'live_source', 'missing_source', 'encoded', 'summary'):
                r, m = deepcopy(base_rows), deepcopy(base_manifest)
                restored = {}
                def replace_vector(record, tensor, rebound=True):
                    path = output/record['vector']['path']
                    restored.setdefault(path, path.read_bytes())
                    save_file({'log_probs': tensor}, str(path))
                    if rebound: record['vector']['sha256'] = runner.sha(path)
                if kind == 'tokens': r[0]['layout']['tokens'][0] += 1
                if kind == 'position': r[0]['layout']['position'] -= 1
                if kind == 'target': r[0]['layout']['target_ids'][0] += 1
                if kind == 'input_label': r[0]['item']['text'] += ' expected=0'
                if kind == 'path': r[0]['vector']['path'] = '../outside.safetensors'
                if kind == 'missing_row': r.pop()
                if kind == 'metadata': r[0]['metrics']['margin_nats'] += 0.1
                if kind in ('dtype', 'shape', 'normalization', 'nan', 'stale_checksum'):
                    value = load_file(str(output/r[0]['vector']['path']))['log_probs'].clone()
                    if kind == 'dtype': value = value.double()
                    if kind == 'shape': value = value.unsqueeze(0)
                    if kind == 'normalization': value = value-0.1
                    if kind == 'nan': value[0] = torch.nan
                    if kind == 'stale_checksum': value[0] -= 0.1
                    replace_vector(r[0], value, rebound=kind != 'stale_checksum')
                if kind == 'full_replay':
                    record = r[0]['repeat']
                    value = load_file(str(output/record['vector']['path']))['log_probs'].clone()
                    unused = next(i for i in range(len(value)) if i not in r[0]['layout']['target_ids'])
                    value[unused] += 0.003
                    value -= torch.logsumexp(value, dim=0)
                    replace_vector(record, value)
                    record['metrics'] = metrics(value.tolist(), record['layout']['target_ids'])
                if kind == 'live_source':
                    relative = 'pilot/syntax/run_native.py'
                    path = output/'source-snapshot'/relative
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text('# Different archived native runner.\n', encoding='utf-8')
                    m['signature']['source_sha256'][relative] = runner.sha(path)
                if kind == 'missing_source': del m['signature']['source_sha256']['pilot/modeling.py']
                if kind == 'encoded':
                    changed = deepcopy(encoded)
                    changed[r[0]['item']['id']]['tokens'][0] += 1
                    write('encoded-plan.json', changed)
                    m['signature']['encoded_plan_sha256'] = runner.sha(output/'encoded-plan.json')
                if kind == 'summary':
                    changed = deepcopy(result)
                    changed['decision'] = 'stop_native_proxy'
                    write('summary.json', changed)
                events(r, m)
                try:
                    runner.audit(output)
                except (ValueError, KeyError):
                    rejected += 1
                else:
                    raise AssertionError(f'Native inconsistent artifact accepted: {kind}')
                finally:
                    for path, content in restored.items(): path.write_bytes(content)
                    write('encoded-plan.json', encoded)
                    write('summary.json', result)
                    events(base_rows, deepcopy(base_manifest))
            # Internally coherent replacement: accepted without an external
            # anchor, rejected against the independently retained original hash.
            r, m, changed_vectors = deepcopy(base_rows), deepcopy(base_manifest), dict(vectors)
            row = next(row for row in r if row['item']['id'] == 'npz-mechanic/gp')
            path = output/row['vector']['path']
            value = load_file(str(path))['log_probs'].clone()
            unused = next(i for i in range(len(value)) if i not in row['layout']['target_ids'])
            value[unused] += 0.01
            value -= torch.logsumexp(value, dim=0)
            save_file({'log_probs': value}, str(path))
            row['vector']['sha256'] = runner.sha(path)
            row['metrics'] = metrics(value.tolist(), row['layout']['target_ids'])
            changed_vectors[row['item']['id']] = value.tolist()
            write('summary.json', summarize(r, scenarios, encoded, changed_vectors))
            events(r, m)
            assert runner.audit(output)['artifact_consistent']
            try:
                runner.audit(output, trusted)
            except ValueError:
                pass
            else:
                raise AssertionError('Trusted original manifest failed to reject coherent substitution')
            print(f'Native synthetic artifact: production measurement, 32 full FP32 vectors and trusted-manifest audit pass; {rejected} inconsistency cases rejected; coherent substitution accepted only without original digest. No model inference.')
    finally:
        runner.PROTOCOL = original_protocol


if __name__ == '__main__':
    import sys
    controls(Path(sys.argv[1]))
