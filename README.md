# Local LLM benchmarks on two Radeon RX 7900 XTX cards

[New routes](linux/hardware/GLIMMER-NANO-PRODUCTION-2026-12-19.md) · Mistral 5 Nano and Muse Glimmer 1.5 are now hub routes, making twelve. `mistral-5-nano-maya` runs Maya 1.2.31 with Maya-M IQ3_S on both cards at 32K. `muse-glimmer-1.5-llamacpp` runs llama.cpp HIP 76559a2 on both cards at 131K with the DFlash drafter and image input. Both passed strict hub validation. With the drafter, Glimmer generated about 19% slower on two cards than on one and read a 25K prompt about 50% faster.

[New-model quality tests](linux/hardware/NEW-MODEL-QUALITY-2026-12-19.md) · Muse Glimmer 1.5 scored 38/45 on the broad ranking and 55.4/100 on tool use; Mistral 5 Nano scored 34/45 and 54.9/100, both on isolated servers before they became routes.

[H3 at 768p](linux/graphics/H3-768P-2026-12-18.md) · ComfyUI now limits activation memory for two-GPU H3 video. All seven saved workflows passed. The 15 s production candidate took 50 min 01 s from submission. Earlier cold launches took 49 min 29 s for isolated ComfyUI and 52 min 44 s for Tela.

[Dual GPU H3 test](linux/graphics/TELA-TP2-2026-12-18.md) · Tela took 139.3 s and ComfyUI 142.4 s from launch to file for one 39-frame H3 clip. Tela needed BF16 transfers with graphs disabled. ComfyUI remains the default.

[December 18 · Tela ROCm for H3](linux/graphics/TELA-ROCM-2026-12-18.md) adds a standalone single-card video option. The two-card ComfyUI workflow remains the default.

[Set up your GPUs](docs/SETUP.md) · [Compare long prompts and sustained generation](docs/BENCHMARKS.md) · [Find a model profile](docs/PROFILES.md) · [Browse raw results](linux/hardware/results/)

Two 24 GB cards, an Intel i5-13600KF and 64 GB of DDR5. How far can this Linux machine go with a model in VRAM, and what changes when it needs RAM or NVMe?

- **For tool use**, Qwen3.8-27B on SGLang scored **77.1/100**. Its weights and draft model fit on the two cards.
- **For broad accuracy**, Muse Glimmer 1.5 on llama.cpp scored **38/45** in an isolated run, one item ahead of Flash-Next on Strata, which streams experts from NVMe.
- **For long Qwen4 prompts**, dual-GPU Strata retrieved three codes from 130,579 tokens in **19.56 s**. Radiance runs both quantizations with a corrected two-GPU gather kernel. [See the two workloads side by side](docs/BENCHMARKS.md).

## Benchmark results

[December 19 engine update](linux/hardware/ENGINE-UPDATE-2026-12-19.md) · Maya 1.2.30, Strata 0.2.34 and Qwen4 RDNA3 ec46280 passed six production routes. The Qwen4 hub reading was a [test-harness timing artifact](linux/hardware/QWEN4-TIMING-2026-12-19.md); its speeds now come from the December 17 hub check.

Through December 19, 2026 · one active model at a time · sorted by broad score. Follow a model link for the settings behind the run.

| Model / engine | Context limit | Prompt tok/s | Decode tok/s | Broad /45 | Tools /100 |
|---|---:|---:|---:|---:|---:|
| [Muse Glimmer 1.5 INT4 Q4_K · llama.cpp + DFlash](linux/hardware/GLIMMER-NANO-PRODUCTION-2026-12-19.md) § | 131,072 | 1,455.2 | 228.4 | **38** | 55.4 |
| [Flash-Next IQ3_XXS · Strata](linux/dsh/strata-iq3-upstream-profile.json) | 262,144 | 1,408.9 | 197.2 | 37 | 66.5 |
| [Qwen3.8-27B W4A16 · SGLang + DFlash2](linux/dsh/sglang-profiles.json) † | 163,840 | 1,736 | 208.5 | 36 | **77.1** |
| [Qwen3.8-27B W4A16 · vLLM](linux/vllm/start-qwen-rocm) ‡ | 163,840 | 1,721.1 | 193.1 | 34 | 66.5 |
| [Mistral 5 Nano Maya-M IQ3_S · Maya](linux/dsh/mistral-5-nano-maya-profile.json) § | 32,768 | 1,981.9 | 92.5 | 34 | 54.9 |
| [DeepSeek V4.1 Flash 1214 IQ1_M · Maya](linux/hardware/MAYA-1214-128K-2026-12-14.md) | 131,072 | 116.0 | 21.0 | 32 | 64.0 |
| [Qwen4 IQ8R · Radiance](linux/hardware/RADIANCE-GLM-FIXES-2026-12-18.md) | 131,072 | 3,833.0 | 180.2 | 32 | 66.0 |
| [Qwen4 UD-IQ4_XS · Strata](linux/dsh/strata-qwen4-35b-a3b-tp2-profile.json) | 131,072 | 4,214.6 | 216.4 | 31 | 67.2 |
| [Qwen4 IQ4R-V4 · Radiance](linux/hardware/RADIANCE-GLM-FIXES-2026-12-18.md) | 131,072 | 6,418.5 | 353.5 | 30 | 59.2 |
| [Hy4-Flash SQ-64 · Strata](linux/dsh/strata-hy4-flash-sq64-2gpu-profile.json) | 32,768 | 561.9 | 91.5 | 28 | 54.2 |
| [Inkling 2 Mini SQ-20 · Strata](linux/dsh/strata-inkling-sq20-2gpu-profile.json) | 262,144 | 2,210.6 | 157.9 | 23 | 64.7 |
| [GLM-5.3-Flash IQ2_XXS · Maya](linux/dsh/maya-glm-profile.json) | 32,768 | 340.4 | 14.9 | 22 | 53.6 |

