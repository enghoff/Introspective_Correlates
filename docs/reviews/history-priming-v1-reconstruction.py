import json, hashlib, math, struct, itertools, time
from pathlib import Path
import numpy as np
from tokenizers import Tokenizer
started=time.monotonic()
root=Path('D:/introspective-correlates'); base=Path('D:/ic-data/history-priming-v1-attempt2')
def load(p): return json.loads(p.read_text(encoding='utf-8'))
def sha(p):
 with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def fp(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
manifest=load(base/'manifest.json'); sig=manifest['signature']; ledger=load(root/'pilot/syntax/priming-data-v1.json')
assert sha(base/'manifest.json')=='257d04d8cf539344107b267308ab5d4cf9d011abd9e00edf21fed261ea000a68'
assert {x.relative_to(base).as_posix() for x in base.rglob('*') if x.is_file() and x.name!='manifest.json'}==set(manifest['files'])
for name,h in manifest['files'].items(): assert sha(base/name)==h, name
for section in ['executable_sources_sha256','input_sources_sha256']:
 for name,h in sig[section].items(): assert sha(root/name)==sha(base/'source-snapshot'/name)==h, name
model=Path(manifest['model_dir'])
for name,h in sig['model_files_sha256'].items(): assert sha(model/name)==h, name
assert manifest['git_commit']=='fef5377cf27441808259910a52dab796978e35eb' and manifest['working_tree_dirty'] is False
assert sig['device']=='cpu' and sig['precision']=='bfloat16' and sig['normalization_precision']=='float64'
assert sig['seed']==1729 and sig['threads']==4 and sig['attention']=='eager' and sig['use_cache'] is False
vocab=load(model/'config.json')['vocab_size']; tokenizer=Tokenizer.from_file(str(model/'tokenizer.json'))
primes=ledger['prime_families']; targets=ledger['target_families']; conds=['GP','NB','CUE','NC','TB','NOM','NOM_NB','PASS']
repeatkeys={(x['prime'],x['target'],x['condition']) for x in ledger['repeat']}
items=[]; layouts={}
for p,t,c,j in itertools.product(primes,targets,conds,range(2)):
 s,v,u,n,m,pron=(p[k] for k in ['subject','verb','intransitive','noun','main_clause','pronoun'])
 # Direct protocol transcription, without calling the project renderer.
 text_by_c={'GP':f'While {s} {v} {n} {m}.','NB':f'While {s} {u} {n} {m}.','CUE':f'While {s} {v}, {n} {m}.','NC':f'While {s} {u}, {n} {m}.','TB':f'While {s} {v} {n} {pron} {m}.','NOM':f'While {s} {v} they {m}.','NOM_NB':f'While {s} {u} they {m}.','PASS':f'While {s} was {v} {n} {m}.'}
 prefix=text_by_c[c]; ts,tv,tn=(t[k] for k in ['subject','verb','noun'])
 cont=' '+([f'While {ts} {tv} {tn},',f'While {ts} {tv}, {tn}'][j]); text=prefix+cont
 id='/'.join([p['id'],t['id'],c,str(j)])
 item=dict(id=id,prime=p['id'],target=t['id'],condition=c,string=j,prefix=prefix,continuation=cont,text=text,repeat=(p['id'],t['id'],c) in repeatkeys)
 items.append(item); enc=tokenizer.encode(text,add_special_tokens=False); pe=tokenizer.encode(prefix,add_special_tokens=False); nt=len(pe.ids); b=len(prefix)
 assert enc.ids[:nt]==pe.ids and tokenizer.decode(enc.ids,skip_special_tokens=False)==text
 assert all(not (a<b<z) for a,z in enc.offsets) and all(z<=b for a,z in enc.offsets[:nt]) and all(a>=b for a,z in enc.offsets[nt:])
 layouts[id]=dict(ids=enc.ids,offsets=[list(x) for x in enc.offsets],boundary=b,prefix_tokens=nt,vocab_size=vocab,target_positions=list(range(nt,len(enc.ids))),predictor_positions=list(range(nt-1,len(enc.ids)-1)),target_ids=enc.ids[nt:])
assert fp(items)==sig['planned_fingerprint'] and fp(layouts)==sig['encoded_plan_fingerprint']
assert fp(layouts)==fp(load(base/'encoded-plan.json'))
rows=[json.loads(x) for x in (base/'events.jsonl').read_text().splitlines()]
assert len(rows)==256 and len({x['item']['id'] for x in rows})==256
calls=0; token_count=0; input_count=0; raw_bytes=0; max_tok=0; max_sumdiff=0.; max_norm=0.; max_tokdiff=0.; repeats=[]; scores={}
def read_raw(path):
 blob=path.read_bytes(); size=struct.unpack('<Q',blob[:8])[0]; header=json.loads(blob[8:8+size]); assert set(header)=={'projected_logits'}
 spec=header['projected_logits']; assert spec['dtype']=='BF16'; low,high=spec['data_offsets']; assert low==0 and high==len(blob)-8-size
 bits=np.frombuffer(blob,offset=8+size,dtype='<u2').reshape(spec['shape'])
 vals=(bits.astype(np.uint32)<<16).view(np.float32).astype(np.float64)
 assert np.isfinite(vals).all(); return bits,vals
for row,item in zip(rows,items,strict=True):
 assert fp(row['item'])==fp(item)
 layout=layouts[item['id']]
 for repeated,record in [(False,row)]+([(True,row['repeat'])] if item['repeat'] else []):
  assert fp(record['layout'])==fp(layout)
  expected='raw/'+item['id'].replace('/','__')+('__repeat' if repeated else '')+'.safetensors'
  assert record['raw_path']==expected and sha(base/expected)==record['raw_sha256']
  bits,raw=read_raw(base/expected); assert list(raw.shape)==record['raw_shape']==[len(layout['target_ids']),vocab] and record['raw_dtype']=='bfloat16'
  vals=[]
  for vector,targetid in zip(raw,layout['target_ids'],strict=True):
   # Equal BF16 values combined into multiplicities; compensated sum is independent of torch.log_softmax.
   levels,counts=np.unique(vector,return_counts=True); peak=float(levels[-1])
   weights=[int(n)*math.exp(float(x)-peak) for x,n in zip(levels,counts,strict=True)]
   logz=peak+math.log(math.fsum(weights)); vals.append(float(vector[targetid])-logz)
   residue=abs(math.log(math.fsum(int(n)*math.exp(float(x)-logz) for x,n in zip(levels,counts,strict=True))))
   max_norm=max(max_norm,residue)
  score=math.fsum(vals); saved=record['metrics']; max_sumdiff=max(max_sumdiff,abs(score-saved['sum_log_probability_nats'])); max_tokdiff=max(max_tokdiff,max(abs(a-b) for a,b in zip(vals,saved['target_log_probs'],strict=True)))
  assert saved['normalization_residual_nats']<=1e-10
  if not repeated: scores[item['id']]=score; original_bits=bits.copy(); original_vals=vals
  else:
   assert np.array_equal(bits,original_bits) and vals==original_vals and record['raw_sha256']==row['raw_sha256']
   repeats.append(item['id'])
  calls+=1; token_count+=len(vals); input_count+=len(layout['ids']); raw_bytes+=raw.nbytes//4; max_tok=max(max_tok,len(layout['ids']))
links=[]; max_L=0.; max_C=0.
stored=load(base/'summary.json'); supplied=stored['result']; savedlinks={(x['prime'],x['target']):x for x in supplied['links']}
for p,t in itertools.product(primes,targets):
 a,b=p['id'],t['id']; L={c:scores[f'{a}/{b}/{c}/0']-scores[f'{a}/{b}/{c}/1'] for c in conds}
 C={'A':math.fsum([L['GP'],-L['NB'],-L['CUE'],L['NC']]),'B':math.fsum([L['TB'],-L['NB'],-L['CUE'],L['NC']]),'N':math.fsum([L['GP'],-L['NB'],-L['NOM'],L['NOM_NB']]),'P':L['GP']-L['PASS']}
 links.append(dict(prime=a,target=b,L=L,contrasts=C))
 max_L=max(max_L,max(abs(L[c]-savedlinks[a,b]['L'][c]) for c in conds)); max_C=max(max_C,max(abs(C[c]-savedlinks[a,b]['contrasts'][c]) for c in C))
def means(xs): return {c:math.fsum(x['contrasts'][c] for x in xs)/len(xs) for c in ['A','B','N','P']}
overall=means(links); primeMeans={p['id']:means([x for x in links if x['prime']==p['id']]) for p in primes}; targetMeans={t['id']:means([x for x in links if x['target']==t['id']]) for t in targets}
deletions={axis+'/'+f['id']:means([x for x in links if x[axis]!=f['id']]) for axis,fs in [('prime',primes),('target',targets)] for f in fs}
gates={c:overall[c]>=.10 and all(v[c]>=.05 for v in deletions.values()) for c in overall}
rebuilt={'overall_nats':overall,'prime_family_means_nats':primeMeans,'target_family_means_nats':targetMeans,'delete_one_family_nats':deletions}
def differences(a,b):
 if isinstance(a,dict): return max(differences(a[k],b[k]) for k in a)
 return abs(a-b)
max_agg=max(differences(v,supplied[k]) for k,v in rebuilt.items()); assert gates==supplied['gates']
assert gates=={'A':True,'B':True,'N':False,'P':True} and supplied['decision']=='close_weak_or_alternative_compatible' and supplied['main_study_qualified'] is False
head=load(Path('D:/ic-data/history-priming-headroom-v4.json')); he=load(Path('D:/ic-data/history-priming-headroom-v4-exit.json')); terminal=load(Path('D:/ic-data/history-priming-v1-attempt2-exit.json')); policy=load(Path('D:/ic-data/history-priming-v1-attempt2-attempt-policy.json'))
samples=head['samples']; gaps=[b['elapsed_seconds']-a['elapsed_seconds'] for a,b in zip(samples,samples[1:])]; frees=[x['available_physical_bytes'] for x in samples]
assert len(samples)==61 and samples[-1]['elapsed_seconds']>=30 and min(gaps)>=.45 and max(gaps)<=.75 and min(frees)>=9126805504 and head['ready'] is True
assert sha(Path('D:/ic-data/history-priming-headroom-v4.json'))==policy['readiness_sha256']==he['check_sha256']
assert sha(Path('D:/ic-data/history-priming-headroom-v4-exit.json'))==policy['readiness_exit_sha256']
assert sha(root/'docs/history-priming-resource-disposition.md')==sha(Path('D:/ic-data/history-priming-v1-attempt2-resource-disposition.md'))==policy['disposition_sha256']
assert sha(Path('D:/ic-data/history-priming-v1-attempt2.log'))==terminal['console_sha256']
from datetime import datetime
latency=(datetime.fromisoformat(terminal['started_utc'])-datetime.fromisoformat(head['ended_utc'])).total_seconds()
assert 0<=latency<=15 and terminal['exit_code']==0 and terminal['child_reaped'] is True and terminal['timed_out'] is False and terminal['elapsed_seconds']<840
print(json.dumps(dict(scope='Independent read-only reconstruction; no project imports, model loading, inference, new downloads or writes',manifest_sha256=sha(base/'manifest.json'),artifact_files_verified=len(manifest['files']),model_files_verified=len(sig['model_files_sha256']),calls=calls,unique=len(rows),repeats=repeats,input_tokens=input_count,target_tokens=token_count,raw_projection_bytes=raw_bytes,max_sequence_tokens=max_tok,max_token_score_difference_nats=max_tokdiff,max_sequence_score_difference_nats=max_sumdiff,max_L_difference_nats=max_L,max_contrast_difference_nats=max_C,max_aggregate_difference_nats=max_agg,max_grouped_normalization_residual_nats=max_norm,links=links,**rebuilt,gates=gates,deletion_minima={c:min(v[c] for v in deletions.values()) for c in overall},readiness=dict(samples=len(samples),duration=samples[-1]['elapsed_seconds'],gaps=[min(gaps),max(gaps)],min_bytes=min(frees),max_bytes=max(frees),launch_latency_seconds=latency),resource_summary=stored['resources'],elapsed_review_seconds=time.monotonic()-started),indent=2))