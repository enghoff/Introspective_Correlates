"""Read-only mapped Qwen2 BF16 parameters, with owned-process page trimming.

No installed model is loaded at import. This module grants no study-run authority.
"""

from __future__ import annotations

import ctypes
from ctypes import wintypes
import json
import math
import mmap
from pathlib import Path
import struct
import time


def header(path):
    path = Path(path)
    size = path.stat().st_size
    with path.open("rb") as stream:
        raw_length = stream.read(8)
        if len(raw_length) != 8:
            raise ValueError("truncated safetensors header")
        length = struct.unpack("<Q",raw_length)[0]
        if not 2 <= length <= min(2**20,size-8):
            raise ValueError("invalid safetensors header length")
        raw = stream.read(length)
        if not raw.startswith(b"{"):
            raise ValueError("safetensors header must start with opening brace")

    def pairs(items):
        result = {}
        for key,value in items:
            if key in result:
                raise ValueError("duplicate header key")
            result[key] = value
        return result

    metadata = json.loads(raw,object_pairs_hook=pairs)
    if "__metadata__" in metadata and (type(metadata["__metadata__"]) is not dict or any(
            type(k) is not str or type(v) is not str for k,v in metadata["__metadata__"].items())):
        raise ValueError("metadata must map strings to strings")
    entries = {name:item for name,item in metadata.items() if name != "__metadata__"}
    ranges = []
    for name,item in entries.items():
        if type(name) is not str or type(item) is not dict or set(item) != {"dtype","shape","data_offsets"} or item["dtype"] != "BF16":
            raise ValueError("only declared BF16 parameter entries supported")
        shape,offsets = item["shape"],item["data_offsets"]
        if (type(shape) is not list or not shape or any(type(n) is not int or n <= 0 for n in shape)
                or type(offsets) is not list or len(offsets) != 2 or any(type(n) is not int or n < 0 or n%2 for n in offsets)
                or offsets[1]-offsets[0] != 2*math.prod(shape)):
            raise ValueError("invalid parameter shape/byte range")
        ranges.append(tuple(offsets))
    ranges.sort()
    if (not ranges or ranges[0][0] != 0 or any(a[1] != b[0] for a,b in zip(ranges,ranges[1:]))
            or ranges[-1][1] != size-8-length or (8+length)%2):
        raise ValueError("overlap, gaps or incomplete parameter coverage")
    return {"data_start":8+length,"data_bytes":size-8-length,"entries":entries,"header_bytes":raw}


class NativeTrimmer:
    """Only this process; never accepts another PID or changes global limits."""
    def __init__(self):
        kernel = ctypes.WinDLL("kernel32",use_last_error=True)
        psapi = ctypes.WinDLL("psapi",use_last_error=True)
        kernel.GetCurrentProcess.restype = wintypes.HANDLE
        self.process = kernel.GetCurrentProcess()
        self.empty = psapi.EmptyWorkingSet
        self.empty.argtypes = [wintypes.HANDLE]
        self.empty.restype = wintypes.BOOL
        self.counts = {}
        self.elapsed_seconds = 0.

    def trim(self,label):
        start = time.monotonic()
        if not self.empty(self.process):
            raise ctypes.WinError(ctypes.get_last_error())
        self.elapsed_seconds += time.monotonic()-start
        self.counts[label] = self.counts.get(label,0)+1


