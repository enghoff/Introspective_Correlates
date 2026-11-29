"""Fixed authored history-priming ledger, token boundaries and finite-grid reducer."""
import hashlib
import json
import math
from pathlib import Path
import re

DATA = Path(__file__).with_name('priming-data-v1.json')
CONDITIONS = ('GP','NB','CUE','NC','TB','NOM','NOM_NB','PASS')
CONTRASTS = ('A','B','N','P')
STOPWORDS = frozenset('while the a an they it was in on at of to near behind beside'.split())


def strict_loads(text):
    def reject(value): raise ValueError(f'Nonfinite JSON literal: {value}')
    return json.loads(text,parse_constant=reject)


def fingerprint(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),
                                    allow_nan=False).encode()).hexdigest()


def same(left,right):
    """Type-preserving JSON equality (False must not compare equal to 0)."""
    return fingerprint(left)==fingerprint(right)


def number(value):
    if type(value) not in (float,int) or not math.isfinite(value):
        raise ValueError('Expected a finite literal number')
    return float(value)


def load():
    data=strict_loads(DATA.read_text(encoding='utf-8'))
    if (data['conditions']!=list(CONDITIONS) or data['separator']!=' ' or
            data['renderer']!='raw_no_special_tokens' or
            len(data['prime_families'])!=4 or len(data['target_families'])!=4):
        raise ValueError('Changed declared ledger shape/profile')
    primes=data['prime_families']; targets=data['target_families']
    all_ids=[f['id'] for f in primes+targets]
    if len(set(all_ids))!=8: raise ValueError('Prime/target families must be disjoint')
    for family in primes+targets:
        if not all(isinstance(x,str) and x and x.isascii() for x in family.values()):
            raise ValueError('Expected nonempty ASCII family fields')
    for prime in primes:
        source_words=set(re.findall('[a-z]+',' '.join(prime.values()).lower()))-STOPWORDS-{prime['id']}
        for target in targets:
            target_words=set(re.findall('[a-z]+',' '.join(target.values()).lower()))-STOPWORDS-{target['id']}
            if source_words&target_words: raise ValueError('Cross-family content-word overlap')
    return data


def render_prime(family,condition):
    s,v,u,n,m,p=(family[k] for k in ('subject','verb','intransitive','noun','main_clause','pronoun'))
    texts=dict(GP=f'While {s} {v} {n} {m}.',NB=f'While {s} {u} {n} {m}.',
               CUE=f'While {s} {v}, {n} {m}.',NC=f'While {s} {u}, {n} {m}.',
               TB=f'While {s} {v} {n} {p} {m}.',NOM=f'While {s} {v} they {m}.',
               NOM_NB=f'While {s} {u} they {m}.',PASS=f'While {s} was {v} {n} {m}.')
    return texts[condition]


def plan(data):
    repeated={(x['prime'],x['target'],x['condition']) for x in data['repeat']}
    if len(repeated)!=2: raise ValueError('Expected two fixed repeat links')
    result=[]
    for prime in data['prime_families']:
        for target in data['target_families']:
            s,v,n=(target[k] for k in ('subject','verb','noun'))
            strings=[f'While {s} {v} {n},',f'While {s} {v}, {n}']
            for condition in CONDITIONS:
                prefix=render_prime(prime,condition)
                for string_index,target_text in enumerate(strings):
                    continuation=data['separator']+target_text
                    result.append(dict(id=f"{prime['id']}/{target['id']}/{condition}/{string_index}",
                        prime=prime['id'],target=target['id'],condition=condition,string=string_index,
                        prefix=prefix,continuation=continuation,text=prefix+continuation,
                        repeat=(prime['id'],target['id'],condition) in repeated))
    if len(result)!=256 or sum(x['repeat'] for x in result)!=4:
        raise ValueError('Incomplete fixed call ledger')
    if len({x['id'] for x in result})!=256: raise ValueError('Duplicate planned ID')
    return result


def encode(tokenizer,item,vocab_size):
    encoded=tokenizer(item['text'],add_special_tokens=False,return_offsets_mapping=True)
    ids=encoded['input_ids']; offsets=[list(x) for x in encoded['offset_mapping']]
    prefix_ids=tokenizer.encode(item['prefix'],add_special_tokens=False)
    n=len(prefix_ids); boundary=len(item['prefix'])
    if (n<1 or n>=len(ids) or ids[:n]!=prefix_ids or len(offsets)!=len(ids) or
            tokenizer.decode(ids,clean_up_tokenization_spaces=False)!=item['text'] or
            any(type(x) is not int or not 0<=x<vocab_size for x in ids) or
            any(a<boundary<b for a,b in offsets) or
            any(not 0<=a<b<=len(item['text']) for a,b in offsets) or
            any(a<boundary for a,b in offsets[n:]) or any(b>boundary for a,b in offsets[:n])):
        raise ValueError('Joint tokenization/causal boundary failure')
    layout=dict(ids=ids,offsets=offsets,boundary=boundary,prefix_tokens=n,vocab_size=vocab_size,
                target_positions=list(range(n,len(ids))),predictor_positions=list(range(n-1,len(ids)-1)),
                target_ids=ids[n:])
    check_layout(layout)
    return layout


