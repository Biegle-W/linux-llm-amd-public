# Dual RX 7900 XTX engine validation · December 15, 2026

One engine at a time on Linux gfx1100. Builds used separate directories with temperature and storage monitoring. The previous selections and builds were kept for rollback. No weight, operating system, driver, Torch or ROCm changes. [Community review](FORUM-OPTIMIZATION-SOURCES.md#engine-review-december-15-2026).

## Engine decisions

- [llama.cpp 1a7536af0de9](https://github.com/ggml-org/llama.cpp/commit/1a7536af0de94004bede809beb456d641fc7f12a) replaced 0980447e53de. The HIP build targeted gfx1100. Dynamic linkage and server version passed. There are no enabled llama.cpp models.
- [ROCm 7.2 vLLM](https://wheels.vllm.ai/rocm/nightly/rocm72/vllm/) dev229 and [SGLang gfx1100](https://github.com/StevenChenSE/sglang/commit/f84475ccf593087df3d1da13c9e675eadee12352) matched their sources. [Radiance](https://codeberg.org/StillDeadcode/radiance/commit/acd90986892f8c6da16342989a24fc4850191d2a) stayed on patched 2.9.0. Both TP2 routes retain CPU shard packing, RAM n-grams and DFlash2. IQ4R-V4 uses peer access and IQ8R keeps it off.
- [Qwen4 Strata-rdna3](https://github.com/nicejunjie/Strata-rdna3/compare/0ffc979...30f2e5f) passed isolated and hub checks. The new fork adjusts KV residency for TP pairs. We retained UD-IQ4_XS, TP2, Q4_K down support, the local tool adapter and guidance, and a single-card DFlash2 draft head.
- [Strata 0.2.32](https://github.com/Niko1221/Strata/compare/v0.2.31...v0.2.32) at 5b5df5c206da was selected by the project’s version-tag check while GitHub still listed 0.2.31 as the latest release. The tag supplied the 0.1.81 engines for Flash-Next, Inkling and Hy4. The [DeepSeek note](https://github.com/Niko1221/Strata/blob/v0.2.32/docs/DEEPSEEK41.md) gives no 1214 support. The retired DeepSeek build stayed frozen. Inkling used the existing non-PIE relink. All 22 model backing hashes matched.
- **Maya rolled back to 1.2.16.** [1.2.17](https://github.com/mw00/project-maya/releases/tag/v1.2.17) added official 1214 support. The [1.2.18 candidate d6b923f8857f](https://github.com/mw00/project-maya/compare/v1.2.18...d6b923f8857f) differs from that release tag only in README and badge files. All 34 required parity tests passed. The two optional fused GLM prefill checks failed as before, with that production path disabled. GLM passed its isolated read-tool check. DeepSeek 1214 AtomicChat IQ1_M emitted an XML-like read instruction as plain text in its first reply (5,718 input tokens and 30 output tokens). There were zero structured calls, so no tool result or exact second turn was possible. This observation does not establish a root cause. Both Maya profiles and their registry were restored byte for byte. No GPU fault, spill or KFD client remained. Do not retry this revision without a relevant fix.

## Strict hub validation

One read-tool call with a matching tool result, exact follow-up and owned unload per updated route. Load is separate. These client rates describe short responses. Quality rankings retain their original dates and builds.

| API ID | Load s | Prompt / output | Cached | First token s | Prompt tok/s | Decode tok/s | Follow-up first token s |
|---|---:|---:|---:|---:|---:|---:|---:|
| `hy4-flash-strata` | 44.07 | 5,524 / 25 | 0 | 9.65 | 572.7 | 101.9 | 0.66 |
| `inkling-2-mini-strata` | 39.09 | 6,976 / 93 | 0 | 3.13 | 2,229.0 | 157.4 | 0.29 |
| `qwen3.8-flash-next-strata` | 138.14 | 5,601 / 39 | 0 | 3.88 | 1,442.2 | 186.5 | 2.93 |
| `qwen4-35b-strata` | 19.64 | 5,726 / 39 | 0 | 1.32 | 4,339.2 | 242.0 | 0.33 |

## Graphics

[ComfyUI 0.49.0](https://github.com/Comfy-Org/ComfyUI/releases/tag/v0.49.0) used an isolated dependency overlay with unchanged custom nodes. The guarded two-card service ran all seven saved workflows with finite checks and output decoding. Both videos had 39 frames and audio.

- flux3-klein-i2i-api passed in 42.1 seconds.
- flux3-klein-t2i-api passed in 94.37 seconds.
- minimax-h3-base-api passed in 137.66 seconds.
- minimax-h3-image-edit-api passed in 169.81 seconds.
- minimax-h3-image-t2i-api passed in 108.67 seconds.
- minimax-h3-native32b-api passed in 146.52 seconds.
- qwen-image-2.1-base-api passed in 90.73 seconds.
