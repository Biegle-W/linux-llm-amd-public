# Muse Glimmer 1.5 on one RX 7900 XTX with llama.cpp

December 19, 2026 · Isolated validation only. The ten enabled routes are unchanged and llama.cpp still has no route.

The owner prefers not to use llama.cpp for new models. No other released engine runs Glimmer 1.5 on gfx1100 yet ([engine review](FORUM-OPTIMIZATION-SOURCES.md#muse-glimmer-15-engines-december-19-2026)), so the owner chose Meta's GGUF on llama.cpp for now. Each run made one read call, consumed the result, returned the exact marker and unloaded.

## Validation results

| Run | Load (s) | Input | First token (s) | Input tok/s | Output | Engine decode tok/s | Client decode tok/s | Strict DSH |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Baseline, no drafter | 2.68 | 6,073 | 6.13 | 991.3 | 69 | 41.7 | 44.8 | Pass |
| DFlash drafter | 8.09 | 6,073 | 6.53 | 930.5 | 75 | 103.9 | 185.5 | Pass |

Client timing covers the first uncached step with a 128-token output cap. Input rate is prompt tokens divided by time to first token, excluding load. The engine and client decode rates differ most with the drafter because accepted drafts arrive in bursts and the sample is 75 tokens; treat the engine figure as the steadier one. Both loads read weights already in the file cache; the first cold load took about 31 s. These are short validation samples. Sustained speed, long context, quality and vision remain untested.

The drafter kept 66 of 120 drafted tokens on the first step (55%) and 36 of 75 on the second (48%).

## Setup

- **Engine:** the installed inactive llama.cpp HIP build, [commit 76559a2](https://github.com/ggml-org/llama.cpp/commit/76559a2ae2a098a09386e04b0a36d6bce6d0f2d7), unchanged.
- **Weights:** [Meta's official GGUF repository](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-GGUF/tree/916bf4e6737f6e99751310a7d4c569f21da516aa): `Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf` (15.69 GB), the DFlash drafter (1.88 GB) and the vision projector (1.66 GB, downloaded but not loaded). All three SHA-256 values matched the repository metadata. They sit on shared SATA after the static placement check.
- **Arguments:** one card, all layers offloaded, 32,768 context, one slot, flash attention, FP16 KV cache, Meta's recommended sampling (temperature 1.0, top-p 0.95, top-k 64) and `reasoning_effort` low. The drafter run adds `--spec-type draft-dflash --spec-draft-n-max 15` with the drafter fully offloaded, as in [Meta's guide](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B/blob/main/GETTING_STARTED.md).

## Guards

| Guard | Baseline | DFlash |
|---|---:|---:|
| Lowest free VRAM on the loaded card | 8.83 GiB | 6.37 GiB |
| Owned swap and VRAM spill | 0 | 0 |
| Peak junction temperature | 64 °C | 64 °C |
| Kernel faults, leftover compute clients | None | None |

The second card stayed empty in both runs.

## Observations

- The template has no thinking-off switch; its lowest level is `low`. The model emitted a short thinking span on each step and the tool call still fitted within the 128-token cap.
- The first attempt stopped before any request because the readiness check looked for a device name the build does not log at default verbosity. The model had loaded normally. The check now confirms the weights in VRAM instead, and the rerun passed.
- The hybrid 4-bit KV cache from Meta's guide needs [llama.cpp PR #35154](https://github.com/ggml-org/llama.cpp/pull/35154), which is still open. It was not used.
- About 6 GiB stays free with the drafter at 32K. A larger context and the vision projector need their own check.
