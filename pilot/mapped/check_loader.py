"""Tiny random-Qwen software parity, malformed headers and native trim path."""

import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import struct

import torch
from safetensors.torch import save_file
from transformers import AutoModelForCausalLM,Qwen2Config

from loader import MappedReader,NativeTrimmer,header


class CounterTrimmer:
    def __init__(self,fail=None):
        self.counts = {}
        self.fail = fail
        self.elapsed_seconds = 0.

    def trim(self,label):
        if label == self.fail:
            raise OSError("deliberate trim failure")
        self.counts[label] = self.counts.get(label,0)+1


def observe(model,ids,replace=False):
    observed = {}

    def capture_fourteen(_module,args):
        hidden = args[0]
        observed["h14_before"] = hidden[0,18 if len(ids)>=19 else -1].detach().clone()
        if replace:
            proposed = hidden.clone()
            if replace != "sham":
                proposed[0,18] = .25
            observed["h14_after"] = proposed[0,18].detach().clone()
            return (proposed,*args[1:])
        observed["h14_after"] = observed["h14_before"].clone()

    def capture_twenty_four(_module,args):
        observed["h24"] = args[0][0,18 if len(ids)>=19 else -1].detach().clone()

    a = model.model.layers[14].register_forward_pre_hook(capture_fourteen)
    b = model.model.layers[24].register_forward_pre_hook(capture_twenty_four)
    try:
        with torch.inference_mode():
            observed["logits"] = model(input_ids=torch.tensor([ids]),use_cache=False).logits[0].clone()
    finally:
        a.remove();b.remove()
    return observed


