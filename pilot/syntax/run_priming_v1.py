"""Guarded canonical whole-sequence priming and trusted-digest raw audit."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
PILOT=HERE.parent
ROOT=PILOT.parent
sys.path[:0]=[str(HERE),str(PILOT)]
from priming_v1 import DATA,check_layout,check_metrics,encode,fingerprint,load,plan,same,strict_loads,summarize

PROTOCOL=ROOT/'docs/history-priming-v1.md'
LIVE=('pilot/syntax/run_priming_v1.py','pilot/syntax/priming_v1.py',
      'pilot/syntax/checkpoints.py','pilot/modeling.py','pilot/resources.py','pilot/run.py')
PROFILE=dict(renderer='raw_joint_text_no_special_tokens',system=None,generation=None,use_cache=False,
             vocabulary_projection_precision='bfloat16',normalization_precision='float64',
             saved_projection_precision='bfloat16',score='sum_of_all_continuation_token_log_probabilities')


def sha(path):
    with path.open('rb') as stream: return hashlib.file_digest(stream,'sha256').hexdigest()


def tokenizer_layout(model_dir):
    from transformers import AutoTokenizer
    tokenizer=AutoTokenizer.from_pretrained(model_dir,use_fast=True,local_files_only=True,trust_remote_code=False)
    vocab_size=strict_loads((model_dir/'config.json').read_text(encoding='utf-8'))['vocab_size']
    items=plan(load())
    layouts={x['id']:encode(tokenizer,x,vocab_size) for x in items}
    return tokenizer,layouts


def raw_name(item,repeated=False):
    return 'raw/'+item['id'].replace('/','__')+('__repeat' if repeated else '')+'.safetensors'


def reduce_projection(raw,layout):
    import torch
    check_layout(layout)
    expected=(len(layout['target_ids']),layout['vocab_size'])
    if raw.dtype!=torch.bfloat16 or tuple(raw.shape)!=expected or not torch.isfinite(raw).all():
        raise ValueError('Unexpected raw projection')
    logs=torch.log_softmax(raw.double(),dim=-1)
    positions=torch.arange(raw.shape[0])
    values=logs[positions,torch.tensor(layout['target_ids'],dtype=torch.long)].tolist()
    import math
    metrics=dict(target_log_probs=values,sum_log_probability_nats=math.fsum(values),
                 normalization_residual_nats=float(torch.logsumexp(logs,dim=-1).abs().max()))
    check_metrics(metrics,layout)
    return metrics


def measure(reader,item,layout,output,repeated=False):
    import torch
    from safetensors.torch import save_file
    actual=encode(reader.tokenizer,item,reader.model.config.vocab_size)
    if not same(actual,layout): raise ValueError('Executed tokenizer layout differs from fixed plan')
    with torch.inference_mode():
        result=reader.model(input_ids=torch.tensor([layout['ids']],dtype=torch.long),use_cache=False)
        raw=result.logits[0,layout['predictor_positions']].cpu().contiguous()
    path=output/raw_name(item,repeated)
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists(): raise ValueError('Refuse raw replacement')
    # Preserve returned selected projections before every numeric/shape check.
    save_file({'projected_logits':raw},str(path))
    metrics=reduce_projection(raw,layout)
    return dict(layout=layout,metrics=metrics,raw_path=raw_name(item,repeated),raw_sha256=sha(path),
                raw_shape=list(raw.shape),raw_dtype=str(raw.dtype).removeprefix('torch.'))


def audit(output,expected_manifest):
    if sha(output/'manifest.json')!=expected_manifest: raise ValueError('Changed trusted manifest')
    manifest=strict_loads((output/'manifest.json').read_text(encoding='utf-8'))
    signature=manifest['signature']
    if not set(PROFILE)<=signature.keys() or not same({k:signature[k] for k in PROFILE},PROFILE):
        raise ValueError('Changed profile')
    inputs={p.relative_to(ROOT).as_posix() for p in [DATA,PROTOCOL]}
    if (set(signature['executable_sources_sha256'])!=set(LIVE) or
            set(signature['input_sources_sha256'])!=inputs or
            signature['planned_fingerprint']!=fingerprint(plan(load()))):
        raise ValueError('Changed source/input ledger')
    expected_files={'encoded-plan.json','events.jsonl','summary.json'}|{
        'source-snapshot/'+p for p in set(LIVE)|inputs}
    for item in plan(load()):
        expected_files.add(raw_name(item))
        if item['repeat']: expected_files.add(raw_name(item,True))
    actual_files={p.relative_to(output).as_posix() for p in output.rglob('*')
                  if p.is_file() and p!=output/'manifest.json'}
    if set(manifest['files'])!=expected_files or actual_files!=expected_files:
        raise ValueError('Incomplete/unlisted artifact inventory')
    for relative,digest in signature['executable_sources_sha256'].items():
        if sha(ROOT/relative)!=digest or sha(output/'source-snapshot'/relative)!=digest:
            raise ValueError('Changed executable dependency')
    for relative in [DATA.relative_to(ROOT).as_posix(),PROTOCOL.relative_to(ROOT).as_posix()]:
        if sha(ROOT/relative)!=signature['input_sources_sha256'][relative]:
            raise ValueError('Changed frozen input/protocol')
        if sha(output/'source-snapshot'/relative)!=signature['input_sources_sha256'][relative]:
            raise ValueError('Changed archived input/protocol')
    for name,digest in manifest['files'].items():
        if sha(output/name)!=digest: raise ValueError('Changed measured artifact')
    model_dir=Path(manifest['model_dir'])
    for name,digest in signature['model_files_sha256'].items():
        if sha(model_dir/name)!=digest: raise ValueError('Changed pinned model file')
    _tokenizer,layouts=tokenizer_layout(model_dir)
    if not same(strict_loads((output/'encoded-plan.json').read_text(encoding='utf-8')),layouts):
        raise ValueError('Changed encoded plan')
    if fingerprint(layouts)!=signature['encoded_plan_fingerprint']:
        raise ValueError('Encoded plan fingerprint mismatch')
    rows=[strict_loads(x) for x in (output/'events.jsonl').read_text(encoding='utf-8').splitlines()]
    items=plan(load())
    if len(rows)!=len(items): raise ValueError('Incomplete raw rows')
    from safetensors.torch import load_file
    for row,item in zip(rows,items,strict=True):
        for repeated,record in [(False,row)]+([(True,row['repeat'])] if item['repeat'] else []):
            name=raw_name(item,repeated)
            layout=layouts[item['id']]
            if (not same(record['layout'],layout) or record['raw_path']!=name or
                    not same(record['raw_shape'],[len(layout['target_ids']),layout['vocab_size']]) or
                    record['raw_dtype']!='bfloat16' or sha(output/name)!=record['raw_sha256']):
                raise ValueError('Raw input/descriptor mismatch')
            tensors=load_file(str(output/name),device='cpu')
            if set(tensors)!= {'projected_logits'}: raise ValueError('Changed raw tensor fields')
            if not same(reduce_projection(tensors['projected_logits'],layout),record['metrics']):
                raise ValueError('Raw logits disagree with stored metrics')
    rebuilt=summarize(rows,load())
    stored=strict_loads((output/'summary.json').read_text(encoding='utf-8'))
    if not same(stored['result'],rebuilt): raise ValueError('Summary differs from raw reconstruction')
    return dict(manifest_sha256=expected_manifest,rows=len(rows),result=rebuilt)


def run(model_dir,output):
    from resources import limit_threads,start_guard
    limit_threads(); guard=start_guard()
    import torch
    from checkpoints import build_signature,make_reader
    torch.set_num_threads(4); torch.manual_seed(1729)
    if output.exists(): raise ValueError('Preserve previous result')
    if subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip():
        raise ValueError('Freeze source in a clean commit before scientific scoring')
    data=load(); items=plan(data)
    _tokenizer,layouts=tokenizer_layout(model_dir)
    signature=build_signature(model_dir,'qwen15')
    signature.update(PROFILE)
    signature.update(executable_sources_sha256={p:sha(ROOT/p) for p in LIVE},
                     input_sources_sha256={p.relative_to(ROOT).as_posix():sha(p) for p in [DATA,PROTOCOL]},
                     planned_fingerprint=fingerprint(items),encoded_plan_fingerprint=fingerprint(layouts))
    output.mkdir(parents=True)
    for name in set(signature['executable_sources_sha256'])|set(signature['input_sources_sha256']):
        target=output/'source-snapshot'/name; target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes((ROOT/name).read_bytes())
    manifest=dict(signature=signature,model_dir=str(model_dir),git_commit=subprocess.check_output(
        ['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),working_tree_dirty=False)
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    (output/'encoded-plan.json').write_text(json.dumps(layouts,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    reader=make_reader(model_dir,'qwen15'); rows=[]; started=time.monotonic()
    for index,item in enumerate(items):
        record=measure(reader,item,layouts[item['id']],output)
        record['item']=item
        if item['repeat']: record['repeat']=measure(reader,item,layouts[item['id']],output,True)
        with (output/'events.jsonl').open('a',encoding='utf-8') as stream:
            stream.write(json.dumps(record,allow_nan=False)+'\n')
        rows.append(record); guard.check()
        if (index+1)%32==0: print(json.dumps(dict(completed=index+1,planned=256)),flush=True)
    result=summarize(rows,data)
    summary=dict(result=result,elapsed_scoring_seconds=time.monotonic()-started,resources=guard.read())
    (output/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    manifest['files']={p.relative_to(output).as_posix():sha(p) for p in sorted(output.rglob('*'))
                       if p.is_file() and p.name!='manifest.json'}
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps(dict(manifest_sha256=sha(output/'manifest.json'),summary=summary),indent=2),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model-dir',type=Path,default=Path('D:/ic-data/qwen-1.5b-instruct'))
    parser.add_argument('--output',type=Path)
    parser.add_argument('--preflight',action='store_true')
    parser.add_argument('--audit',type=Path)
    parser.add_argument('--manifest-sha256')
    args=parser.parse_args()
    if args.audit:
        if not args.manifest_sha256: parser.error('Audit requires trusted original manifest digest')
        print(json.dumps(audit(args.audit,args.manifest_sha256),indent=2)); return
    if args.preflight:
        _,layouts=tokenizer_layout(args.model_dir); items=plan(load())
        totals=dict(unique_calls=len(items),repeat_calls=sum(x['repeat'] for x in items),
                    input_tokens=sum(len(layouts[x['id']]['ids'])*(2 if x['repeat'] else 1) for x in items),
                    target_tokens=sum(len(layouts[x['id']]['target_ids'])*(2 if x['repeat'] else 1) for x in items),
                    maximum_sequence_tokens=max(len(x['ids']) for x in layouts.values()),
                    raw_projection_bytes=sum(len(layouts[x['id']]['target_ids'])*layouts[x['id']]['vocab_size']*2*
                                             (2 if x['repeat'] else 1) for x in items),
                    encoded_plan_fingerprint=fingerprint(layouts))
        print(json.dumps(totals,indent=2)); return
    if args.output is None: parser.error('--output required')
    run(args.model_dir,args.output)


if __name__=='__main__': main()
