"""Pinned OLMo checkpoint identities and the execution profile for capability screen v1-olmo and its successors.

Small-file digests were computed from files downloaded at the pinned revision; shard digests are the
Hugging Face LFS object IDs at that revision (retrieved 2026-12-01).

The checkpoint is selected by the environment variable IC_OLMO_CHECKPOINT. Unset, it is OLMo 3 7B Instruct, exactly
as every 7B run used it. "olmo3.1-32b-instruct" selects OLMo 3.1 32B Instruct for the 32B screen
(docs/olmo32-screen-v1.md). Any other value is refused. The launchers pass the selection to the child explicitly, and
the runners record and audit the selected model, revision and file digests, so a mismatch fails the audit.
"""

import os

SPEC_7B = {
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

SPEC_32B = {
    "model": "allenai/Olmo-3.1-32B-Instruct",
    "revision": "ac0587e4a7744a551c059d8cd17ba220bc940dae",
    "model_type": "olmo3",
    "layers": 64,
    "hidden": 5120,
    "vocab": 100278,
    "files": {
        "config.json": "d47a120cb2669cd46482d5c2da9488903b67759ca167cd85c1127b2e05755f95",
        "tokenizer.json": "7738a25c46a6043a0e2e605138851baa450269ce9d800af6ca9bf6192e45510c",
        "tokenizer_config.json": "80fbc2a161419760bb8a84ed1d3b9550a2d68b7abd07a72706b8f5977e044b8d",
        "chat_template.jinja": "49a944c9814e130bd3cc80a2420c55ff22e24a4e4ba97009aa60000909b5eac3",
        "special_tokens_map.json": "78afb564e81264029b25f9caf24bda2521d5bdaeff5cd3fdbc01d3da2e8ce2f2",
        "generation_config.json": "9ca20766a58daf4a6e1bf5f6552d27dbe57733dba2c3af507dd9f4b12aacc0b0",
        "model.safetensors.index.json": "3f639e0b434e75af1bc14942b8ad0e4ab100923f2ca071c6985208d50293a269",
        "model-00001-of-00014.safetensors": "76c4ff003d256af108eb106802d0a7d9c56e0aed971ad9833c42f9ff3d739658",
        "model-00002-of-00014.safetensors": "61b212b654fbd42e3f0feac629efe40ab4f06c5aa6b8f63a53139d586565e3c4",
        "model-00003-of-00014.safetensors": "a6adb4f3c8d0d66fe6ac59e9dc06d1c75e1aaddacbc9af4575a70bd4c854f031",
        "model-00004-of-00014.safetensors": "916989c288fc54234702ad554e2da03e10557a9351b8767fd70deef1f6eac65d",
        "model-00005-of-00014.safetensors": "ec1299445d7252628919ad972c4785431c687f918240161af3cd3d822f4a3b29",
        "model-00006-of-00014.safetensors": "e3dbed4eecd007d825368445058e3bc1e598f7c828ed3fa51d8ffd75d6b6c22e",
        "model-00007-of-00014.safetensors": "7425bb023430a8fd7a18311ae0d2740d5f65165d0f456ee07c1930020dbb6221",
        "model-00008-of-00014.safetensors": "32a037059f6291bc46bc24fd231b91f92b06153e201eee5409f07fc9d60b4b8e",
        "model-00009-of-00014.safetensors": "5c6f115eeaa8e9d5e77797d861183849085fa10a3b82b60b3e5863e975795964",
        "model-00010-of-00014.safetensors": "682fe995d4caa2822c59bc222e8d459cb7872d83391a0233a22817add08d4e38",
        "model-00011-of-00014.safetensors": "311cc3118f2f8f146b9739b8d480a20d02df623595a92a4b9a8414396dfa415a",
        "model-00012-of-00014.safetensors": "f3ac88d5fb5faaef4f56a55bfd4a6f522be1647e393ea7f8636ccf93676a4db2",
        "model-00013-of-00014.safetensors": "3a636d6dbb5330aa870e74d6d7b8d5acead97c217ae83b7e68814e77ab80228c",
        "model-00014-of-00014.safetensors": "24f12c4a96797ac6a1199bf7a88b0b00cdb88d89572216d2f1a8c83196cc5f29",
    },
}

DEFAULT_CHECKPOINT = "olmo3-7b-instruct"
CHECKPOINTS = {"olmo3-7b-instruct": ("olmo7b", SPEC_7B), "olmo3.1-32b-instruct": ("olmo32b", SPEC_32B)}
CHECKPOINT = os.environ.get("IC_OLMO_CHECKPOINT", DEFAULT_CHECKPOINT)
if CHECKPOINT not in CHECKPOINTS:
    raise SystemExit(f"IC_OLMO_CHECKPOINT must be one of {sorted(CHECKPOINTS)}, not {CHECKPOINT!r}")
TAG, SPEC = CHECKPOINTS[CHECKPOINT]  # TAG names pod outputs: olmo7b keeps every 7B name unchanged
# A checkpoint other than the default also requires its own frozen execution addendum before any launch.
ADDENDUM = {"olmo7b": None, "olmo32b": "docs/olmo32-screen-v1.md"}[TAG]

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
