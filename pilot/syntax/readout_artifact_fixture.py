"""Exercise actual diagnostic measurement/audit with a synthetic transition reader.

Uses the pinned real tokenizer and normalized logits, never model weights. The
temporary artifact is explicitly synthetic and cannot become a study result.
"""

from copy import deepcopy
import json
from pathlib import Path
import tempfile
import types

import run_readout as runner
from readout import load, plan, summarize
from screen import fingerprint


def controls(model_dir):
    import torch
    from modeling import Reader
    from transformers import AutoTokenizer
    reader = Reader.__new__(Reader)
    reader.tokenizer = AutoTokenizer.from_pretrained(model_dir, local_files_only=True, use_fast=True,
                                                    trust_remote_code=False)
    scenarios = load()
    encoded, eos = runner.preflight(reader, scenarios)
    transitions = {}
    for item in plan(scenarios):
        for view, layout in zip(item['views'], encoded[item['id']]['views'], strict=True):
            truth = item['expected'] if view['kind'] == 'semantic' else int(view['person'] != item['expected'])
            for choice, (sequence, targets) in enumerate(zip(layout['tokens'], layout['targets'], strict=True)):
                prompt_length = len(sequence)-len(targets)
                value = (6. if view.get('form', 0) == 0 else 4.) if choice == truth else 1.
                for index, token in enumerate(targets):
                    key = tuple(sequence[:prompt_length+index])
                    options = transitions.setdefault(key, {})
                    options[token] = max(options.get(token, -15.), value)
                transitions.setdefault(tuple(sequence), {})[eos] = 6.
    vocab = len(reader.tokenizer)

    def forward(self, tokens, score_at, intervention=None):
        assert intervention is None
        positions = list(range(*score_at.indices(len(tokens)))) if isinstance(score_at, slice) else score_at
        values = []
        for position in positions:
            vector = torch.full((vocab,), -15.)
            for token, value in transitions.get(tuple(tokens[:position+1]), {eos: 6.}).items():
                vector[token] = value
            values.append(torch.log_softmax(vector, -1))
        return {}, torch.stack(values), {}

    reader.forward = types.MethodType(forward, reader)
    rows = []
    for item in plan(scenarios):
        row = dict(item=item, **runner.measure(reader, item, encoded, eos))
        if item['repeat']:
            row['repeat'] = runner.measure(reader, item, encoded, eos)
        runner.validate_decoding(row, reader.tokenizer, eos)
        rows.append(row)
    result = summarize(rows, scenarios, encoded, eos)
    assert result['totals'] == dict(likelihood=6, generation=6, six_view_margin=6)
    # Only the protocol path constant is substituted, since the experiment is
    # intentionally not frozen. All measurement/audit functions are production.
    original_protocol = runner.PROTOCOL
    runner.PROTOCOL = runner.ROOT/'docs/syntax-readout-diagnostic-proposal.md'
    try:
        with tempfile.TemporaryDirectory(prefix='readout-synthetic-', dir='D:/ic-data') as directory:
            output = Path(directory)
            def write(name, value):
                (output/name).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf-8')
            write('encoded-plan.json', encoded)
            write('summary.json', result)
            signature = dict(model='synthetic-transition-reader-no-model', synthetic=True,
                generation=dict(eos_token_id=eos), source_sha256={
                    relative: runner.sha(runner.ROOT/relative) for relative in runner.LIVE_AUDIT_SOURCES},
                dataset_sha256=runner.sha(runner.DATA), protocol_sha256=runner.sha(runner.PROTOCOL),
                planned_sha256=fingerprint(plan(scenarios)), encoded_plan_sha256=runner.sha(output/'encoded-plan.json'),
                model_files_sha256={name: runner.sha(model_dir/name) for name in ('tokenizer.json', 'tokenizer_config.json')})
            manifest = dict(synthetic=True, inference_performed=False, signature=signature, model_dir=str(model_dir))
            def save_events(values):
                (output/'events.jsonl').write_text(''.join(json.dumps(row, allow_nan=True)+'\n' for row in values), encoding='utf-8')
                manifest['events_sha256'] = runner.sha(output/'events.jsonl')
                write('manifest.json', manifest)
            save_events(rows)
            assert runner.audit(output)['artifact_consistent']
            corruptions = []
            for kind in ('decode', 'raw_decode', 'both_decode', 'nested_decode', 'nested_raw_decode',
                         'nested_both_decode', 'prefix', 'position', 'truth', 'nonfinite', 'missing_repeat',
                         'first_argmax', 'first_same_id', 'first_runner_up'):
                broken = deepcopy(rows)
                if kind == 'decode': broken[0]['generation'][0]['text'] = 'the hunter'
                if kind == 'raw_decode': broken[0]['generation'][0]['raw_text'] = 'the hunter<EOS>'
                if kind == 'both_decode':
                    broken[0]['generation'][0].update(text='the hunter', raw_text='the hunter<EOS>')
                if kind == 'nested_decode': broken[0]['repeat']['generation'][0]['text'] = 'the hunter'
                if kind == 'nested_raw_decode': broken[0]['repeat']['generation'][0]['raw_text'] = 'the hunter<EOS>'
                if kind == 'nested_both_decode':
                    broken[0]['repeat']['generation'][0].update(text='the hunter', raw_text='the hunter<EOS>')
                if kind == 'prefix': broken[0]['generation'][0]['prompt_tokens'][0] += 1
                if kind == 'position': broken[0]['scores'][0]['answers'][0]['positions'][0] += 1
                if kind == 'truth': broken[0]['item']['expected'] = 1
                if kind == 'nonfinite': broken[0]['scores'][0]['margin_nats'] = float('nan')
                if kind == 'missing_repeat': del broken[0]['repeat']
                if kind.startswith('first_'):
                    for measured in (broken[0], broken[0]['repeat']):
                        for generated in measured['generation']:
                            step = generated['steps'][0]
                            if kind == 'first_argmax':
                                step['log_prob_nats'] = -50.
                                step['runner_up']['log_prob_nats'] = -51.
                            if kind == 'first_same_id': step['log_prob_nats'] += 0.01
                            if kind == 'first_runner_up': step['runner_up']['log_prob_nats'] = -50.
                corruptions.append((kind, broken))
            corruptions.append(('missing_row', rows[:-1]))
            for kind, broken in corruptions:
                save_events(broken)  # Rebind checksum to test semantic checks.
                try:
                    runner.audit(output)
                except (ValueError, KeyError):
                    pass
                else:
                    raise AssertionError(f'Synthetic corrupted artifact accepted: {kind}')
            save_events(rows)
            original_manifest = deepcopy(manifest)
            snapshot = output/'source-snapshot/pilot/syntax/run_readout.py'
            snapshot.parent.mkdir(parents=True, exist_ok=True)
            snapshot.write_text('# Wrong archived runner identity.\n', encoding='utf-8')
            manifest['signature']['source_sha256']['pilot/syntax/run_readout.py'] = runner.sha(snapshot)
            write('manifest.json', manifest)
            try:
                runner.audit(output)
            except ValueError:
                pass
            else:
                raise AssertionError('Wrong live runner accepted through archival fallback')
            manifest = deepcopy(original_manifest)
            del manifest['signature']['source_sha256']['pilot/modeling.py']
            write('manifest.json', manifest)
            try:
                runner.audit(output)
            except ValueError:
                pass
            else:
                raise AssertionError('Missing executable source identity accepted')
            manifest = deepcopy(original_manifest)
            write('manifest.json', manifest)
            altered = deepcopy(encoded)
            altered[rows[0]['item']['id']]['views'][0]['targets'][0][0] += 1
            write('encoded-plan.json', altered)
            manifest['signature']['encoded_plan_sha256'] = runner.sha(output/'encoded-plan.json')
            write('manifest.json', manifest)
            try:
                runner.audit(output)
            except ValueError:
                pass
            else:
                raise AssertionError('Rehashed altered tokenizer layout accepted')
    finally:
        runner.PROTOCOL = original_protocol
    print('Synthetic artifact: real tokenizer + normalized transition logits, full measurement and audit pass; eighteen rebound corruptions rejected. No model inference.')


if __name__ == '__main__':
    import sys
    controls(Path(sys.argv[1]))
