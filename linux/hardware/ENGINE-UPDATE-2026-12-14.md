# AMD engine maintenance · December 14, 2026

The owner requested this run ahead of the first 03:00 Toronto schedule. The agent updates eligible engines one at a time, keeps rollback builds and checks affected routes. The legacy systemd updater stays disabled.

- [llama.cpp](https://github.com/ggml-org/llama.cpp/commit/0980447e53de96698b19db261baba9a21d6a3707) advanced from 261cd49cda06 to 0980447e53de. Built for gfx1100 with HIP, checked dynamic libraries and ran the server version command. No enabled model uses it.
- [Strata 0.2.31](https://github.com/Niko1221/Strata/releases/tag/v0.2.31) replaced 0.2.30 on Flash-Next, Inkling and Hy4-Flash. The [source comparison](https://github.com/Niko1221/Strata/compare/v0.2.30...v0.2.31) shows a version bump in the engine tree alongside control changes. DeepSeek stays on its separate frozen build.
- [Strata-rdna3 0ffc979](https://github.com/nicejunjie/Strata-rdna3/commit/0ffc97927283bb6b053944e7d14a361322097ae3) replaced 1789baa for Qwen4. The dual RX 7900 XTX build retained the Q4_K down patch, tool adapter, automatic guidance, single-card DFlash2 head and TP2 main model. It passed an isolated check before the hub run. See the [community source log](FORUM-OPTIMIZATION-SOURCES.md#custom-engines-december-12-2026).
- [Maya](https://github.com/mw00/project-maya/commit/58ad9406b09306780e809c23f8ec70463f398b73), [Radiance](https://codeberg.org/StillDeadcode/radiance/commit/acd90986892f8c6da16342989a24fc4850191d2a), the [vLLM ROCm 7.2 wheel](https://wheels.vllm.ai/rocm/nightly/rocm72/vllm/) and [gfx1100 SGLang](https://github.com/StevenChenSE/sglang/commit/f84475ccf593087df3d1da13c9e675eadee12352) matched their tracked sources at preflight. Radiance retains CPU shard packing and peer access off for IQ8R.

## Strict hub validation

Every row passed one read-tool call, matching follow-up and owned unload. The first request used zero cached tokens. Client time excludes model load. Short streamed responses are sensitive to buffering. Quality rankings and sustained benchmarks retain their earlier dates.

| API ID | Load s | Prompt / answer | First token s | Prompt tok/s | Decode tok/s | Follow-up first token s |
|---|---:|---:|---:|---:|---:|---:|
| `hy4-flash-strata` | 34.09 | 5,524 / 25 | 9.56 | 578.0 | 102.3 | 0.63 |
| `inkling-2-mini-strata` | 63.09 | 6,976 / 93 | 3.23 | 2,159.7 | 147.3 | 0.28 |
| `qwen3.8-flash-next-strata` | 118.12 | 5,601 / 39 | 4.04 | 1,385.6 | 186.6 | 2.94 |
| `qwen4-35b-strata` | 22.03 | 5,729 / 40 | 1.30 | 4,411.3 | 247.4 | 0.34 |

## Graphics

[ComfyUI 0.48.0](https://github.com/Comfy-Org/ComfyUI/releases/tag/v0.48.0) replaced 0.45.5 using a separate dependency overlay and unchanged Torch and ROCm. The guarded two-card service ran the saved workflows. All seven workflows passed finite-tensor and media decoding checks. Both videos contained 39 frames and audio. The prior selection is recorded under `selection_before_0_48_0` in the graphics runtime manifest.

- flux3-klein-i2i-api passed in 44.11 seconds.
- flux3-klein-t2i-api passed in 94.34 seconds.
- minimax-h3-base-api passed in 135.37 seconds.
- minimax-h3-image-edit-api passed in 144.35 seconds.
- minimax-h3-image-t2i-api passed in 110.53 seconds.
- minimax-h3-native32b-api passed in 142.57 seconds.
- qwen-image-2.1-base-api passed in 90.7 seconds.
