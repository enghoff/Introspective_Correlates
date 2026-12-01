"""Pinned OLMo 3 7B Instruct identity and execution profile for capability screen v1-olmo.

Small-file digests were computed from files downloaded at the pinned revision; shard digests are the
Hugging Face LFS object IDs at that revision (retrieved 2026-12-01).
"""

SPEC = {
    "model": "allenai/Olmo-3-7B-Instruct",
    "revision": "6e5971d9eba42665f5bd5a0fcf047f299ce1dccc",
    "model_type": "olmo3",
    "layers": 32,
    "hidden": 4096,
    "vocab": 100278,
    "files": {
        "config.json": "6282ae812f9e494bd212e9a3233d68dc4d5f1e2569642423d2b79a3e80373ef8",
        "tokenizer.json": "7738a25c46a6043a0e2e605138851baa450269ce9d800af6ca9bf6192e45510c",
        "tokenizer_config.json": "f7a2753a4ff30657e452c8fef02b9a99a3b900ceb4c65a1e3fbea6a3bfab07a6",
        "chat_template.jinja": "f5186d42d99c8a0445d37fd8a6c7ccf07fe3e24a29ce622d8bd245da9507b12b",
        "special_tokens_map.json": "78afb564e81264029b25f9caf24bda2521d5bdaeff5cd3fdbc01d3da2e8ce2f2",
        "generation_config.json": "745e78c16cc40cbb08827f7b7c9d5a888f7cb908236d4ca0443ff47f43a9d5af",
        "model.safetensors.index.json": "47a8266860f2a5f95c021fb4d7d3a469a95ee8b445742becbb6b19632cfc6e95",
        "model-00001-of-00003.safetensors": "e7bd4c8ba52177a815aee5929cb458a116a65799688d3e51402500a1cb77023c",
        "model-00002-of-00003.safetensors": "ea92aa0499a2ca02400e5d87324009e172bdbfb9809f2ac501485d8224382328",
        "model-00003-of-00003.safetensors": "d50f95e4f2ec5fc4fbce6217cbf54fd1d700928b05e5550c8ee08bf4ba948925",
    },
}

# Files that define the tokenizer and template; these must be present wherever the plan is re-encoded.
TOKENIZER_FILES = ("config.json", "tokenizer.json", "tokenizer_config.json", "chat_template.jinja",
                   "special_tokens_map.json", "generation_config.json")
# Everything needed to load the checkpoint beyond the tokenizer set: the shard index and the three shards.
WEIGHT_FILES = tuple(name for name in SPEC["files"] if name not in TOKENIZER_FILES)
SHARDS = tuple(name for name in WEIGHT_FILES if name.endswith(".safetensors"))

PROFILE = {
    "renderer": "native_chat_template_default_system_generation_prompt",
    "extraction_renderer": "raw_text_no_special_tokens",
    "use_cache": False, "device": "cuda", "precision": "bfloat16", "attention": "eager",
    "normalization_precision": "float64", "hook": "forward_pre_hook_on_block_L_plus_1",
    "layers_block_output_zero_indexed": [0, 2], "generation": None, "seed": 1729,
    "deterministic_algorithms": True, "cublas_workspace_config": ":4096:8", "runtime_cap_seconds": 3600,
    "cpu_threads": 4,
}

# Off-pod re-audit only: FP64 quantities reduced on CPU from the retained BF16 logits may differ in the last bits
# across CPU types and thread counts (measured locally: 136/200 Qwen calls differ between 1 and 4 threads).
# Raw tensors, counts, answers and dispositions must still match exactly; on-pod audit is exact throughout.
OFFPOD_FP64_TOLERANCE_NATS = 1e-9

DIMS = {"hidden": SPEC["hidden"], "vocab": SPEC["vocab"], "layers": SPEC["layers"]}