def same(left,right,keys=None):
    return all(torch.equal(left[k],right[k]) for k in (left if keys is None else keys))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(4)
    torch.manual_seed(1729)
    torch.use_deterministic_algorithms(True)
    config = Qwen2Config(vocab_size=64,hidden_size=32,intermediate_size=64,num_hidden_layers=28,
                         num_attention_heads=4,num_key_value_heads=2,max_position_embeddings=32768,
                         rope_theta=1000000.,tie_word_embeddings=True,use_sliding_window=False,sliding_window=None)
    config.save_pretrained(args.output)
    normal = AutoModelForCausalLM.from_config(config,torch_dtype=torch.bfloat16,attn_implementation="eager").eval().requires_grad_(False)
    weights = args.output/"model.safetensors"
    save_file({k:v.clone().contiguous() for k,v in normal.state_dict().items() if k != "lm_head.weight"},str(weights))
    digest_before = hashlib.sha256(weights.read_bytes()).hexdigest()
    trimmer = CounterTrimmer()
    mapped = MappedReader(args.output,weights,trimmer=trimmer)
    passed = []

    def check(name,condition):
        if not condition:
            raise AssertionError(name)
        passed.append(name)

    def reject(name,operation):
        try:
            operation()
        except (ValueError,KeyError,TypeError,OSError):
            passed.append(name)
        else:
            raise AssertionError(name+" accepted")

    check("all_parameter_values_match",all(torch.equal(v,mapped.model.state_dict()[k]) for k,v in normal.state_dict().items()))
    check("all_nonpersistent_buffers_match",all(torch.equal(v,dict(mapped.model.named_buffers())[k]) for k,v in normal.named_buffers()))
    check("all_parameters_readonly_mapping_backed",mapped.check_storage()["all_parameters_mapped"])
    check("tied_head_restored",mapped.model.lm_head.weight is mapped.model.model.embed_tokens.weight)
    ids = [1+i%60 for i in range(29)]
    for length in (10,29):
        direct,view = observe(normal,ids[:length]),observe(mapped.model,ids[:length])
        check("full_logits_features_exact_length"+str(length),same(direct,view))
    check("each_postmodule_trim_called_twice",trimmer.counts == {"constructed":1,**{f"layer:{i}":2 for i in range(28)},"lm_head":2})
    replaced_direct,replaced_mapped = observe(normal,ids,True),observe(mapped.model,ids,True)
    check("actual_block14_replacement_full_parity",same(replaced_direct,replaced_mapped))
    check("replacement_propagates_to_late_state",not torch.equal(replaced_direct["h24"],observe(normal,ids)["h24"]))
    check("repeat_raw_exact",same(replaced_mapped,observe(mapped.model,ids,True)))
    check("actual_noop_replacement_raw_exact",same(observe(mapped.model,ids,"sham"),observe(mapped.model,ids)))
    for model_name,model in (("normal",normal),("mapped",mapped.model)):
        prefix = observe(model,ids[:19],True)
        first = observe(model,ids[:23],True)
        second = observe(model,ids,True)
        check("branch_isolation_"+model_name,same(prefix,first,{"h14_before","h14_after","h24"})
              and same(prefix,second,{"h14_before","h14_after","h24"}))
    native = MappedReader(args.output,weights,trimmer=NativeTrimmer())
    native_raw = observe(native.model,ids)
    check("actual_native_owned_process_trim_preserves_raw",same(native_raw,observe(normal,ids)))
    check("actual_native_trim_count",native.trimmer.counts == {"constructed":1,**{f"layer:{i}":1 for i in range(28)},"lm_head":1})
    failed = MappedReader(args.output,weights,trimmer=CounterTrimmer(fail="layer:14"))
    reject("native_trim_failure_propagates",lambda:observe(failed.model,ids))
    cloned = MappedReader(args.output,weights,trimmer=CounterTrimmer())
    cloned.model.model.layers[0].self_attn.q_proj.weight = torch.nn.Parameter(cloned.model.model.layers[0].self_attn.q_proj.weight.clone(),requires_grad=False)
    reject("copied_parameter_loses_storage_provenance",cloned.check_storage)
    bad_rotary = MappedReader(args.output,weights,trimmer=CounterTrimmer())
    with torch.inference_mode():
        bad_rotary.model.model.rotary_emb.inv_freq.mul_(16)
    check("broken_rotary_detected_by_raw_parity",not same(observe(bad_rotary.model,ids),observe(normal,ids)))
    data = weights.read_bytes()
    length = struct.unpack("<Q",data[:8])[0]
    original_header = json.loads(data[8:8+length])
    first_key = next(k for k in original_header if k != "__metadata__")
    second_key = next(k for k in original_header if k not in (first_key,"__metadata__"))

    def bad_header(name,mutator):
        info = deepcopy(original_header)
        mutator(info)
        raw = json.dumps(info,separators=(",",":")).encode()
        raw += b" "*((-len(raw))%8)
        p = args.output/(name+".safetensors")
        p.write_bytes(struct.pack("<Q",len(raw))+raw+data[8+length:])
        reject(name,lambda:header(p))

    bad_header("reject_wrong_dtype",lambda h:h[first_key].update(dtype="F32"))
    bad_header("reject_boolean_shape",lambda h:h[first_key].update(shape=[True]))
    bad_header("reject_wrong_shape_size",lambda h:h[first_key].update(shape=[1]))
    bad_header("reject_odd_offset",lambda h:h[first_key]["data_offsets"].__setitem__(0,1))
    bad_header("reject_overlapping_ranges",lambda h:h[second_key].update(data_offsets=h[first_key]["data_offsets"],shape=h[first_key]["shape"]))
    bad_header("reject_nonstring_metadata",lambda h:h.update(__metadata__={"invalid":True}))
    leading = args.output/"leading-space.safetensors"
    bad = b" "+data[8:8+length].rstrip(b" ")
    bad += b" "*((-len(bad))%8)
    leading.write_bytes(struct.pack("<Q",len(bad))+bad+data[8+length:])
    reject("reject_reproduced_leading_space_header",lambda:header(leading))
    short = args.output/"truncated.safetensors"
    short.write_bytes(data[:-2])
    reject("reject_incomplete_buffer",lambda:header(short))
    check("source_weight_file_unchanged",hashlib.sha256(weights.read_bytes()).hexdigest() == digest_before)
    report = {"scope":"tiny_random_Qwen2_software_parity_only_no_installed_model_or_study_forward",
              "count":len(passed),"passed":passed,"fixture_weights_sha256":digest_before,
              "native_trim_seconds":native.trimmer.elapsed_seconds}
    (args.output/"controls.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8",newline="\n")
    print(json.dumps(report,indent=2))


if __name__ == "__main__":
    main()
