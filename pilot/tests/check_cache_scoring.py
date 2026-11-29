"""Eight canonical forwards for the declared existing-model cache preflight."""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import math
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'pilot'), str(ROOT/'pilot/syntax')]
from resources import limit_threads, start_guard

INPUTS = [("The room is quiet.", " A window is open."),
          ("The notebook has a blue cover.", " It rests on a wooden shelf.")]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError('Preserve existing output')
    limit_threads()
    guard = start_guard()
    import torch
    from safetensors.torch import save_file
    from checkpoints import build_signature, make_reader
    torch.set_num_threads(4)
    torch.manual_seed(1729)
    output = args.output
    output.mkdir(parents=True)
    model_dir = Path('D:/ic-data/qwen-1.5b-instruct')
    signature = build_signature(model_dir, 'qwen15')
    protocol = ROOT/'docs/cache-scoring-preflight-v1.md'
    signature.update(renderer='raw_joint_text_no_special_tokens', system=None,
                     use_cache='explicit full/prefix/continuation branches',
                     protocol_sha256=sha(protocol), preflight_source_sha256=sha(Path(__file__)))
    for p in [Path(__file__),protocol,ROOT/'pilot/resources.py',ROOT/'pilot/syntax/checkpoints.py',
              ROOT/'pilot/modeling.py',ROOT/'pilot/run.py']:
        dest = output/'source-snapshot'/p.relative_to(ROOT)
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(p.read_bytes())
    manifest = dict(signature=signature, git_commit=subprocess.check_output(
        ['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        working_tree_dirty=bool(subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True)))
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    reader = make_reader(model_dir,'qwen15')
    layouts=[]
    for prefix, continuation in INPUTS:
        text=prefix+continuation
        encoded=reader.tokenizer(text,add_special_tokens=False,return_offsets_mapping=True)
        ids=encoded['input_ids']; offsets=encoded['offset_mapping']
        prefix_ids=reader.tokenizer.encode(prefix,add_special_tokens=False)
        n=len(prefix_ids)
        if (ids[:n]!=prefix_ids or n<1 or n>=len(ids) or
                reader.tokenizer.decode(ids,clean_up_tokenization_spaces=False)!=text or
                any(a<len(prefix)<b for a,b in offsets) or
                any(a<len(prefix) for a,b in offsets[n:])):
            raise ValueError('Joint causal boundary failed')
        layouts.append(dict(prefix=prefix,continuation=continuation,ids=ids,offsets=offsets,prefix_tokens=n))
    (output/'encoded-inputs.json').write_text(json.dumps(layouts,indent=2)+'\n',encoding='utf-8')
    rows=[]; calls=0; started=time.monotonic()
    def retain(name,tensor):
        path=output/(name+'.safetensors')
        if path.exists(): raise ValueError('Refuse replacement')
        save_file({'logits':tensor},str(path))
        if tensor.dtype!=torch.bfloat16 or not torch.isfinite(tensor).all():
            raise ValueError('Unexpected raw logit profile')
    def scores(logits,targets):
        normalized=torch.log_softmax(logits.double(),dim=-1)
        residual=float(torch.logsumexp(normalized,dim=-1).abs().max())
        values=normalized.gather(1,targets[:,None]).flatten()
        return values,residual
    with torch.inference_mode():
        for i,layout in enumerate(layouts):
            sequence=torch.tensor([layout['ids']],dtype=torch.long)
            n=layout['prefix_tokens']; targets=sequence[0,n:]
            full=reader.model(input_ids=sequence,use_cache=False).logits[0].cpu().contiguous(); calls+=1
            retain(f'{i}-full',full)
            initial=reader.model(input_ids=sequence[:,:n],use_cache=True); calls+=1
            initial_logits=initial.logits[0].cpu().contiguous(); retain(f'{i}-prefix',initial_logits)
            cache=initial.past_key_values
            original={f'layer{j}-{kind}':tensor.cpu().contiguous().clone()
                      for j,(key,value) in enumerate(zip(cache.key_cache,cache.value_cache,strict=True))
                      for kind,tensor in [('k',key),('v',value)]}
            save_file(original,str(output/f'{i}-prefix-cache.safetensors'))
            branches=[copy.deepcopy(cache),copy.deepcopy(cache)]
            positions=torch.arange(n,sequence.shape[1],dtype=torch.long)
            suffix=[]
            for branch,branch_cache in enumerate(branches):
                result=reader.model(input_ids=sequence[:,n:],past_key_values=branch_cache,use_cache=True,
                    attention_mask=torch.ones_like(sequence),cache_position=positions,position_ids=positions[None,:])
                calls+=1
                tensor=result.logits[0].cpu().contiguous(); retain(f'{i}-cached{branch}',tensor); suffix.append(tensor)
            cache_unchanged=all(torch.equal(original[f'layer{j}-{kind}'],tensor)
                for j,(key,value) in enumerate(zip(cache.key_cache,cache.value_cache,strict=True))
                for kind,tensor in [('k',key),('v',value)])
            full_scores,r0=scores(full[n-1:-1],targets)
            cache_scores,r1=scores(torch.cat((initial_logits[-1:],suffix[0][:-1])),targets)
            wrong_scores,r2=scores(full[n:],targets)
            difference=(full_scores-cache_scores).abs()
            row=dict(input=i,full_target_log_probs=full_scores.tolist(),cached_target_log_probs=cache_scores.tolist(),
                     max_token_difference_nats=float(difference.max()),
                     summed_difference_nats=abs(float(full_scores.sum()-cache_scores.sum())),
                     wrong_position_max_difference_nats=float((full_scores-wrong_scores).abs().max()),
                     normalization_residual_nats=max(r0,r1,r2),cache_unchanged=cache_unchanged,
                     identity_cache_logits_exact=bool(torch.equal(suffix[0],suffix[1])))
            row['strict_agreement']=row['max_token_difference_nats']<=1e-4 and row['summed_difference_nats']<=1e-4
            row['controls_passed']=(cache_unchanged and row['identity_cache_logits_exact'] and
                row['wrong_position_max_difference_nats']>1e-3 and row['normalization_residual_nats']<=1e-10)
            if not all(math.isfinite(v) for key,v in row.items() if isinstance(v,float)):
                raise ValueError('Nonfinite derived metadata')
            rows.append(row)
            with (output/'events.jsonl').open('a',encoding='utf-8') as stream:
                stream.write(json.dumps(row,allow_nan=False)+'\n')
            guard.check()
    if calls!=8: raise ValueError('Forward ledger mismatch')
    summary=dict(forward_calls=calls,inputs=len(rows),strict_agreement=all(r['strict_agreement'] for r in rows),
                 controls_passed=all(r['controls_passed'] for r in rows),elapsed_scoring_seconds=time.monotonic()-started,
                 resources=guard.read(),rows=rows,semantic_qualification=False)
    (output/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    manifest.update(files={p.relative_to(output).as_posix():sha(p) for p in sorted(output.rglob('*'))
                           if p.is_file() and p.name!='manifest.json'})
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps(dict(manifest_sha256=sha(output/'manifest.json'),summary=summary),indent=2),flush=True)


if __name__=='__main__': main()
