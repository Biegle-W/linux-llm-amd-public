# Model trials and retired configurations

[Active benchmarks](README.md) · [Dated reports](linux/hardware/CHANGELOG.md) · [Retirement log](docs/WEBSITE-SUMMARY.md#3-retired-or-removed-routes)

These tables preserve earlier experiments. Check the dated reports for engine versions and timing methods.

## Trials (not hub routes)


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

## Retired models

| Name | Retired | Weights |
|---|---|---|
| DeepSeek 1017 Maya and Strata | December 14 | Disabled. The 1017 GGUF set was removed December 17 |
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
