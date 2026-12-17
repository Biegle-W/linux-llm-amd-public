# AMD engine validation · December 17, 2026

Updated llama.cpp 0c93da0d76cb (inactive), Maya 1.2.22, Qwen4 Strata-rdna3 29ab4f2, Strata 0.2.33.

[llama.cpp](https://github.com/ggml-org/llama.cpp/commit/0c93da0d76cbbb62489684e048407cfeff73bd31) built with HIP for gfx1100, resolved its libraries and reported its selected revision. All llama.cpp routes remain inactive.

[Maya 1.2.22](https://github.com/mw00/project-maya/releases/tag/v1.2.22) passed 34 required per-card checks. Optional fused GLM prefill failed on each card and remains disabled. GLM and DeepSeek 1214 AtomicChat IQ1_M passed isolated and hub checks with their existing settings. No new weights or quality runs.

[Strata 0.2.33](https://github.com/Niko1221/Strata/releases/tag/v0.2.33) passed HIP intrinsics, expert-cache staging, handoff and FP16 I/O on each card. The three updated routes retained their backing file hashes. Upstream lists Qwen4 AMD support for .strata tiers without establishing equivalence to the deployed GGUF configuration. Its release notes do not explicitly cover DeepSeek 1214. The legacy build stays frozen.

[Qwen4 RDNA3](https://github.com/nicejunjie/Strata-rdna3/commit/29ab4f2772a982ff7ddb0a3f7d676b9b38c89520) retains UD-IQ4_XS, Q4_K down, TP2, one draft GPU for DFlash2 and the tool adapter. HIP intrinsics, Q8 prefill and FP16 I/O passed per card. The isolated and hub tool checks passed.

The [ROCm 7.2 wheel](https://wheels.vllm.ai/rocm/nightly/rocm72/vllm/) remains dev229. The [gfx1100 SGLang branch](https://github.com/StevenChenSE/sglang/tree/gfx1100-support) remains f84475ccf593. [ComfyUI 0.49.0](https://github.com/Comfy-Org/ComfyUI/releases/tag/v0.49.0) is current. No environment, custom node, Torch or ROCm changes were needed. No graphics workflows were rerun.

[Radiance 2.10.1](https://codeberg.org/StillDeadcode/radiance/src/tag/v2.10.1) was rolled back. The first configuration lacked GCC library discovery. A fresh build with the existing GCC path passed the CPU shard packing test and 24 dense IQR cases per card. IQ4R-V4 TP2 with peer access on and DFlash2 loaded with CPU packing. The read call completed with matching IDs, but the follow-up generated one token and missed the exact marker. The owned worker unloaded, both runtime selectors were restored byte for byte and pins verified. IQ8R with peer access off was skipped after the shared candidate failed. Retain patched 2.9.0 for both routes. Do not retry fb0b4a3 without a relevant fix.


## Strict hub checks

Each route completed one structured read, its matching result and the exact follow-up, followed by owned unload. Short client timings exclude load. Quality scores and long-context results remain historical.

| API | Load s | Prompt / output | Cached | TTFT s | Prompt tok/s | Decode tok/s |
|---|---:|---:|---:|---:|---:|---:|
| `glm-5.3-flash-maya` | 176.20 | 5,443 / 24 | 0 | 19.32 | 281.8 | 14.0 |
| `deepseek-v4.1-flash-maya` | 67.05 | 5,727 / 56 | 0 | 50.49 | 113.4 | 17.3 |
| `qwen4-35b-strata` | 22.78 | 5,726 / 39 | 0 | 1.36 | 4,214.6 | 216.4 |
| `qwen3.8-flash-next-strata` | 112.09 | 5,604 / 40 | 0 | 3.92 | 1,428.2 | 67.7 |
| `inkling-2-mini-strata` | 73.08 | 6,976 / 93 | 0 | 3.14 | 2,218.5 | 158.2 |
| `hy4-flash-strata` | 44.07 | 5,527 / 26 | 0 | 9.77 | 565.5 | 96.4 |

[Community review](FORUM-OPTIMIZATION-SOURCES.md) · [Engine ledger](DAILY-UPDATES.md)
