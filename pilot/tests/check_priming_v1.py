"""Model-free controls of the actual priming reducer, projections and raw auditor.

Tiny layout reconstruction/model-file fixtures are explicit substitutes in the
artifact controls; the separate real-tokenizer preflight is not simulated here.
No inference, new weights or scientific target scores are involved.
"""
from copy import deepcopy
import json
import math
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'pilot/syntax'))
import priming_v1 as p
import run_priming_v1 as r

LAYOUT=dict(ids=[0,1,0],offsets=[[0,1],[1,2],[2,3]],boundary=1,prefix_tokens=1,
            vocab_size=2,target_positions=[1,2],predictor_positions=[0,1],target_ids=[1,0])
PASSED=[]


def reject(name,call):
    try: call()
    except (ValueError,KeyError,TypeError): PASSED.append(name); return
    raise AssertionError('Accepted deliberate fault: '+name)


def table_rows(data,cell):
    rows=[]
    for item in p.plan(data):
        value=cell(item)
        total=(min(value,0) if item['string']==0 else -max(value,0))
        metrics=dict(target_log_probs=[total/2,total/2],sum_log_probability_nats=total,
                     normalization_residual_nats=0.)
        row=dict(item=item,layout=deepcopy(LAYOUT),metrics=metrics,raw_sha256='0'*64)
        if item['repeat']: row['repeat']=deepcopy({k:v for k,v in row.items() if k!='item'})
        rows.append(row)
    return rows


