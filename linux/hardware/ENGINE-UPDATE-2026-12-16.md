# Dual RX 7900 XTX engine updates · December 16, 2026

## Qwen4-35B-A3B

[Strata-rdna3 b69cf81](https://github.com/nicejunjie/Strata-rdna3/compare/30f2e5f...b69cf81735f2) adds batching and adjusts shared expert kernels. We kept one request at a time, UD-IQ4_XS with the Q4_K down patch, TP2, 131,072 context, INT8 KV, RAM-locked n-grams, tool handling and a single-GPU DFlash2 draft head. The [stock 0.2.32 release](https://github.com/Niko1221/Strata/releases/tag/v0.2.32) documents new GSQ-RCO paths. It does not establish equivalence for this HIP setup or explicitly support DeepSeek 1214. The legacy DeepSeek build stays frozen.

HIP intrinsics, Q8 prefill and FP16 I/O parity passed separately on each GPU. The isolated and hub checks each completed one structured read, matched the follow-up marker and released the worker. No ranking, batching, long-context or sustained speed test ran.

| API | Load s | Input / output | Cached | First token s | Prompt / first token, tok/s | Client decode tok/s |
|---|---:|---:|---:|---:|---:|---:|
| `qwen4-35b-strata` | 17.02 | 5,726 / 39 | 0 | 1.37 | 4,167.3 | 254.9 |

## llama.cpp

[3be4d10d9b05](https://github.com/ggml-org/llama.cpp/compare/1a7536af0de9...3be4d10d9b05) passed the gfx1100 HIP build, shared-library resolution and server version check. All llama.cpp routes remain inactive. Previous builds and rollback profiles were retained. No changes to weights, system software, Torch or ROCm.

[Community review](FORUM-OPTIMIZATION-SOURCES.md) · [Update ledger](DAILY-UPDATES.md)