**Read the speed columns as short bursts.** The client timed a streamed tool call with about 5,400–7,000 input tokens and 23–93 answer tokens. Model loading is excluded. Prompt rate divides input tokens by time to first token. Buffering can skew decode. Context is the configured limit, not the measured input length.

† SGLang uses the November 9 timing method. ‡ vLLM uses the December 12 client measurement with unknown cache reuse. The other ten rows had zero cached tokens. § Added December 19. Their quality scores come from isolated runs that day, Glimmer's on one card; the Glimmer speeds are from its preloaded repeat. Quality tests ran separately, sometimes on earlier builds. [Dates, builds and cache state](docs/WEBSITE-SUMMARY.md) · [Scoring and measurement guide](docs/BENCHMARKS.md)

[Radiance host-fence and GLM thermal fixes](linux/hardware/RADIANCE-GLM-FIXES-2026-12-18.md) · Radiance 2.10.1 host-mailbox fences completed 36 isolated IQ8R streams (128K prose 83.7 / Python 176.3 tok/s) with zero faults and cleared both latches; `MAYA_GLM_PREFILL_CPU=0` cut GLM peak CPU temperature from 97 °C to 88 °C. [Strata and Maya endurance](linux/hardware/STRATA-MAYA-SUSTAINED-2026-12-17.md) completed 102 streams across six routes (Qwen4 Strata 128K prose 254.3 / Python 422.0 tok/s).

## Build your own setup

1. [Get a first reply on both GPUs](docs/SETUP.md). Check ROCm, build a HIP server and verify that both cards carry model layers.
2. [Pick an engine and budget storage](docs/PROFILES.md). Match the weight format, device split and cache settings to your workload.
3. [Measure your run](docs/BENCHMARKS.md). Separate load time, prompt processing, generation and answer quality.

The test machine uses a PCIe 4.0 x16 switch uplink with x8 to each card. The first card drives the display. Available VRAM and peer transfers can differ on another motherboard. This repository includes profiles, scripts and reports. You supply the runtimes and weights. [Validation scope](VALIDATION.md)

## Explore the evidence

- [GPU startup and reservation checks](linux/hardware/GUARD-AUDIT-2026-12-17.md) · [Storage planning](linux/hardware/MODEL-STORAGE-INVENTORY.md)
- **Latest measurements** · [Qwen4 timing artifact](linux/hardware/QWEN4-TIMING-2026-12-19.md) · [Mistral 5 Nano and Muse Glimmer 1.5 routes](linux/hardware/GLIMMER-NANO-PRODUCTION-2026-12-19.md) · [Radiance host-fence & GLM thermal fixes](linux/hardware/RADIANCE-GLM-FIXES-2026-12-18.md) · [Radiance 2.10.1 gather fix](linux/hardware/RADIANCE-GATHER-2026-12-17.md) · [December 19 checks](linux/hardware/ENGINE-UPDATE-2026-12-19.md) · [GLM tuning and DeepSeek cache trials](linux/hardware/MAYA-CACHE-2026-12-15.md) · [Maya 1.2.19](linux/hardware/MAYA-1-2-19-2026-12-15.md) · [December 15 engine checks](linux/hardware/ENGINE-UPDATE-2026-12-15.md) · [Radiance RAM placement](linux/hardware/RADIANCE-RAM-2026-12-14.md) · [DeepSeek 1214 at 128K](linux/hardware/MAYA-1214-128K-2026-12-14.md)
- **More experiments** · [All benchmark reports](linux/hardware/CURRENT-AMD-BENCHMARKS.md) · [Trials and retired models](TRIALS.md) · [ComfyUI image and video](linux/graphics/README.md)
- **Project reference** · [Repository map and rules](REFERENCE.md) · [Changelog](linux/hardware/CHANGELOG.md) · [Runtime inventory](linux/network/LINUX-LLM-RUNTIME-HANDOFF.md)
