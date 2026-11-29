"""Pinned local checkpoints for the prespecified syntax capacity comparison."""

from importlib import metadata
from pathlib import Path
import platform
import sys

SPECS = {
    'qwen05': dict(model='Qwen/Qwen2.5-0.5B-Instruct',
        revision='7ae557604adf67be50417f59c2c2f167def9a775',
        weights='fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe', layers=24, hidden=896),
    'qwen15': dict(model='Qwen/Qwen2.5-1.5B-Instruct',
        revision='989aa7980e4cf806f80c7fef2b1adb7bc71aa306',
        weights='dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee', layers=28, hidden=1536),
}


def build_signature(model_dir, checkpoint):
    import torch
    from modeling import SEED, SYSTEM
    from run import MODEL_FILES, ROOT, sha
    spec = SPECS[checkpoint]
    weights = {name: sha(model_dir/name) for name in MODEL_FILES}
    if weights['model.safetensors'] != spec['weights']:
        raise ValueError('Checkpoint failed the pinned weight digest')
    return dict(model=spec['model'], revision=spec['revision'], model_files_sha256=weights,
        source_sha256={p.relative_to(ROOT).as_posix(): sha(p) for p in sorted((ROOT/'pilot').glob('*.py'))},
        device='cpu', precision='bfloat16', device_name=platform.processor(), torch_cuda=torch.version.cuda,
        seed=SEED, threads=torch.get_num_threads(), attention='eager', batch_size=1, use_cache=False,
        generation=None, patch_layers_zero_indexed=[], patch_width=None, probe_layer_zero_indexed=None,
        system=SYSTEM, platform=platform.platform(), python=sys.version,
        packages={d.metadata['Name']: d.version for d in metadata.distributions()})


def make_reader(model_dir, checkpoint):
    import torch
    from modeling import Reader
    from transformers import AutoModelForCausalLM, AutoTokenizer

    class CapabilityReader(Reader):
        def __init__(self, path):
            self.device = torch.device('cpu')
            self.tokenizer = AutoTokenizer.from_pretrained(path, use_fast=True, local_files_only=True,
                                                          trust_remote_code=False)
            self.model = AutoModelForCausalLM.from_pretrained(path, torch_dtype=torch.bfloat16,
                attn_implementation='eager', local_files_only=True, trust_remote_code=False,
                use_safetensors=True).to(self.device).eval()
            spec = SPECS[checkpoint]
            if (self.model.config.model_type != 'qwen2' or
                    len(self.model.model.layers) != spec['layers'] or
                    self.model.config.hidden_size != spec['hidden']):
                raise ValueError('Checkpoint architecture differs from its frozen profile')
    return CapabilityReader(Path(model_dir))
