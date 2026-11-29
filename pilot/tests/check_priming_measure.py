"""Exercise frozen production measure with tabulated fake projections/tokenizer.

No language-model inference or scientific target scores. This fills a software
path absent from the tiny artifact fixture, without changing frozen source.
"""
import hashlib
import json
import math
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'pilot/syntax'))
from priming_v1 import encode
from run_priming_v1 import measure,raw_name


class CharacterTokenizer:
    def __call__(self,text,add_special_tokens,return_offsets_mapping):
        assert add_special_tokens is False and return_offsets_mapping is True
        return dict(input_ids=[ord(x) for x in text],offset_mapping=[(i,i+1) for i in range(len(text))])
    def encode(self,text,add_special_tokens):
        assert add_special_tokens is False
        return [ord(x) for x in text]
    def decode(self,ids,clean_up_tokenization_spaces):
        assert clean_up_tokenization_spaces is False
        return ''.join(chr(x) for x in ids)


def main():
    import torch
    from safetensors.torch import load_file
    torch.set_num_threads(4)
    tokenizer=CharacterTokenizer()
    item=dict(id='software/tabulated/GP/0',prefix='P',continuation=' ab',text='P ab')
    layout=encode(tokenizer,item,128)
    assert layout['predictor_positions']==[0,1,2] and layout['target_ids']==[32,97,98]
    table=torch.zeros((4,128),dtype=torch.bfloat16)
    table[0,32]=math.log(2); table[1,97]=math.log(4)
    table[2,98]=math.log(8); table[3,98]=math.log(16)
    class TableModel:
        config=SimpleNamespace(vocab_size=128)
        calls=0
        def __call__(self,input_ids,use_cache):
            assert input_ids.tolist()==[[80,32,97,98]] and use_cache is False
            self.calls+=1
            return SimpleNamespace(logits=table.unsqueeze(0))
    model=TableModel(); reader=SimpleNamespace(model=model,tokenizer=tokenizer)
    checks=[]
    with tempfile.TemporaryDirectory(prefix='ic-priming-measure-') as temp:
        output=Path(temp)
        row=measure(reader,item,layout,output)
        saved=load_file(str(output/row['raw_path']))['projected_logits']
        assert torch.equal(saved,table[:3])
        expected=[]
        for index,target in enumerate([32,97,98]):
            values=table[index].tolist(); top=max(values)
            expected.append(values[target]-top-math.log(math.fsum(math.exp(x-top) for x in values)))
        assert max(abs(x-y) for x,y in zip(expected,row['metrics']['target_log_probs']))<1e-14
        assert abs(math.fsum(expected)-row['metrics']['sum_log_probability_nats'])<1e-14
        checks.append('actual measure uses complete joint IDs / predecessor rows / first target')
        repeated=measure(reader,item,layout,output,True)
        assert repeated['raw_sha256']==row['raw_sha256'] and model.calls==2
        checks.append('two fake forwards / exact retained repeat')
        original=(output/row['raw_path']).read_bytes()
        try: measure(reader,item,layout,output)
        except ValueError: pass
        else: raise AssertionError('Replaced original raw result')
        assert (output/row['raw_path']).read_bytes()==original
        checks.append('existing raw retained without replacement (forward precedes path check)')
        class FloatModel:
            config=SimpleNamespace(vocab_size=128)
            def __call__(self,**kwargs): return SimpleNamespace(logits=table.float().unsqueeze(0))
        bad_item=dict(item,id='software/wrong-precision/GP/0')
        try: measure(SimpleNamespace(model=FloatModel(),tokenizer=tokenizer),bad_item,layout,output)
        except ValueError: pass
        else: raise AssertionError('Accepted FP32 projection')
        preserved=load_file(str(output/raw_name(bad_item)))['projected_logits']
        assert preserved.dtype==torch.float32 and torch.equal(preserved,table[:3].float())
        checks.append('available raw saved before precision validation failure')
    print(json.dumps(dict(scope='actual frozen measure; tabulated fake model and character tokenizer only',
                          source_sha256=hashlib.sha256((ROOT/'pilot/syntax/run_priming_v1.py').read_bytes()).hexdigest(),
                          passed=checks),indent=2))


if __name__=='__main__': main()