def main():
    import torch
    from safetensors.torch import save_file
    torch.set_num_threads(4)
    data=p.load()
    raw=torch.tensor([[0,math.log(2)],[math.log(4),0]],dtype=torch.bfloat16)
    got=r.reduce_projection(raw,LAYOUT)
    # Stable Python exp/fsum reconstruction of BF16 values; no project normalizer.
    expected=[]
    for values,target in zip(raw.tolist(),[1,0],strict=True):
        top=max(values)
        expected.append(values[target]-top-math.log(math.fsum(math.exp(x-top) for x in values)))
    assert max(abs(x-y) for x,y in zip(expected,got['target_log_probs']))<1e-14
    assert abs(math.fsum(expected)-got['sum_log_probability_nats'])<1e-14
    PASSED.append('BF16 tabulated projection / independent stable normalization')
    assert p.contrasts(dict(zip(p.CONDITIONS,[1,2,4,8,16,32,64,128],strict=True)))==dict(A=3.,B=18.,N=31.,P=-127.)
    PASSED.append('asymmetric tabulated L values / all four contrast orientations')
    result=p.summarize(table_rows(data,lambda x:.4 if x['condition'] in ('GP','TB') else 0.),data)
    assert result['overall_nats']==dict.fromkeys(p.CONTRASTS,.4)
    assert all(result['gates'].values()) and result['decision']=='consider_carrier_specification'
    zero=p.summarize(table_rows(data,lambda x:0.),data)
    assert zero['overall_nats']==dict.fromkeys(p.CONTRASTS,0.) and not any(zero['gates'].values())
    swapped=p.summarize(table_rows(data,lambda x:-.4 if x['condition'] in ('GP','TB') else 0.),data)
    assert swapped['overall_nats']==dict.fromkeys(p.CONTRASTS,-.4)
    PASSED.append('complete 256-cell positive / null / target-swap sign controls')
    edge=p.summarize(table_rows(data,lambda x:.1 if x['condition'] in ('GP','TB') else 0.),data)
    below=p.summarize(table_rows(data,lambda x:math.nextafter(.1,0.) if x['condition'] in ('GP','TB') else 0.),data)
    assert all(edge['gates'].values()) and not any(below['gates'].values())
    primes=[x['id'] for x in data['prime_families']]
    for small,expected_gate in [(.05,True),(.049999,False)]:
        deletion_edge=p.summarize(table_rows(data,lambda x: (.5 if x['prime']==primes[0] else small)
                                if x['condition'] in ('GP','TB') else 0.),data)
        assert all(x>=.1 for x in deletion_edge['overall_nats'].values())
        assert all(x is expected_gate for x in deletion_edge['gates'].values())
    PASSED.append('deletion gate boundary / below boundary with overall magnitude passing')
    uneven=p.summarize(table_rows(data,lambda x: (0. if x['prime']==primes[0] else .1)
                      if x['condition'] in ('GP','TB') else 0.),data)
    assert not any(uneven['gates'].values())
    opposing=p.summarize(table_rows(data,lambda x: (-.2 if x['prime']==primes[0] else .2)
                        if x['condition'] in ('GP','TB') else 0.),data)
    assert all(opposing['gates'].values()) and opposing['prime_family_means_nats'][primes[0]]['A']<0
    PASSED.append('inclusive magnitude boundary / adjacent failure / deletion limits')
    # Direct actual-layout guards, rather than a parallel fake scoring function.
    changes={
        'wrong causal positions':lambda q:q.update(predictor_positions=[1,2]),
        'dropped first target':lambda q:q.update(target_ids=[0],target_positions=[2],predictor_positions=[1]),
        'prime token included':lambda q:q.update(target_ids=[0,1,0],target_positions=[0,1,2],predictor_positions=[0,0,1]),
        'changed target mask':lambda q:q.update(target_positions=[1,1]),
        'boundary crossing':lambda q:q.update(offsets=[[0,2],[1,2],[2,3]]),
        'boolean token ID':lambda q:q.update(ids=[False,1,0]),
        'boolean target positions/IDs':lambda q:q.update(target_positions=[True,2],
                 predictor_positions=[False,True],target_ids=[True,False]),
    }
    for name,change in changes.items():
        bad=deepcopy(LAYOUT); change(bad)
        reject(name,lambda:r.reduce_projection(raw,bad))
    for value in [float('nan'),float('inf'),True]:
        bad=deepcopy(got); bad['sum_log_probability_nats']=value
        reject('nonfinite/boolean score '+str(value),lambda:p.check_metrics(bad,LAYOUT))
    reject('nonfinite JSON',lambda:p.strict_loads('{"score":NaN}'))
    reject('wrong projection precision',lambda:r.reduce_projection(raw.float(),LAYOUT))
    bad_raw=raw.clone(); bad_raw[0,0]=float('nan')
    reject('nonfinite projection',lambda:r.reduce_projection(bad_raw,LAYOUT))
    # Actual full audit reconstruction on 260 retained tiny tensors, with only
    # tokenizer_layout replaced and one synthetic model-file identity. All live
    # source/protocol checks, inventories, row descriptors, metrics and gates run.
    with tempfile.TemporaryDirectory(prefix='ic-priming-fixture-') as temporary:
        output=Path(temporary)/'artifact'; output.mkdir()
        model=Path(temporary)/'model'; model.mkdir()
        (model/'fixture-model').write_bytes(b'model-free identity fixture')
        layouts={x['id']:deepcopy(LAYOUT) for x in p.plan(data)}
        signature=dict(r.PROFILE,executable_sources_sha256={x:r.sha(ROOT/x) for x in r.LIVE},
                       input_sources_sha256={x.relative_to(ROOT).as_posix():r.sha(x) for x in [p.DATA,r.PROTOCOL]},
                       planned_fingerprint=p.fingerprint(p.plan(data)),encoded_plan_fingerprint=p.fingerprint(layouts),
                       model_files_sha256={'fixture-model':r.sha(model/'fixture-model')})
        for name in set(signature['executable_sources_sha256'])|set(signature['input_sources_sha256']):
            target=output/'source-snapshot'/name; target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes((ROOT/name).read_bytes())
        rows=[]
        for item in p.plan(data):
            record={}
            for repeat in [False,True] if item['repeat'] else [False]:
                name=r.raw_name(item,repeat); path=output/name; path.parent.mkdir(exist_ok=True)
                save_file({'projected_logits':raw},str(path))
                part=dict(layout=deepcopy(LAYOUT),metrics=deepcopy(got),raw_path=name,
                          raw_sha256=r.sha(path),raw_shape=[2,2],raw_dtype='bfloat16')
                if repeat: record['repeat']=part
                else: record=part
            record['item']=item; rows.append(record)
        def write_json(name,value):
            (output/name).write_text(json.dumps(value,allow_nan=False),encoding='utf-8')
        def write_rows():
            (output/'events.jsonl').write_text('\n'.join(json.dumps(x,allow_nan=False) for x in rows)+'\n',encoding='utf-8')
        write_json('encoded-plan.json',layouts); write_rows()
        write_json('summary.json',dict(result=p.summarize(rows,data)))
        manifest=dict(signature=signature,model_dir=str(model))
        def seal():
            manifest['files']={x.relative_to(output).as_posix():r.sha(x) for x in output.rglob('*')
                               if x.is_file() and x!=output/'manifest.json'}
            write_json('manifest.json',manifest)
            return r.sha(output/'manifest.json')
        def audit(): return r.audit(output,seal())
        with patch.object(r,'tokenizer_layout',return_value=(None,layouts)):
            assert audit()['result']['decision']=='close_operational_comparator'
            PASSED.append('actual trusted-digest artifact audit / 260 tiny raw tensors')
            baseline=deepcopy(rows)
            for name,change in changes.items():
                rows[:]=deepcopy(baseline); change(rows[0]['layout']); write_rows()
                reject('raw audit: '+name,audit)
            rows[:]=deepcopy(baseline); write_rows()
            summary=p.summarize(rows,data)
            summary['gates']={k:int(v) for k,v in summary['gates'].items()}
            summary['main_study_qualified']=0
            write_json('summary.json',dict(result=summary))
            reject('boolean summary values changed to integers',audit)
            write_json('summary.json',dict(result=p.summarize(rows,data)))
            manifest['signature']['use_cache']=0
            reject('boolean profile changed to integer',audit)
            manifest['signature']['use_cache']=False
            summary=p.summarize(rows,data); summary['decision']='consider_carrier_specification'
            write_json('summary.json',dict(result=summary))
            reject('inconsistent aggregate label',audit)
            write_json('summary.json',dict(result=p.summarize(rows,data)))
            rows[0]['metrics']['target_log_probs'][0]-=.01
            rows[0]['metrics']['sum_log_probability_nats']-=.01; write_rows()
            reject('self-consistent score disagrees with raw logits',audit)
            rows[:]=deepcopy(baseline); write_rows()
            (output/'raw/unlisted.txt').write_text('unlisted')
            reject('unlisted raw artifact',audit)
            (output/'raw/unlisted.txt').unlink()
            saved=manifest['signature']['planned_fingerprint']
            manifest['signature']['planned_fingerprint']='0'*64
            reject('changed planned fingerprint',audit)
            manifest['signature']['planned_fingerprint']=saved
            original=seal()
            reject('incorrect trusted manifest digest',lambda:r.audit(output,'0'*64))
            assert r.audit(output,original)['rows']==256
    print(json.dumps(dict(scope='model-free controls; mocked tiny tokenizer/model identity only in artifact fixture',
                          passed=PASSED,count=len(PASSED)),indent=2))


if __name__=='__main__': main()
