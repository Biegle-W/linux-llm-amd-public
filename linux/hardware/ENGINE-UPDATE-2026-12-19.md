# AMD engine validation · December 19, 2026

Updated llama.cpp 76559a2 (inactive), Maya 1.2.30, Qwen4 Strata-rdna3 ec46280, Strata 0.2.34.

## Production decisions

- [Maya 1.2.30](https://github.com/mw00/project-maya/releases/tag/v1.2.30) replaced 1.2.22. The first attempt passed isolated checks but a numeric sensor index no longer pointed to the CPU. The runner stopped during GLM validation, unloaded it and restored the original files byte for byte. A fresh stage using the project temperature monitor passed all 34 required checks across both cards. Optional fused GLM prefill failed on both cards and remains off. Keep GPU prefill, the existing tuning table selection and the DeepSeek AtomicChat IQ1_M profile. Both routes passed isolated and hub checks.
- [llama.cpp 76559a2](https://github.com/ggml-org/llama.cpp/commit/76559a2ae2a098a09386e04b0a36d6bce6d0f2d7) replaced 0c93da0. HIP and gfx1100 were enabled. Linkage and executable revision passed. All routes remain inactive.
- [Strata 0.2.34](https://github.com/Niko1221/Strata/releases/tag/v0.2.34) replaced 0.2.33. HIP intrinsics, expert-cache staging, handoff and FP16 I/O passed on each card. Flash-Next, Inkling and Hy4 passed through the hub. Weight identities matched. The main binary reports 0.1.84. Inkling and Hy4 embed 0.1.83, so we corrected their metadata and checked admission again. The release and source review found no explicit 1214 support. The legacy DeepSeek engine remains pinned.
- [Strata RDNA3 ec46280](https://github.com/nicejunjie/Strata-rdna3/compare/29ab4f2...ec46280) replaced 29ab4f2. Stock HIP now uses the main engine for Qwen4 .strata tiers. Its release does not demonstrate the same UD-IQ4_XS GGUF, Q4_K down projections, dual-XTX TP2, single-GPU DFlash2 head and tool handling. The fork retained the local Q4_K patch, tool adapter and single-request settings. HIP intrinsics, Q8 prefill and FP16 I/O passed on each card. Both isolated and production tool checks passed.
- The [ROCm 7.2 vLLM wheel](https://wheels.vllm.ai/rocm/nightly/rocm72/vllm/) remains 0.33.0rc1.dev229+g3966924d5.rocm72 and the [gfx1100 SGLang fork](https://github.com/StevenChenSE/sglang/tree/gfx1100-support) remains f84475ccf593. No environment or manual pin changes.
- [Radiance](https://codeberg.org/StillDeadcode/radiance) HEAD fb0b4a3 still corresponds to 2.10.1. Codeberg release API returned 404. Git refs and commit history showed no newer fix. Retain [CPU packing, gather correction and host fences](RADIANCE-GLM-FIXES-2026-12-18.md) for both TP2 DFlash2 routes with peer access on for IQ4R-V4 and off for IQ8R.
- [ComfyUI 0.49.0](https://github.com/Comfy-Org/ComfyUI/releases/tag/v0.49.0) is current. Preserve Torch 2.15.0.dev20260827+rocm7.2, the overlay, custom nodes and [H3 production changes](../graphics/H3-768P-2026-12-18.md#production-promotion). No graphics update or workflow rerun.

## DeepSeek availability

[Maya 1.2.17](https://github.com/mw00/project-maya/releases/tag/v1.2.17) released 1214 support. [Issue 1729](https://github.com/mw00/project-maya/issues/1729) is closed. The installed AMD path uses the existing layer split. All 82 numbered main-model shards in [Unsloth revision d84dcde](https://huggingface.co/unsloth/DeepSeek-V4.1-Flash-1214-GGUF/tree/d84dcdef7b153330554f89c54070152486b12b8f) matched LFS sizes and HTTP metadata. Decimal GB below count all shards per quantization including the bundled engram shard, excluding separate accessories. No downloads or deployment changes for these weights.

| Quantization | Shards | GB |
|---|---:|---:|
| BF16 | 9 | 698.85 |
| Q8_0 | 9 | 514.52 |
| UD-IQ1_M | 5 | 250.40 |
| UD-IQ1_S | 5 | 232.98 |
| UD-IQ2_XXS | 6 | 300.48 |
| UD-IQ3_S | 8 | 423.63 |
| UD-IQ3_XXS | 7 | 394.74 |
| UD-Q2_K_XL | 7 | 334.79 |
| UD-Q3_K_XL | 8 | 491.21 |
| UD-Q4_K_XL | 9 | 506.85 |
| UD-Q8_K_XL | 9 | 508.38 |


## Strict hub checks

The Qwen4 client measured 230.8 output tokens/s in the isolated check (39 tokens) and 49.6 through the hub (40 tokens). Resolved later the same day: the hub figure was a [harness timing artifact](QWEN4-TIMING-2026-12-19.md), and the engine generated at 146.2 tok/s. Both calls were short and neither establishes sustained speed. No additional performance tests were run.

Each route completed one structured read, its matching result and the exact follow-up, followed by owned unload. Short client timings exclude load. Quality scores and long-context results remain historical.

| API | Load s | Prompt / output | Cached | TTFT s | Prompt tok/s | Decode tok/s |
|---|---:|---:|---:|---:|---:|---:|
| `glm-5.3-flash-maya` | 186.19 | 5,444 / 25 | 0 | 16.00 | 340.4 | 14.9 |
| `deepseek-v4.1-flash-maya` | 67.05 | 5,718 / 53 | 0 | 49.28 | 116.0 | 21.0 |
| `qwen4-35b-strata` | 42.05 | 5,729 / 40 | 0 | 1.25 | 4,601.4 | 49.6 |
| `qwen3.8-flash-next-strata` | 142.11 | 5,604 / 40 | 0 | 3.98 | 1,408.9 | 197.2 |
| `inkling-2-mini-strata` | 44.08 | 6,976 / 93 | 0 | 3.16 | 2,210.6 | 157.9 |
| `hy4-flash-strata` | 49.08 | 5,527 / 26 | 0 | 9.84 | 561.9 | 91.5 |

Offline verification in each checkout ran 753 hardware tests (two skipped), 76 DSH tests and 45 worker tests. Runtime pins, vendor hashes and the website summary checked clean.

[Community review](FORUM-OPTIMIZATION-SOURCES.md) · [Engine ledger](DAILY-UPDATES.md)
