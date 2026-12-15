# Match a benchmark configuration

[Leaderboard](../README.md) · [First dual-GPU run](SETUP.md) · [Measurement guide](BENCHMARKS.md)

Choose one row. Disk figures are approximate payload sizes from the [version and weight inventory](WEBSITE-SUMMARY.md#1-enabled-routes). Allow additional space for caches, conversions, build files and rollback copies. Keep each disk below 90% used. The two 24 GB memory pools also need room for the attention cache and temporary buffers.

| Workload | Files to budget | Placement | Settings |
|---|---:|---|---|
| Qwen3.8-27B vLLM | 19 GB | SATA → both GPUs | [Launcher](../linux/vllm/start-qwen-rocm) |
| Same model with SGLang | Same 19 GB + 1.2 GB draft | SATA → both GPUs | [Profile](../linux/dsh/sglang-profiles.json) |
| Inkling 2 Mini SQ-20 | 19 GB | NVMe → both GPUs | [Expert parallel](../linux/dsh/strata-inkling-sq20-2gpu-profile.json) |
| Qwen4 Strata | 52 GB | SATA → GPUs and RAM | [UD-IQ4_XS](../linux/dsh/strata-qwen4-35b-a3b-tp2-profile.json) |
| Qwen4 Radiance | 42.8 or 58.2 GB | NVMe → GPUs and RAM | [IQ4R-V4 and IQ8R](../linux/dsh/radiance-profiles.json) |
| Flash-Next IQ3_XXS | 78 GB | NVMe streaming | [Strata](../linux/dsh/strata-iq3-upstream-profile.json) |
| Hy4-Flash SQ-64 | 130 GB | NVMe → GPUs and RAM | [Strata](../linux/dsh/strata-hy4-flash-sq64-2gpu-profile.json) |
| GLM-5.3-Flash | 96.5 GB | NVMe streaming + 40 GB RAM tier | [Maya](../linux/dsh/maya-glm-profile.json) |
| DeepSeek V4.1 Flash 1214 | 231.47 GB | NVMe streaming + RAM tier | [Maya AtomicChat IQ1_M](../linux/dsh/deepseek-v4.1-flash-1214-maya-atomic-iq1_m-profile.json) |

## Start with a model that fits in VRAM

Use the two Qwen3.8-27B rows to compare runtimes without changing the main weights. Both use AutoRound W4A16 GPTQ. SGLang adds a DFlash2 draft model, so the comparison includes speculative decoding.

1. Match the engine build in the inventory. Use a separate environment per engine. Check the [vLLM dependencies](../linux/vllm/rocm-requirements.txt) or [SGLang build script](../linux/hardware/build-sglang-rocm.sh) for local assumptions.
2. Point your own launcher at the model directory with its tokenizer and configuration. The public scripts use example paths and expect external environments. Inspect them before use. Keep the server on loopback.
3. For vLLM, the [tested command](../linux/vllm/start-qwen-rocm) splits tensors between two GPUs (TP2), allows one sequence and uses BF16 with a 6 GiB cache per GPU. Begin at a smaller context such as 4,096 to verify loading, then test the published 163,840 limit separately. Compare the launch log against the requested cache allocation.
4. Stop your own server before switching. For SGLang, verify the draft weights and prefix-cache setting in the profile. Record accepted draft tokens if the engine exposes them.

## Reproduce the Qwen4 comparison

- **Strata-rdna3** uses a packed 40-layer trunk, expert profile, separate n-gram shard and DFlash2 pack. The main model runs on both cards. Keep the draft head on one card. Match INT8 KV, 5,120 experts per card, the Q4_K down-projection fix and [tool adapter changes](../linux/hardware/STRATA-TOOLS-2026-12-12.md). Read the [initial build](../linux/hardware/STRATA-RDNA3-TP2-2026-12-12.md) alongside the [December 15 revision](../linux/hardware/ENGINE-UPDATE-2026-12-15.md).
- **Radiance** uses engine-specific .rad containers, TP2, BF16 KV and DFlash2. Both profiles require [CPU shard packing](../linux/hardware/RADIANCE-IQ8R-FIX-2026-12-12.md). Keep peer access **on for IQ4R-V4** and **off for IQ8R** on this layout. The IQ8R configuration previously faulted. Verify the patch and topology before attempting it. Budget [19.07 GiB of host memory](../linux/hardware/RADIANCE-RAM-2026-12-14.md) for n-grams.

## Move beyond VRAM

For a streaming run, keep the large files on fast local NVMe and verify every shard before starting. Match the expert cache and RAM tier as well as the quant. A model stored on NVMe can still execute entirely from RAM and VRAM after loading, as Hy4 does here.

For [DeepSeek 1214](../linux/hardware/MAYA-1214-PRODUCTION-2026-12-14.md), match [Maya 1.2.19](../linux/hardware/MAYA-1-2-19-2026-12-15.md) and the AtomicChat IQ1_M files. Check display-card memory first. The reference rig had only about 1 GiB spare on that card. Test at 32K before moving to [128K](../linux/hardware/MAYA-1214-128K-2026-12-14.md) and watch for swap activity.

## Check the adaptation

The exported paths, executable names and seals describe one installation. Use a local copy to map model, pack, tokenizer and executable paths. Never copy a qualification hash to bypass checks. Validate a short prompt and GPU placement, then exercise a tool call and exact follow-up on a compatible server. Record any differences before [comparing numbers](BENCHMARKS.md).