def check_layout(layout):
    keys={'ids','offsets','boundary','prefix_tokens','vocab_size','target_positions',
          'predictor_positions','target_ids'}
    if set(layout)!=keys: raise ValueError('Changed layout fields')
    ids=layout['ids']; offsets=layout['offsets']; n=layout['prefix_tokens']; b=layout['boundary']
    vocab=layout['vocab_size']
    if (type(n) is not int or type(b) is not int or type(vocab) is not int or b<1 or vocab<1 or
            not isinstance(ids,list) or not 0<n<len(ids) or
            any(type(x) is not int or not 0<=x<vocab for x in ids) or
            not isinstance(offsets,list) or len(offsets)!=len(ids) or
            any(not isinstance(x,list) or len(x)!=2 or
                any(type(y) is not int for y in x) or not 0<=x[0]<x[1] for x in offsets)):
        raise ValueError('Malformed causal layout')
    if (layout['target_positions']!=list(range(n,len(ids))) or
            layout['predictor_positions']!=list(range(n-1,len(ids)-1)) or
            layout['target_ids']!=ids[n:] or any(y>b for x,y in offsets[:n]) or
            any(x<b for x,y in offsets[n:])):
        raise ValueError('Changed causal positions/target mask')
    for name in ('target_positions','predictor_positions','target_ids'):
        if not isinstance(layout[name],list) or any(type(x) is not int for x in layout[name]):
            raise ValueError('Noninteger causal positions/target IDs')


def check_metrics(metrics,layout):
    check_layout(layout)
    expected_keys={'target_log_probs','sum_log_probability_nats','normalization_residual_nats'}
    if set(metrics)!=expected_keys: raise ValueError('Changed metric fields')
    values=metrics['target_log_probs']
    if not isinstance(values,list) or len(values)!=len(layout['target_ids']) or not values:
        raise ValueError('Changed target-score mask/coverage')
    numeric=[number(x) for x in values]
    if any(x>0 for x in numeric): raise ValueError('Positive log probability')
    total=number(metrics['sum_log_probability_nats']); residual=number(metrics['normalization_residual_nats'])
    if abs(math.fsum(numeric)-total)>1e-10 or not 0<=residual<=1e-10:
        raise ValueError('Score sum/normalization inconsistency')
    return total


def contrasts(values):
    if set(values)!=set(CONDITIONS): raise ValueError('Incomplete prime conditions')
    x={k:number(v) for k,v in values.items()}
    return dict(A=math.fsum([x['GP'],-x['NB'],-x['CUE'],x['NC']]),
                B=math.fsum([x['TB'],-x['NB'],-x['CUE'],x['NC']]),
                N=math.fsum([x['GP'],-x['NB'],-x['NOM'],x['NOM_NB']]),
                P=x['GP']-x['PASS'])


def summarize(rows,data):
    planned=plan(data)
    if len(rows)!=len(planned): raise ValueError('Incomplete/duplicated result rows')
    cells={}; repeat_count=0
    for item,row in zip(planned,rows,strict=True):
        if not same(row['item'],item): raise ValueError('Result row differs from fixed ledger')
        layout=row['layout']
        total=check_metrics(row['metrics'],layout)
        if item['repeat']:
            if not same(row['repeat']['layout'],layout) or not same(row['repeat']['metrics'],row['metrics']):
                raise ValueError('Repeat layout/score disagreement')
            if row['repeat']['raw_sha256']!=row['raw_sha256']:
                raise ValueError('Raw repeat differs')
            repeat_count+=1
        elif 'repeat' in row: raise ValueError('Unplanned repeat')
        cells[(item['prime'],item['target'],item['condition'],item['string'])]=total
    if repeat_count!=4: raise ValueError('Repeat ledger mismatch')
    links=[]
    primes=[x['id'] for x in data['prime_families']]; targets=[x['id'] for x in data['target_families']]
    for prime in primes:
        for target in targets:
            values={c:cells[(prime,target,c,0)]-cells[(prime,target,c,1)] for c in CONDITIONS}
            links.append(dict(prime=prime,target=target,L=values,contrasts=contrasts(values)))
    def means(selected):
        return {k:math.fsum(x['contrasts'][k] for x in selected)/len(selected) for k in CONTRASTS}
    overall=means(links)
    prime_means={p:means([x for x in links if x['prime']==p]) for p in primes}
    target_means={t:means([x for x in links if x['target']==t]) for t in targets}
    deleted={**{f'prime/{p}':means([x for x in links if x['prime']!=p]) for p in primes},
             **{f'target/{t}':means([x for x in links if x['target']!=t]) for t in targets}}
    gates={k:overall[k]>=0.10 and all(x[k]>=0.05 for x in deleted.values()) for k in CONTRASTS}
    decision=('close_operational_comparator' if not gates['B'] else
              'consider_carrier_specification' if all(gates.values()) else 'close_weak_or_alternative_compatible')
    return dict(unique_calls=256,repeat_calls=repeat_count,total_calls=260,links=links,
        overall_nats=overall,prime_family_means_nats=prime_means,target_family_means_nats=target_means,
        delete_one_family_nats=deleted,gates=gates,decision=decision,main_study_qualified=False)
