# P4 v2 CUDA startup under the 2 GiB host budget

On 28 November 2026, neither the existing loader nor a tensor-streaming diagnostic finished loading the pinned model under the MEDIA grant's host-memory ceiling. Zero of 24 planned positive passages were scored. The six repeatability controls were also unrun. The outcome concerns execution feasibility and leaves instrument qualification pending.

The grant required at least 5 GiB of Windows available memory at startup, a free shared GPU lock, and a passage-boundary stop below 3.5 GiB available. Before each attempt the bridge and live WSL lock checks showed free and total GPU use was below 1 GiB. The checks installed a hard working-set maximum and a process commitment limit at 2 GiB minus 64 KiB before importing PyTorch. [Windows working-set limit](https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-setprocessworkingsetsizeex) and [job-object memory limit](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_extended_limit_information).

| Check | Windows available at start | At exit | Outcome |
|---|---:|---|---|
| Existing Transformers loader | 9.406 GiB | 8.139 GiB Windows available, 0.772 GiB peak working set, 1.771 GiB peak process commitment | Windows denied opening safetensors with error 1455. |
| Tensor streaming from the same pinned checkpoint | 11.003 GiB | 10.410 GiB Windows available, 1.093 GiB peak working set, 1.995 GiB peak process commitment | A 20 MiB CUDA allocation failed after 851.76 MiB had been allocated by PyTorch. CUDA reported 6.05 GiB free on the 8 GiB card. |

The first invocation of the existing loader reached CUDA initialization but the PowerShell wrapper treated a native warning as a terminating error and truncated the log. The repeated check captured stdout and stderr separately. Neither invocation performed a forward pass. The tensor-streaming check verified the checkpoint hash, constructed the model on the meta device and converted BF16 tensors to FP16 one at a time. It failed during transfer before the model was ready. Its numerical equivalence to the existing loader was unevaluated.

Both checks used checkout `ddcb5bf`, the existing native Windows CUDA environment, PyTorch `2.6.0+cu124`, Transformers `4.51.3`, safetensors `0.5.3`, tokenizers `0.21.1`, seed `1729`, four CPU threads and the RTX 3070. The intended inference profile was FP16 with eager attention and the pinned `Qwen/Qwen2.5-0.5B-Instruct` revision `7ae557604adf67be50417f59c2c2f167def9a775`. The intended v2 dataset was present at SHA-256 `c519c5fc74caf00a16f5b6c44dfd457f9a8409b96dd63e1535cce7fa8b05adf4`. No stage used model inputs or evaluated a score.

The bootstrap scripts and logs are under `E:/ic-data`. Run the commands below only within a compatible MEDIA grant. The existing-load retry logs are `p4-v2-cuda-host-preflight-retry.stdout.log` and `p4-v2-cuda-host-preflight-retry.stderr.log`. The streaming logs have prefix `p4-v2-cuda-stream-preflight`. The earlier PowerShell transcript is `p4-v2-cuda-host-preflight.log`.

```powershell
& E:/ic-data/venv/cuda/Scripts/python.exe E:/ic-data/p4-v2-cuda-host-preflight.py
& E:/ic-data/venv/cuda/Scripts/python.exe E:/ic-data/p4-v2-cuda-stream-preflight.py
```

- Existing-loader script SHA-256 `36fd605b377e6ed91bc247dcc1dee7f212aaa378106c6ffdc772b22ee6f91c6b`.
- Tensor-streaming script SHA-256 `f26d70df9b8e1e3c37de772d66742ff8373fcc78274e824d0e72a3930c294e89`.

The MEDIA bridge carries a request to run the frozen loader with a host budget that covers prior measured CUDA use. The CPU window also requires a separate grant. [Frozen qualification protocol](../p4-instrument-v2.md).