class MappedReader:
    def __init__(self,config_path,weights_path,*,trimmer=None):
        import torch
        from transformers import AutoConfig,AutoModelForCausalLM
        from transformers.models.qwen2.modeling_qwen2 import Qwen2RotaryEmbedding

        self.weights_path = Path(weights_path)
        self.layout = header(self.weights_path)
        config = AutoConfig.from_pretrained(str(config_path),local_files_only=True,trust_remote_code=False)
        if config.model_type != "qwen2" or config.tie_word_embeddings is not True or config.torchscript:
            raise ValueError("requires ordinary Qwen2 with tied embeddings")
        with torch.device("meta"):
            model = AutoModelForCausalLM.from_config(config,torch_dtype=torch.bfloat16,attn_implementation="eager")
        state = model.state_dict()
        entries = self.layout["entries"]
        if set(entries) != set(state)-{"lm_head.weight"}:
            raise ValueError("checkpoint keys differ from tied-head model")
        for name,item in entries.items():
            if tuple(item["shape"]) != tuple(state[name].shape):
                raise ValueError("checkpoint shape differs from model")
        self.file = self.weights_path.open("rb")
        self.mapping = mmap.mmap(self.file.fileno(),0,access=mmap.ACCESS_READ)
        # PyTorch warns about nonwritable buffers. All use is inference-only;
        # the OS mapping is read-only and no parameter is ever written.
        self.data = torch.frombuffer(self.mapping,dtype=torch.bfloat16,
                                     count=self.layout["data_bytes"]//2,offset=self.layout["data_start"])
        tensors = {name:self.data[item["data_offsets"][0]//2:item["data_offsets"][1]//2].reshape(item["shape"])
                   for name,item in entries.items()}
        loaded = model.load_state_dict(tensors,assign=True,strict=False)
        if loaded.missing_keys != ["lm_head.weight"] or loaded.unexpected_keys:
            raise ValueError("unexpected assignment keys")
        # This nonpersistent buffer is not in the checkpoint; initialize using
        # the same installed class/config on CPU, rather than leaving it meta.
        model.model.rotary_emb = Qwen2RotaryEmbedding(config=config,device=torch.device("cpu"))
        model.tie_weights()
        self.model = model.eval().requires_grad_(False)
        self.device = torch.device("cpu")
        self.check_storage()
        self.trimmer = NativeTrimmer() if trimmer is None else trimmer
        self.handles = []
        modules = [(f"layer:{i}",module) for i,module in enumerate(model.model.layers)]+[("lm_head",model.lm_head)]
        for label,module in modules:
            def after(_module,_args,_output,label=label):
                self.trimmer.trim(label)
                return None
            self.handles.append(module.register_forward_hook(after))
        self.trimmer.trim("constructed")

    def check_storage(self):
        import torch
        entries = self.layout["entries"]
        base = self.data.untyped_storage().data_ptr()
        checked = 0
        for name,param in self.model.named_parameters(remove_duplicate=False):
            source_name = "model.embed_tokens.weight" if name == "lm_head.weight" else name
            entry = entries[source_name]
            if (param.device.type != "cpu" or param.dtype != torch.bfloat16 or param.requires_grad
                    or not param.is_contiguous() or tuple(param.shape) != tuple(entry["shape"])
                    or param.untyped_storage().data_ptr() != base or param.storage_offset()*2 != entry["data_offsets"][0]):
                raise ValueError("parameter lost read-only mapped storage identity")
            checked += 1
        if self.model.lm_head.weight is not self.model.model.embed_tokens.weight:
            raise ValueError("tied-head identity lost")
        buffers = dict(self.model.named_buffers())
        if (set(buffers) != {"model.rotary_emb.inv_freq"} or buffers["model.rotary_emb.inv_freq"].device.type != "cpu"
                or buffers["model.rotary_emb.inv_freq"].dtype != torch.float32
                or not torch.isfinite(buffers["model.rotary_emb.inv_freq"]).all()):
            raise ValueError("unexpected or meta rotary buffer")
        return {"parameters_including_tied_head":checked,"checkpoint_tensors":len(entries),
                "all_parameters_mapped":True,"tied_head":True,"cpu_nonpersistent_rotary":True}


def make_reader(model_dir):
    """Pinned production constructor; no alternate model/dtype/device flags."""
    import hashlib
    model_dir = Path(model_dir)
    pinned = {
        "model.safetensors":"dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee",
        "config.json":"98d2ff8cc47488d08a2b0b3acf4eb99ef210779b42bd48605f6b8e36acdbf670",
        "tokenizer.json":"c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539",
        "tokenizer_config.json":"5b5d4f65d0acd3b2d56a35b56d374a36cbc1c8fa5cf3b3febbbfabf22f359583",
        "LICENSE":"832dd9e00a68dd83b3c3fb9f5588dad7dcf337a0db50f7d9483f310cd292e92e",
    }
    for name,digest in pinned.items():
        with (model_dir/name).open("rb") as stream:
            if hashlib.file_digest(stream,"sha256").hexdigest() != digest:
                raise ValueError("installed asset digest changed")
    reader = MappedReader(model_dir,model_dir/"model.safetensors")
    config = reader.model.config
    if (len(reader.model.model.layers),config.hidden_size,config.vocab_size) != (28,1536,151936):
        raise ValueError("installed model architecture changed")
    return reader
