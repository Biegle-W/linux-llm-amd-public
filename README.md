# Local LLM on dual AMD RX 7900 XTX

Sanitized public reference for a separately maintained private operational repository. The Linux tree is in [`linux/`](linux/). Example paths use `/opt/local-llm`, `/mnt/shared` and `/mnt/shared-nvme`; configure them locally.

Ten qualified routes are configured through one OpenAI-compatible API on TCP 10000. The [runtime handoff](linux/network/LINUX-LLM-RUNTIME-HANDOFF.md) lists them with their settings, guards and pins. Updated December 13, 2026.

## Project overview

### Hardware and serving architecture

- **Machine:** Intel i5-13600KF, 64 GB DDR5 (61.5 GiB visible), two Radeon RX 7900 XTX 24 GB cards (gfx1100, RDNA3) behind a PCIe switch (Gen4 x16 uplink, x8 per card). The first card also drives the display. Kernel `7.0.14-42-vmpt1` is the owner-selected default (source: [handoff](linux/network/LINUX-LLM-RUNTIME-HANDOFF.md#hardware-and-kernel)).
- **One API, one model at a time.** Clients use one OpenAI-compatible gateway on TCP 10000. It supports Chat Completions and native Responses (`POST /v1/responses`). The gateway forwards to a local hub service. The hub starts the requested model's engine, or switches to it, through managed launchers. It holds one backend at a time and unloads an idle backend after 600 s. Catalog and health requests never load a model. Authenticated `/v1/models` is the live list. Retired names get "Unknown or retired model" (sources: handoff, [network](linux/network/README.md), [changelog](linux/hardware/CHANGELOG.md)).
- **Guards:** a 100 °C stop for CPU, GPU and SSD; one 1 GiB free-RAM floor for every model load (since November 18); VRAM headroom and spill checks; a supervisor heartbeat; phase time budgets. GPU work is serialized behind `hardware/generated/GPU-LOCK`, which becomes a fault hold after a GPU fault (source: handoff, Guards).

**Engines in production** (source: handoff, *Runtime and source identities*; Strata 0.2.20 from the [Strata report](linux/hardware/STRATA-0219-RESEARCH-2026-11-22.md)):

| Engine | Version | Used for |
|---|---|---|
| vLLM (ROCm) | `0.33.0rc1.dev229+g3966924d5.rocm72` | Weights fully in VRAM, two-card tensor parallel: `qwen3.8-27b-vllm` |
| SGLang (gfx1100 build) | `f84475ccf593` | Weights fully in VRAM, two-card tensor parallel, with a DFlash2 draft model: `qwen3.8-27b-sglang-dflash2` |
| Strata | upstream `v0.2.31` (`53f58154dc32`; `strata` 0.1.80, `strata-inkling` 0.1.74, `strata-hy4` 0.1.67), built from source (December 14) | Large mixture-of-experts model streamed from SSD (`qwen3.8-flash-next-iq3_xxs`), Inkling 2 Mini through its `strata-inkling` engine (`inkling-2-mini-sq-20-strata-2gpu`), and Hy4-Flash through its `strata-hy4` engine (`hy4-flash-sq-64-strata`) |
| Radiance | 2.9.0 `acd90986892f` with local CPU shard packing | Qwen4 IQ4R-V4 and IQ8R, both TP2 with BF16 KV and DFlash2 |
| Strata Qwen4 | Strata-rdna3 `0ffc979` with Q4_K down and tool patches | `qwen4-35b-strata` on both GPUs, automatic tool guidance, single-GPU DFlash2 draft head and RAM-locked n-grams |
| Maya | `58ad9406b093` (v1.2.16, December 13) | SSD-streamed models with an expert RAM tier: `glm-5.3-flash-maya`, `deepseek-v4.1-flash-1214-maya-atomic-iq1_m` |
| llama.cpp | HIP build `0980447e53de` (December 14) | No route since Kolibri 1.1 was retired on December 5 |
| ComfyUI | 0.48.0 | Image and video ([graphics](linux/graphics/README.md)); not part of the LLM hub |

### Enabled models

Speed figures come from the latest standard short tool-call check on each route's current engine: one DSH read-tool round trip with about 5.4–7.9K prompt tokens and 25 tool definitions from a cold start. **Main quality ranking** since November 26 is the broad [rank tier](linux/hardware/CURRENT-AMD-BENCHMARKS.md#broad-ranking-test-november-26) (correct out of 45 shared items). **Tool-use** is the shared 55-item short tool-use score out of 100 (completed across the eleven then-enabled routes on December 2–12; [results JSON](linux/hardware/results/tooluse-short-shared-2026-12.json)). All figures are short checks, not sustained or full-context benchmarks. Source: [current results](linux/hardware/CURRENT-AMD-BENCHMARKS.md).

| Hub name | Engine | Weights / quant | Context | Placement | Decode tok/s | Prompt read tok/s | Quality: broad /45 · tool-use /100 |
|---|---|---|---:|---|---:|---:|---|
| `qwen3.8-flash-next-iq3_xxs` | Strata 0.2.31 | Qwen3.8-Flash-Next GSQ-RCO IQ3_XXS | 262,144 | SSD streaming (shared NVMe), both cards | 186.6 | 1,386 | 37/45 · 66.5 |
| `qwen3.8-27b-sglang-dflash2` | SGLang TP2 | Qwen3.8-27B AutoRound W4A16 + DFlash2 drafter | 163,840 | VRAM, both cards | 208.5 | 1,736 | 36/45 · 77.1 |
| `deepseek-v4.1-flash-1214-maya-atomic-iq1_m` | Maya 1.2.16 | DeepSeek V4.1 Flash 1214 AtomicChat IQ1_M | 131,072 | Dual GPU, NVMe streaming, RAM expert tier | 11.79 | 173.48 | 32/45 · 64.0 |
| `qwen3.8-27b-vllm` | vLLM TP2 | Qwen3.8-27B AutoRound W4A16 | 163,840 | VRAM, both cards | 153.1 | 1,766 | 34/45 · 66.5 |
| `qwen4-35b-radiance-iq4r` | Radiance 2.9.0 TP2 patched | Qwen4-35B-A3B IQ4R-V4 + DFlash2 | 131,072 | Both cards, RAM n-grams, P2P on | 340.3 | 6,527 | 32/45 · 57.9 |
| `qwen4-35b-radiance-iq8r` | Radiance 2.9.0 TP2 patched | Qwen4-35B-A3B IQ8R + DFlash2 | 131,072 | Both cards, RAM n-grams, P2P off | 208.0 | 3,943 | 32/45 · 66.0 |
| `qwen4-35b-strata` | Strata-rdna3 TP2 0ffc979 | Qwen4-35B-A3B UD-IQ4_XS | 131,072 | Both cards, INT8 KV, PLE in RAM | 247.4 | 4,411 | 31/45 · 54.9 |
| `hy4-flash-sq-64-strata` | Strata 0.2.31 `strata-hy4` | Tencent Hy4-Flash SQ-64 `.strata` + Engram Q8 + vision | 32,768 | Both cards EP (~34 GB VRAM, 22 GB RAM, ~36 GiB RAM free) | 102.3 | 578 | 28/45 · 54.2 |
| `inkling-2-mini-sq-20-strata-2gpu` | Strata 0.2.31 `strata-inkling` (DFlash 2) | Inkling 2 Mini SQ-20 `.strata` + vision | 262,144 | VRAM, both cards EP (~9.6 GB on display card) | 147.3 | 2,160 | 23/45 · 64.7 |
| `glm-5.3-flash-maya` | Maya 1.2.16 | GLM-5.3-Flash Maya-S v2 IQ2_XXS | 32,768 | SSD streaming (shared NVMe), 40 GB RAM tier | 13.2 | 236 | 22/45 · 53.6 |

1. Measured on the Strata RDNA3 fork, which was replaced and deleted on November 23. The weights are the same, and quality was not rerun (owner rule).
2. Source: [Strata 0.2.19/0.2.20 report](linux/hardware/STRATA-0219-RESEARCH-2026-11-22.md). These requests differ from the table's standard 6.4K-token tool check.
3. Scored on the retired one-card entry `inkling-2-mini-sq-20-strata` (Strata 0.2.19), which used the same weights. Thinking is always off on this route.
5. Strict tool check through the hub on November 25, when the route was added: a 69-token answer to a 6,239-token prompt from a cold start, load 35 s, at least 2.4 GiB free on each card. The follow-up turn reused the prompt cache (first token 0.8 s).
6. Source: [Hy4-Flash retry report](linux/hardware/HY4-FLASH-RETRY-2026-11-24.md). Measured on a side server on November 24 with the same engine and settings, before the route was added.

Maya 1.2.16, Qwen4 and Strata 0.2.31 speeds use the shared client clock on short streamed calls with zero cached tokens. Earlier engine figures use different timing methods.

[Sustained Qwen4 tests](linux/hardware/AMD-RUN-2026-12-12.md) completed 96 full streams. At the 128K tier, prose/Python client decode in tokens/s was Strata TP2 260.0/437.6, Radiance IQ4R-V4 121.1/273.0, Radiance IQ8R 61.8/142.0. [Combined Qwen4 Strata deployment](linux/hardware/STRATA-COMBINED-2026-12-12.md) passed strict hub validation. The current configuration scored 72.8 in isolation. The 54.9 hub ranking and sustained measurements predate it.

Every enabled route has passed a tool round trip through the hub. The latest check for each route:
- [Qwen4 Strata](linux/hardware/ENGINE-UPDATE-2026-12-14.md) passed on December 14. [Both Radiance variants](linux/hardware/RADIANCE-RAM-2026-12-14.md) passed strict hub validation on December 14 with RAM n-grams. Earlier sustained and quality results used disk.
- Flash-Next, the two-card Inkling and Hy4-Flash: strict tool check, December 14, on Strata 0.2.31 ([engine update ledger](linux/hardware/DAILY-UPDATES.md)).
- [DeepSeek 1214](linux/hardware/MAYA-1214-128K-2026-12-14.md) passed December 14. GLM passed December 13 on Maya 1.2.16.
- Both Qwen3.8-27B routes: guarded short tool-call check, November 7 and November 9; the vLLM Qwen route passed the strict check again on November 30. Their engines have had no update since (changelog, handoff).

[Long-context retrieval](linux/hardware/ALL-ROUTES-LONG-CONTEXT-2026-12-12.md) covered the nine original routes and both Radiance configurations. Flash-Next completed the longest ledger in 32.10 seconds. All seven configurations that fit it returned the exact answer, including both Radiance configurations.

### Trials (not hub routes)


New models tried on side servers. Adding one to the hub is the owner's decision.

| Model | Date | Engine | Placement | Decode tok/s | Prompt read tok/s | Quick quality test |
|---|---|---|---|---:|---:|---|
| [DeepSeek V4.1 Flash 1214 IQ1_M](linux/hardware/DEEPSEEK-1214-IQ1M-2026-12-14.md) | Dec 14 | Frozen Strata | Dual GPU layer split | 7.71 | 111.14 | Validation only |
| [DeepSeek V4.1 Flash 1214 IQ1_M](linux/hardware/DEEPSEEK-1214-IQ1M-2026-12-14.md) | Dec 14 | llama.cpp HIP | Dual GPU + CPU | — | — | Validation timed out |
| **Hy4-Flash SQ-64** | **Nov 24** | **Strata 0.2.21.1 side server (`strata-hy4` 0.1.67)** | **both cards, expert parallel, 34 GB of experts in VRAM and 22 GB in RAM, 32,768 context; about 36 GiB of RAM left** | **41–45** | **833 (10.9K-token agent prompt)** | **short tool-use test 72.1** (31/40, episodes 6/9); became the hub route `hy4-flash-sq-64-strata` on November 25 ([report](linux/hardware/HY4-FLASH-RETRY-2026-11-24.md)) |
| Hy4-Flash Maya-M | Nov 25 | Maya 1.1.78 side copy, tensor parallel (`--tp 2`, experts partly in RAM) | both cards, 35–45% of experts on the cards | 7–22 | 167–292 | not run (no faster than the layer split; [report](linux/hardware/HY4-FLASH-RETRY-2026-11-24.md#maya-m-tensor-parallel-november-25)) |
| Hy4-Flash Maya-M | Nov 24 | Maya 1.1.78 side copy | both cards, layer split (tensor parallel does not fit) | 16–22 | 280–301 | not run (slower than Strata on every request) |
| Hy4-Flash SQ-64 | Nov 22 | Strata 0.2.18 side install | one card, 32,768 context | 26–30 | 1,146 | harness 12/12 and 8/8, function calls 9/16, general 5/10 |
| Hy4-Flash Maya-M | Nov 22 | Maya 1.1.73 side copy | both cards | 13–32 | — | harness 11/12 and 8/8, function calls 9/16, general 6/10 |

Kolibri 1.1 was tried on a side server first and was the hub route `kolibri-1.1-iq4_xs` from November 24 until it was retired on December 5 (owner). Hy4-Flash SQ-64 on Strata became the hub route `hy4-flash-sq-64-strata` on November 25. Reports: [Kolibri 1.1](linux/hardware/KOLIBRI-1.1-TRIAL-2026-11-24.md), [Hy4-Flash on Strata](linux/hardware/HY4-FLASH-SQ64-2026-11-22.md), [Hy4-Flash on Maya](linux/hardware/HY4-FLASH-MAYA-M-2026-11-22.md).

### Retired models

| Name | Retired | Weights |
|---|---|---|
| DeepSeek 1017 Maya and Strata | December 14 | Retained for rollback |
| `kolibri-1.1-iq4_xs` (llama.cpp PR #32891) | December 5 | Deleted Dec 5 (38 GB GGUF + 534 MB build) |
| `ripple-65b-vllm` (vLLM) | December 5 | Deleted Dec 5 (33 GB GPTQ + 20 GB vLLM 0.34 venv) |
| `inkling-2-mini-sq-20-strata` (one card) | November 23, replaced by the two-card entry | Kept; the two-card entry uses them and they must not be deleted |
| `inkling-2-mini-q8` (llama.cpp) | November 23 | Deleted Dec 5 (22 GB, entries removed) |
| `empero-qwen3.8-35b-a3b` (llama.cpp) | November 23 | Deleted Dec 5 (19 GB, entries removed) |
| `nemotron-3.5-bolt-vllm` (vLLM) | November 23 | Deleted Dec 5 (41 GB, entries removed) |
| `qwen3.8-flash-next-iq3_xxs-upstream` | November 23, merged into the main Flash-Next name | Same weights as the main name |
| `ornith-1.5-122b`, `sage-a1.5`, `flint-40b-a2.5b` | November 11 | Deleted (114 GB freed) |
| Flash-Next UD-IQ1_M, both DeepSeek Coder IQ2_XXS routes | November 8 | Deleted |
| `nemotron-3.5-super-iq3`, `deepseek-v4.1-flash-1017-strata-xs`, `deepseek-v4.1-flash-1017-maya` | November 2 | Deleted (registry rows kept disabled) |

The registry entries of the routes retired on November 23 stay disabled. They are re-enabled only on the owner's instruction. Clients still set to a retired Inkling, or to `llama-local`, get `inkling-2-mini-sq-20-strata-2gpu`. Clients set to Empero or Bolt fall back to `qwen3.8-27b-sglang-dflash2`. On November 23 the Strata RDNA3 fork engine and its 0.2.19 build were also deleted, so no fork rollback exists. Sources: live registry flags, the handoff, the [changelog](linux/hardware/CHANGELOG.md) and the [storage inventory](linux/hardware/MODEL-STORAGE-INVENTORY.md).

### How models are tested

- **Validation** runs after an engine, route or weights change. One strict DSH read, matching result, exact second-step answer and owned unload per affected route. The first request supplies client timings with model load excluded.
- **Main quality ranking** uses the [shared rank tier](linux/benchmarks/shared/rank/README.md) on request. Rank strict correct answers out of the first 45, report the 30-item core and coverage out of 144. The budget after warm-up is 15 or 30 minutes according to route class.
- **Other quality checks** including quick blocks and gBench run only on request.
- **Tool-use ranking** uses the [separate short tool-use test](linux/hardware/quant-eval/tooluse/README.md). The [December results](linux/hardware/results/tooluse-short-shared-2026-12.json) cover the eleven then-enabled routes, including the three Qwen4 TP2 runs. [Maya 1214](linux/hardware/results/maya-1214-tooluse-2026-12-14.json) completed all 55 items on December 14.
- **Existing routes are not rerun.** The 216-item public suite runs only when the owner asks.
- **Same benchmarks as the NVIDIA server** (owner, November 26): [`benchmarks/shared/`](linux/benchmarks/shared/README.md) holds the shared model set, the tool-use items, the two test types (the validation test, minutes, on every change; the quality rankings, only when the owner asks) and, since December 4, the rank tier itself (owner: both servers have the same quality tests; the rank tier is the main ranking on both, the short tool-use test the tool-calling ranking) and the speed report fields; `python3 benchmarks/shared/check_shared.py --server amd` checks the server against them.
- **Engine update: strict tool check.** Each update is built in isolation and installed provisionally. Then every enabled route on that engine gets one strict two-step DSH read-tool round trip through the hub and an owned unload, followed by review and promotion, with rollback on failure. Since December 4 that is the whole check (owner): the six gBench template and tool cases (`run_golden.py --engine-check`, shared with NVIDIA) are a quality test and run only when the owner asks. A minor slowdown is never a reason to reject an update (sources: [engine update ledger](linux/hardware/DAILY-UPDATES.md), [method](linux/hardware/daily-update/README.md)).
- **Unit tests:** `python3 -m unittest discover -s hardware -p "test_*.py"` (731 tests pass, 2 skipped) and `python3 -m unittest discover -s dsh -p "test_*.py"` (76 tests pass), December 9.

### Where to find results

- [Short tool-use test, November 24](linux/hardware/TOOLUSE-SHORT-TEST-2026-11-24.md): the tool-calling ranking (the main ranking until November 26) of the nine routes then enabled (Hy4-Flash: [its report](linux/hardware/HY4-FLASH-RETRY-2026-11-24.md)), with [results JSON](linux/hardware/results/tooluse-short-2026-11-24.json).
- [Current results](linux/hardware/CURRENT-AMD-BENCHMARKS.md): speed table, the broad quality ranking, the tool-use ranking, the old 216-item ranking and the quick-test table.
- [Kolibri 1.1 trial](linux/hardware/KOLIBRI-1.1-TRIAL-2026-11-24.md) and its [results JSON](linux/hardware/results/kolibri-1.1-trial-2026-11-24.json).
- [Strata 0.2.19/0.2.20 report](linux/hardware/STRATA-0219-RESEARCH-2026-11-22.md): Flash-Next and Inkling on upstream Strata, the fork comparison, and the November 23 update to 0.2.20.
- [Engine update ledger](linux/hardware/DAILY-UPDATES.md): engine version changes and their checks, latest December 14. The November 23 Strata 0.2.20 update is in the Strata report and the changelog.
- [Changelog](linux/hardware/CHANGELOG.md): every change, with links to dated reports.
- [Validation](VALIDATION.md): validation scope of this public reference.

### Latest changes

- **Dec 14.** [Radiance RAM placement](linux/hardware/RADIANCE-RAM-2026-12-14.md) · Both Radiance routes use 19.07 GiB of host RAM for n-grams. Matched DSH calls were faster after loading, with longer startup.

- **Dec 14.** [Maya 128K and rankings](linux/hardware/MAYA-1214-128K-2026-12-14.md) · Maya 1214 now serves 131,072 tokens. It tied for fourth at 32/45 in the broad ranking and scored 64.0/100 in tool use (rank 6 of 10).

- **Dec 14.** [Maya long-context tests](linux/hardware/MAYA-1214-LONG-CONTEXT-2026-12-14.md) · Maya 1214 retrieved all three codes in order and generated 512 tokens at 32K, 64K, 128K and 256K. Production now uses 128K. Decode rates were 10.07 / 11.58 / 11.23 / 8.58 tok/s respectively.

- **Dec 14.** [Maya production switch](linux/hardware/MAYA-1214-PRODUCTION-2026-12-14.md) · Maya initially served DeepSeek 1214 AtomicChat IQ1_M at 32K. Both AMD 1017 routes retired. The ten enabled routes include eight shared API names and two Radiance routes.

- **Dec 14.** [DeepSeek V4.1 Flash 1214 IQ1_M](linux/hardware/DEEPSEEK-1214-IQ1M-2026-12-14.md) · Maya and frozen Strata passed isolated dual-GPU read-tool validation at 8K. llama.cpp loaded with lazy Engram reads but timed out before the first token. No route was added.

- **Dec 14.** [Engine maintenance](linux/hardware/ENGINE-UPDATE-2026-12-14.md) updated Strata 0.2.31, Qwen4 Strata-rdna3 0ffc979 and llama.cpp 0980447e53de plus ComfyUI 0.48.0. All four Strata routes passed strict hub validation.

- **Dec 13.** [Maya 1.2.16 and llama.cpp 261cd49cda06](linux/hardware/ENGINE-UPDATE-2026-12-13.md) installed. DeepSeek and GLM passed strict validation. llama.cpp remains inactive.
- **Dec 13.** [Project audit](linux/hardware/REPO-AUDIT-2026-12-13.md) verified all 11 routes and reclaimed 13.1 GB from superseded builds. No weights or production settings changed.
- **Dec 12.** [Qwen4 Strata](linux/hardware/STRATA-COMBINED-2026-12-12.md) now combines automatic tool guidance with the [single-GPU draft head](linux/hardware/STRATA-DF2-2026-12-12.md). Both cards run the main model.

- **Dec 12.** [Engine maintenance and Qwen4 tests](linux/hardware/AMD-RUN-2026-12-12.md) updated Strata and inactive llama.cpp, ranked all three Qwen4 routes and checked long streams. The Mac reached the LAN API. [Research notes](linux/hardware/FORUM-OPTIMIZATION-SOURCES.md) cover Flash-Next and DeepSeek.

- **Dec 12.** [Qwen4 TP2 production](linux/hardware/QWEN4-TP2-PRODUCTION-2026-12-12.md) switched Strata to both GPUs and revalidated both Radiance variants. Existing API IDs are unchanged.

- **Dec 12.** [Dual-GPU Strata quality and sustained generation](linux/hardware/QWEN4-TP2-QUALITY-2026-12-12.md) tied one-card Strata at 31/45 and completed six 4,096-token streams.

- **Dec 12.** [Qwen4 long-context comparison](linux/hardware/QWEN4-FOUR-2026-12-12.md) gave 12 exact answers. The two-card Strata trial led at 32K, 64K and 128K.

- **Dec 12.** [Two-card Qwen4 validation](linux/hardware/STRATA-RDNA3-TP2-2026-12-12.md) passed on patched Strata-rdna3 following the [custom engine review](linux/hardware/CUSTOM-ENGINES-2026-12-12.md). All eleven production routes are unchanged.

- **Dec 12.** [Repository audit](linux/hardware/REPO-AUDIT-2026-12-12.md) corrected runtime paths, restored public JSON parsing and fixed the offline admission test. Production routes and scores are unchanged.

- **Dec 12.** Added [Radiance TP2](linux/hardware/RADIANCE-PRODUCTION-2026-12-12.md) at 131,072 tokens. Both passed validation. Main ranking results were IQ4R-V4 32/45 and IQ8R 32/45.
- **Dec 12.** Seven underlying models and nine shared API names match the NVIDIA server. Validation now uses the same strict two-step DSH task and client timing definitions. Both servers rank the first 45 frozen items and report core and coverage separately.

- **Dec 12:** [Long-context retrieval](linux/hardware/ALL-ROUTES-LONG-CONTEXT-2026-12-12.md) returned 18 exact answers in 19 hub requests. Inkling repeated the codes on the middle prompt.
- **Dec 12:** [Radiance long-context trial](linux/hardware/RADIANCE-LONG-CONTEXT-2026-12-12.md) passed at 32K, 64K and near 131K with both Qwen4 weight formats.
- **Dec 12:** [Radiance trial](linux/hardware/RADIANCE-COMPAT-2026-12-12.md) passed the read-tool check on one and two cards with IQ4R-V4. IQ8R passed after the [loader workaround](linux/hardware/RADIANCE-IQ8R-FIX-2026-12-12.md). The hold is cleared.
- **Dec 12:** Restored the LAN listener. [Gateway checks and client status](linux/network/LAN-GATEWAY-2026-12-12.md).
- **Dec 12:** Maya 1.2.14 passed strict tool validation on both routes. DeepSeek 10.2 tok/s, GLM 13.1 tok/s ([ledger](linux/hardware/DAILY-UPDATES.md)).
<details>
<summary>Earlier changes, November 17 to December 11</summary>

- **Dec 11 (second run):** Maya 1.2.12 (GLM, DeepSeek) promoted after parity and the strict tool check: GLM 12.5 tok/s (12.8 on 1.2.11), DeepSeek 6.8 tok/s (7.6), a warning ([ledger](linux/hardware/DAILY-UPDATES.md)).
- **Dec 11:** daily engine update (the server was off on December 10). Maya 1.2.11 (GLM, DeepSeek) promoted after parity and the strict tool check: DeepSeek 7.6 tok/s (7.4 on 1.2.9), GLM 12.8 tok/s (13.2). Strata 0.2.29, vLLM and SGLang current ([ledger](linux/hardware/DAILY-UPDATES.md)).
- **Dec 9:** completed the shared 55-item short tool-use ranking across the nine routes then enabled (Qwen3.8-27B SGLang 77.1, DeepSeek on Strata 70.3, Qwen3.8-27B vLLM 66.5, Flash-Next 66.5, Inkling 64.7, DeepSeek on Maya 63.5, Qwen4-35B 54.9, Hy4-Flash 54.2, GLM 53.6; [results](linux/hardware/results/tooluse-short-shared-2026-12.json)), hardened guards/hub/routers/ComfyUI locking/weights tracker, added `manual_update.py`, pruned ~21 GB of superseded builds, and synced `local-llm-public` ([changelog](linux/hardware/CHANGELOG.md)).

- **Dec 9:** daily engine update. Maya 1.2.9 (GLM, DeepSeek) promoted after parity and the strict tool check: GLM 13.2 tok/s (13.4 on 1.2.8), DeepSeek 7.4 tok/s (6.8). Strata 0.2.29, vLLM and SGLang current ([ledger](linux/hardware/DAILY-UPDATES.md)).
- **Dec 8:** Maya 1.2.8 (GLM, DeepSeek) promoted after parity and the strict tool check: GLM 13.4 tok/s (13.5 on 1.2.5), SSD wait 75 ms per token (73); DeepSeek 6.8 tok/s (8.1), a warning ([ledger](linux/hardware/DAILY-UPDATES.md)).
- **Dec 8:** daily engine update. Strata 0.2.29 (control 0.1.77) promoted for Flash-Next, Inkling and Hy4-Flash after the strict tool check on each: Flash-Next 180.3 tok/s (172.7), Inkling 146.5 by the engine count (140.5), Hy4-Flash 69.3 (60.3-62.5). Also that day: the seal check accepts files on the two exFAT model drives by drive ID, size and timestamp after a reboot, and the update guard keeps a GPU hold only on fault evidence (both owner decisions; [changelog](linux/hardware/CHANGELOG.md)).
- **Dec 7:** weights moved off the system SSD at the owner's request: GLM, DeepSeek and Flash-Next to the second NVMe, Qwen4-35B to the SATA SSD. All five routes pass the tool check from the new drives; GLM 13.5 tok/s (11.3) with 73 ms SSD wait per token (94), DeepSeek on Maya 8.1 (7.7), Flash-Next 172.7 (168.0), loads 30-55% shorter; Qwen4 at the same speed with a longer load (about 80 s). System SSD 82% → 31% used ([report](linux/hardware/WEIGHTS-MOVE-2026-12-07.md)).
- **Dec 7:** daily engine update. Maya 1.2.5 (GLM, DeepSeek) promoted after parity and the strict tool check. The first check ran one minute after the build and was slow on SSD reads (DeepSeek 1.8, GLM 5.0 tok/s); the repeat 6 minutes later gave DeepSeek 7.7 (6.3 on 1.2.2) and GLM 11.3 tok/s (8.9; SSD wait 94 ms per token against 145). Strata, vLLM and SGLang current ([ledger](linux/hardware/DAILY-UPDATES.md)).
- **Dec 6:** daily engine update. Maya 1.2.2 (GLM, DeepSeek) promoted after parity and the strict tool check; DeepSeek at the same speed, GLM 8.9 against 12.6 tok/s on its check because of a longer SSD wait (same work per token). Strata, vLLM and SGLang current ([ledger](linux/hardware/DAILY-UPDATES.md)).
- **Dec 5:** `kolibri-1.1-iq4_xs` and `ripple-65b-vllm` retired at the owner's request ("retire Kolibri 1.1 and Ripple-65B from both server"): route entries, the Ripple launchers and plugin removed; weights and the Kolibri llama.cpp build stay on disk. Nine routes remain ([changelog](linux/hardware/CHANGELOG.md)).
- **Dec 7:** `qwen4-35b-strata` now runs a Strata 0.2.28 source build with pull request #7797 and the DFlash2 drafter instead of the MTP layer: on the same prompts chat decode is 151 against 121 tok/s and agent decode 292 against 194, with every expert on the card; strict check passed (166 tok/s on its short tool-call answer, 192 before) ([report](linux/hardware/QWEN4-STRATA-DFLASH2-2026-12-07.md)).
- **Dec 5:** `qwen4-35b-strata` now runs the PR #7774 build with the rdna_gr fix and the MTP drafter (`--spec 4 --spec-min-p 0.5`): MTP drafts are accepted on the 7900 XTX (77-100%, 1 of 194 before), warm decode 173 against 140 tok/s on a short test; strict check passed at 192 tok/s ([report](linux/hardware/QWEN4-STRATA-MTP-2026-12-05.md)).
- **Dec 4:** Qwen4-35B-A3B tested on llama.cpp b12981 (not installed): with its built-in MTP head on one card it matches the Strata route on the same cases (code 133 against 130 tok/s; faster on a 7K prompt, slower on a 42.6K one). SGLang needs other weights and a port; researched only, nothing downloaded ([report](linux/hardware/QWEN4-OTHER-ENGINES-2026-12-04.md)).
- **Dec 1:** engine update. Maya 1.1.89 (GLM, DeepSeek) promoted after the strict tool check and the six gBench template and tool cases, at the same speed; llama.cpp updated to build b12910 (no route uses it; kernel tests on each card and a guarded two-card smoke passed). vLLM, SGLang and Strata current ([ledger](linux/hardware/DAILY-UPDATES.md)).
- **Nov 30 (later):** Ripple moved to vLLM 0.34.0 with ROCm 10.0 in its own environment (owner: "Qualify and promote Ripple only"): gBench 6 of 6 and the strict tool check passed; it reads a 30K prompt about 37% faster and decodes at the same speed. Qwen on vLLM stays on the old build ([report](linux/hardware/VLLM-034-RIPPLE-2026-11-30.md)).
- **Nov 30:** engine update. Maya 1.1.86 (GLM, DeepSeek) and Strata 0.2.23 (Flash-Next, Inkling, Hy4-Flash) promoted after the strict tool check and the six gBench template and tool cases on every affected route; llama.cpp updated to build b12858 (no route uses it; kernel tests on each card and a guarded two-card smoke passed). Flash-Next and Hy4-Flash run at the same speed. Inkling drafts only with DFlash 2 on 0.2.23; at the owner's request its file was downloaded and tested, and agent-turn decode is now 128 tok/s (92 with the old DSpark, 57 with no drafter). vLLM and SGLang current ([ledger](linux/hardware/DAILY-UPDATES.md)).
- **Nov 26:** daily engine update. llama.cpp updated to build b12782 (no route uses it; kernel tests on each card and a guarded two-card smoke passed). vLLM, SGLang, Maya and Strata are current; vLLM 0.34.0 is out only for ROCm 10.0 and was not installed ([ledger](linux/hardware/DAILY-UPDATES.md)).
- **Nov 26:** the API now lists the same model names as the NVIDIA server ([table](linux/benchmarks/shared/README.md#api-names)), for example `qwen3.8-27b-sglang` and `kolibri-1.1-llamacpp`. The old names in the table below still work.
- **Nov 26:** models and benchmarks aligned with the NVIDIA server ([shared benchmarks](linux/benchmarks/shared/README.md)). Seven models run on both; `ripple-65b-vllm` stays as an AMD-only route. The short tool-use test now uses the NVIDIA server's 55 items (none matched the ones drawn here), and engine updates add the six gBench template and tool cases, as on NVIDIA. The existing scores are on the old items until rerun.
- **Nov 26:** the broad ranking test is now the main quality ranking (owner); the short tool-use test stays as the tool-calling ranking.
- **Nov 25–26:** broad ranking test run on all ten routes, 4 hours ([report](linux/hardware/RANK-TEST-2026-11-26.md)): Flash-Next, Qwen3.8-27B SGLang and DeepSeek on Maya lead on the 45 shared items; GLM and Inkling last; most of the order is not statistically separated.
- **Nov 25:** broad quality ranking test built (rank tier: 30-item core for every route, up to 144 items within 15 or 30 minutes; not run on any route yet; [how it works](linux/hardware/quant-eval/rank/README.md)).
- **Nov 25:** daily engine update. Strata 0.2.22 (Flash-Next, two-card Inkling, Hy4-Flash), Maya 1.1.81 (GLM, DeepSeek) and llama.cpp b12738 promoted after upstream research, a side-by-side speed run or per-card parity tests, and the strict tool check on every affected route. Speed is unchanged in the side-by-side run, which sends `temperature: 0`. Behaviour change: on Strata 0.2.22 a request that names no sampling settings gets the model card's sampling instead of greedy decoding (Flash-Next; Inkling also moved from greedy to temperature 1.0). For Flash-Next this roughly halves decode on such requests: 51–57 against 94–103 tok/s with `temperature: 0` in a side test (the hub check: about 90 against 139 tok/s in the engine log). Requests that set `temperature` are unaffected. Later the same evening the owner then had greedy restored as the route default (a `"sampling": {"temperature": 0}` block in the route config, resealed); the strict hub recheck after it: load 119 s, 6,335-token prompt first token 4.5 s, 84 answer tokens at 139.0 tok/s in the engine log (138.9 on November 24), drafts accepted 60 of 66, lowest free VRAM 1.65 GiB per card. Requests that set their own sampling still get it. Strata DeepSeek has no update (upstream deleted that engine); vLLM and SGLang are current ([ledger](linux/hardware/DAILY-UPDATES.md)).
- **Nov 25:** Hy4-Flash Maya-M tried in tensor parallel across both cards after a council research pass (owner request). It loads in about a minute with the start-up measurement skipped, but decodes at 7–22 tok/s, no faster than the layer split and far from the Strata route ([report](linux/hardware/HY4-FLASH-RETRY-2026-11-24.md#maya-m-tensor-parallel-november-25)).
- **Nov 25:** Hy4-Flash SQ-64 added as the hub route `hy4-flash-sq-64-strata` (owner decision): Strata 0.2.21.1 `strata-hy4` across both cards, the same sealed settings as the November 24 trial (experts capped at 32 GB in VRAM). Strict tool check through the hub passed (load 35 s). Its short tool-use score, 72.1, ties GLM for second in the ranking; it decodes at 41–45 tok/s and leaves about 36 GiB of RAM free ([report](linux/hardware/HY4-FLASH-RETRY-2026-11-24.md)).
- **Nov 24:** Hy4-Flash retried on the updated engines with the downloaded weights. On Strata 0.2.21.1 across both cards it decodes at 41–45 tok/s (26–30 on one card on November 22), leaves about 36 GiB of RAM free (about 4 GB before) and scores 72.1 on the short tool-use test, level with GLM; Maya-M on Maya 1.1.78 is slower. Still a trial; adding it as a route is the owner's call ([report](linux/hardware/HY4-FLASH-RETRY-2026-11-24.md)).
- **Nov 24:** Strata 0.2.21.1 (Flash-Next and the two-card Inkling) and Maya 1.1.78 (GLM and DeepSeek) promoted after a side-by-side speed run and the strict tool check. Inkling reads a 13K agent prompt faster (5.8 against 7.7 s) and now reuses the prompt cache on the next turn; Flash-Next is unchanged; DeepSeek on Maya reads its first prompt faster, GLM decodes slightly slower ([ledger](linux/hardware/DAILY-UPDATES.md)).
- **Nov 24:** the short tool-use test (the NVIDIA server's ranking test) was rebuilt here from BFCL v4 and run on all nine routes; it was the quality ranking until November 26. Top three: Qwen3.8-27B on SGLang 74.6, GLM-5.3-Flash 72.1, Qwen3.8-27B on vLLM 71.5 ([report](linux/hardware/TOOLUSE-SHORT-TEST-2026-11-24.md)).
- **Nov 24:** llama.cpp updated to build b12681 (`d141011c2578`, 52 commits). No enabled route uses the installed build, so it was checked on a guarded side server on both cards: answers, a tool round trip and a 42,619-token prompt passed. Kolibri stays on its pull-request pin, which has not moved ([ledger](linux/hardware/DAILY-UPDATES.md)).
- **Nov 24:** Kolibri 1.1 added as the hub route `kolibri-1.1-iq4_xs` (owner decision). It runs on its own pinned build of the llama.cpp pull request, on both cards with 262,144 context. The strict tool check passed through the hub (load 83 s, decode 80 tok/s). The hub now serves nine models ([report](linux/hardware/KOLIBRI-1.1-TRIAL-2026-11-24.md)).
- **Nov 24:** Kolibri 1.1 tried on a side build of the llama.cpp pull request: it loads on both cards with the full 262,144 context and finds a code word at 238K tokens; quick test G 14/14, harness 8/12, function calls 12/16, general 7/10. Not a hub route ([report](linux/hardware/KOLIBRI-1.1-TRIAL-2026-11-24.md)).
- **Nov 23:** standing rule: when a new model does not fit, retired weights may be deleted without asking again, only as much as needed ([handoff](linux/network/LINUX-LLM-RUNTIME-HANDOFF.md)).
- **Nov 23:** gBench Golden Set added as block G of the quick quality test ([changelog](linux/hardware/CHANGELOG.md), [quick test](linux/hardware/quant-eval/quick/README.md)).
- **Nov 23:** Inkling 2 Mini kept only as `inkling-2-mini-sq-20-strata-2gpu`; `inkling-2-mini-sq-20-strata` and `inkling-2-mini-q8` retired with weights kept. The hub then served eight models, with no llama.cpp route until Kolibri 1.1 on November 24 ([changelog](linux/hardware/CHANGELOG.md)).
- **Nov 23:** `empero-qwen3.8-35b-a3b` and `nemotron-3.5-bolt-vllm` retired with weights kept; the hub then listed ten models ([changelog](linux/hardware/CHANGELOG.md)).
- **Nov 23:** Strata RDNA3 fork and the 0.2.19 build deleted (about 1.6 GB); `strata/` keeps only `.venv` ([changelog](linux/hardware/CHANGELOG.md)).
- **Nov 23:** Flash-Next switched from the fork to sealed upstream Strata 0.2.20. It reads long prompts about twice as fast, uses about half the RAM (19 against 37 GB) and decodes code about 10% slower ([report](linux/hardware/STRATA-0219-RESEARCH-2026-11-22.md)).
- **Nov 23:** two-card Inkling SQ-20 entry added (262,144 context, code decode 81–84 tok/s) ([report](linux/hardware/STRATA-0219-RESEARCH-2026-11-22.md)).
- **Nov 23:** both upstream Strata entries updated to 0.2.20, resealed, and passed the strict tool check ([report](linux/hardware/STRATA-0219-RESEARCH-2026-11-22.md)).
- **Nov 23:** one-card Inkling SQ-20 on Strata 0.2.19 added as its own route (code decode 86–90 tok/s; quick test 12/12 and 8/8 harness, 11/16 function calls, 4/10 general); retired later the same day ([changelog](linux/hardware/CHANGELOG.md)).
- **Nov 22:** Flash-Next on upstream Strata 0.2.19 added as its own entry at the owner's request, beside the fork route ([changelog](linux/hardware/CHANGELOG.md)).
- **Nov 22:** upstream Strata 0.2.19 measured against the fork: faster prompt reading, about half the RAM, slower code decode; nothing switched ([report](linux/hardware/STRATA-0219-RESEARCH-2026-11-22.md)).
- **Nov 22:** two Hy4-Flash trials (on Strata 0.2.18 and on Maya 1.1.73) ran the quick test; neither became a hub route ([current results](linux/hardware/CURRENT-AMD-BENCHMARKS.md#quick-quality-test-new-models-from-november-22)).
- **Nov 22:** llama.cpp `1fb8a269603b` and Maya 1.1.73 promoted; ComfyUI 0.46.0 researched and not installed ([ledger](linux/hardware/DAILY-UPDATES.md)).
- **Nov 22:** quick quality test built; it replaces the 216-item suite as the routine test ([plan](linux/hardware/QUICK-QUALITY-PLAN-2026-11-22.md)).
- **Nov 22:** cleanup deleted superseded trial builds and two old archives (10.9 GB and 3.2 GB) ([changelog](linux/hardware/CHANGELOG.md)).
- **Nov 18:** one 1 GiB free-RAM floor for every model load; Maya and Strata DeepSeek wait up to 15 s for VRAM release after a switch ([changelog](linux/hardware/CHANGELOG.md)).
- **Nov 17:** Flash-Next tuned, then moved to the RDNA3 fork with no fixed expert RAM budget; public suite 169 of 216 ([changelog](linux/hardware/CHANGELOG.md)).

</details>

## Rules

**Scope and publishing**
- This server maintains only two AMD repos: the private operational repository and this public reference. Other Linux NVIDIA and Windows repos, and old snapshots, are references unless the owner assigns them.
- After authorized changes, keep both repos, the results and the handoff in step. Reviewed commits and normal (non-force) pushes to both `origin/main` branches are authorized. Verify the remote refs afterwards, preserve unrelated changes, and report exact blockers.
- The operational handoff has a byte-identical private copy on the shared SATA drive (`/mnt/shared/LINUX-LLM-RUNTIME-HANDOFF.md`). That copy is the private text, not this public one.
- Public edits are targeted and hand-sanitized: no home or mount paths, LAN or tailnet addresses, or identity names. Public profiles use `/opt/local-llm` paths. The `PRIVATE` regex of the retired publisher in `linux/hardware/daily-update/publish.py` is the check.
- Never publish credentials, personal or client settings, chat state, raw private logs, model weights, environments or runtime binaries. Private agent workflow, checkpoints and context tools stay out of public exports and the shared handoff.

**Runtime safety**
- Preserve installed paths, exact source and weight pins, manual runtime pins, every guard, the owner-selected kernel default (`7.0.14-42-vmpt1`, with the stock kernel installed as fallback), unrelated applications and paused schedules. Documentation upkeep never authorizes a trial, engine upgrade, restart, hold release or schedule change.
- GPU work is serialized behind an owned `hardware/generated/GPU-LOCK`. A lock you do not own, or unknown KFD ownership, blocks you. After a GPU fault the lock is a fault hold: no GPU work, retries or reboots until the owner releases it. Since December 8 (owner) a hold needs fault evidence (kernel fault, watchdog fault, GPU client left behind, failed cleanup, or a real memory, temperature, VRAM-spill or storage trip); a failed run without it releases the lock.
- Qualified native profiles are sealed (`config_sha256`) in `dsh/qualified-native-profiles.json` (4 seals including two disabled 1017 profiles) and `dsh/qualified-strata-qwen-profiles.json` (5 seals: `qwen3.8-flash-next-iq3_xxs`, `inkling-2-mini-sq-20-strata-2gpu`, retired `inkling-2-mini-sq-20-strata`, `hy4-flash-sq-64-strata`, and `qwen4-35b-strata`). Editing a sealed profile breaks admission until it is requalified and resealed; never fake a seal.

**Engines and models**
- Engine update policy (owner, November 7): always take the latest engine version unless it breaks something. A minor slowdown is never a reason to reject.
- Which version (owner, November 22): the target is the latest version best supported on these RDNA3 cards, not simply the newest release. Check RX 7900-specific forks and branches and what their authors run in production, and prefer a version tested on gfx1100 over an untested newer head. Current outcome: Flash-Next, Inkling and Hy4-Flash run upstream Strata `v0.2.29`; `qwen4-35b-strata` stays pinned on its DFlash2 source build; no llama.cpp route is enabled since December 5.
- Engine update steps run one at a time (November 22): never start a guarded GPU stage while a build is running or the CPU is hot, and never reuse a stage folder after a failed stage. Both mistakes latched a hold that day. Strata updates are built in a fresh stage folder, measured, resealed and given the strict tool check; never in `strata/`.
- Daily agent maintenance runs at 03:00 Toronto time for Maya, llama.cpp, Strata including Qwen4, vLLM, SGLang, Radiance and ComfyUI. Validate eligible updates individually and roll back failed changes. The retired systemd updater stays disabled.
- Quality checks, including new weights, run only when requested. Use the shared short validation after a change.
- New engines or models need isolated qualification before promotion. For a new model, check a gfx1100 vLLM or SGLang INT4 route before keeping it on GGUF.
- Deleting weights or data is the owner's call, with one standing exception (owner, November 23). When a new model does not fit, the retired weights listed in the handoff may be deleted without asking again. Delete only as much as the new model needs, and report the deletion. Never delete the Inkling SQ-20 `.strata` files, which `inkling-2-mini-sq-20-strata-2gpu` uses. Weights of enabled routes still need the owner's OK. After a deletion, drop the route's entries.

**Storage (90% limit)**
- Keep each drive below 90% used. Before downloading or copying weights, run `python3 dsh/shared_storage.py --place static --size-gb N` or replace `static` with `streaming`. The check refuses projected usage of 90% or higher. For `streaming` it creates the target folder; for `static` the folder must already exist.
  - `static` goes to the shared SATA drive's `vLLM-Models`.
  - `streaming` goes to the shared NVMe drive's `LLM-Models`.
- Streaming packs, tokenizers and profiles stay in `models/streaming/` on the system drive; since December 7 (owner) the large weight files of GLM, DeepSeek and Flash-Next are linked from there to `/mnt/shared-nvme/LLM-Models`. Both Radiance containers live on the shared NVMe, and Qwen4 Strata weights link to `/mnt/shared/GGUF-Models` ([report](linux/hardware/WEIGHTS-MOVE-2026-12-07.md)). Never move validated assets as housekeeping.
- The check is advisory: downloaders do not call it themselves.

**Writing**
- Use English for all communication and GitHub content.
- Keep current docs short and current. Replace superseded state instead of adding to it. Each change gets one line in the [changelog](linux/hardware/CHANGELOG.md) and a dated report for its evidence.

## Layout

Paths below are inside `linux/`.

| Path | What it holds |
|---|---|
| `dsh/` | Hub (`model_hub.py`), routers, runtimes, route registries and profiles, DSH frontend |
| `network/` | API gateway, systemd units, the runtime handoff |
| `hardware/` | Operational scripts (`rocm-env.sh`, guards), unit tests `test_*.py`, dated reports `*-2026-*.md`, `results/` JSON |
| `hardware/quant-eval/quick/` | Quick quality test: block G (`run_golden.py`), block A (`run_quick.py`), graders and stand-ins |
| `hardware/daily-update/` | Retired nightly updater, publisher and systemd unit sources (kept for version checks and reference) |
| `hardware/generated/` | Ignored live state: `GPU-LOCK`, sealed engine builds (`strata-0229-2026-12-08/`, `strata-0228-qwen4-dflash2-2026-12-07/`, `daily-update/2026-12-09T-maya/`), weights tracker report |
| `vllm/`, `sglang/`, `maya/`, `strata-dsv41/`, `graphics/` | Engine launchers and pins; ignored venvs and sources sit beside them |
| `strata/` | Only `.venv`, the Python environment the Strata launchers use (the RDNA3 fork tree was deleted on November 23); keep it |
| `bin/`, `launchers/` | `llm-*` CLI wrappers and desktop launchers |
| `models/streaming/` | Ignored streaming weights for Strata and Maya |
| `llm-tools/` | Ignored toolchains: Python, ROCm SDK, RCCL, caches |

Dated reports stay flat in `hardware/` because many links and a few code strings point at them; find them through the [changelog](linux/hardware/CHANGELOG.md).

## Doc map

| Need | Read |
|---|---|
| Current state, routes, guards, pins, open items | [Runtime handoff](linux/network/LINUX-LLM-RUNTIME-HANDOFF.md) |
| Current measurements | [Current results](linux/hardware/CURRENT-AMD-BENCHMARKS.md) |
| Flash-Next and Inkling on upstream Strata | [Strata 0.2.19/0.2.20 report](linux/hardware/STRATA-0219-RESEARCH-2026-11-22.md) |
| What changed and when | [Changelog](linux/hardware/CHANGELOG.md) |
| Broad quality ranking, time-boxed | [Results, November 26](linux/hardware/RANK-TEST-2026-11-26.md), [rank tier](linux/hardware/quant-eval/rank/README.md), [design](linux/hardware/quant-eval/rank/DESIGN.md) |
| Quality test for a new model | [Quick quality test](linux/hardware/quant-eval/quick/README.md), [plan](linux/hardware/QUICK-QUALITY-PLAN-2026-11-22.md) |
| Daily engine updates | [Ledger](linux/hardware/DAILY-UPDATES.md), [method](linux/hardware/daily-update/README.md) |
| Drives and weight files | [Storage inventory](linux/hardware/MODEL-STORAGE-INVENTORY.md) |
| Card layout and crash runbook | [AMD working setup](linux/hardware/AMD-WORKING-SETUP-2026-11-07.md) (November 7 state) |
| Website summary (what biegle.ca reads) | [docs/WEBSITE-SUMMARY.md](docs/WEBSITE-SUMMARY.md) |
| Model trials | [Kolibri 1.1](linux/hardware/KOLIBRI-1.1-TRIAL-2026-11-24.md), [Hy4-Flash on Strata](linux/hardware/HY4-FLASH-SQ64-2026-11-22.md), [Hy4-Flash on Maya](linux/hardware/HY4-FLASH-MAYA-M-2026-11-22.md) |
| Clients and gateway | [Network](linux/network/README.md), [DSH](linux/dsh/README.md) |
| Image and video | [Graphics](linux/graphics/README.md) |
| Validation scope | [Validation](VALIDATION.md) |
| Agent startup reading | [AGENTS](AGENTS.md) |
| Older measurements | [Benchmark history](linux/hardware/BENCHMARK-HISTORY.md) |
| Retired setups | [Archives](archives/README.md) |
