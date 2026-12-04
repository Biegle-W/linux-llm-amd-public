# Qwen4-35B-A3B (`qwen4-35b-strata`): quality tests on AMD, December 4, 2026

Owner, 12:06 UTC: "run quality test for qwen 4 on both server, and add it to ranking". The three quality tests ran on AMD through the hub (`127.0.0.1:30100`), one after another, under the shared API name `qwen4-35b-strata`. The route is the one added this morning: Strata PR #7774 HIP build, UD-IQ4_XS, one card, every expert in VRAM, and the 10.7 GiB n-gram table mlocked in RAM. It counts as large in both rankings because that table is in RAM. Before the run there was no GPU-LOCK, no other benchmark, no build and no game, and the hub was idle. Another session was checksumming model files read-only at low priority at the same time; loads took 25 s (tool use) and 17 s (gBench), against 15-17 s in the validation checks.

## Rank tier (main quality ranking)

Shared rank tier (the frozen 144 items, then still `hardware/quant-eval/rank`; [shared](../benchmarks/shared/rank/README.md) since the same afternoon), large class (30 minutes), temperature 0, thinking off. Qwen4 is not in the frozen speed file, so the runner got a speed file for this route alone ([speeds-qwen4-35b-strata.json](quant-eval/rank/speeds-qwen4-35b-strata.json): the rates from the strict check, neutral overhead and verbosity; the runner rescales to the observed pace).

**All 144 items in 10.3 minutes** (0 errors, 1 capped answer, 2 the frozen grader could not read). Correct: **23 of the 30-item core, 31 of 45, 99 of 144.** The format-tolerant re-grade recovers nothing.

Ranked together with the November 25-26 runs of the other ten routes ([results](results/rank-test-2026-12-04/ranking.md), [runs](results/rank-test-2026-12-04/runs.json)). The ten earlier runs were on the November 25 engines. Adding an eleventh route makes the Holm family 55 pairs instead of 45, so two of the four pairs separated on November 26 no longer are (DeepSeek on Maya over GLM, SGLang over Inkling). The remaining two are Flash-Next over Inkling and SGLang over GLM.

| Rank (45 items) | Route | Correct /45 | Group | Core /30 | Items answered | Minutes |
|---:|---|---:|---|---:|---:|---:|
| 1 | `qwen3.8-flash-next-iq3_xxs` | 37 | A B | 24 | 137 | 14.8 |
| 2 | `qwen3.8-27b-sglang-dflash2` | 36 | A C | 26 | 134 | 14.8 |
| 3 | `deepseek-v4.1-flash-1017-maya-unsloth-q1` | 35 | A B C D | 24 | 51 | 30.0 |
| 4 | `kolibri-1.1-iq4_xs` | 34 | A B C D | 23 | 144 | 13.0 |
| 4 | `qwen3.8-27b-vllm` | 34 | A B C D | 25 | 123 | 15.0 |
| 6 | `deepseek-v4.1-flash-1017-strata-unsloth-q1` | 33 | A B C D | 23 | 50 | 30.0 |
| **7** | **`qwen4-35b-strata`** | **31** | **A B C D** | **23** | **144** | **10.3** |
| 8 | `ripple-65b-vllm` | 29 | A B C D | 21 | 47 | 29.4 |
| 9 | `hy4-flash-sq-64-strata` | 28 | A B C D | 18 | 144 | 16.4 |
| 10 | `inkling-2-mini-sq-20-strata-2gpu` | 23 | C D | 16 | 144 | 13.9 |
| 11 | `glm-5.3-flash-maya` | 22 | B D | 16 | 111 | 30.0 |

By category on the first 45 items: code 5/6, instructions 3/7, knowledge 10/11, math 7/7, reasoning 1/6, tools 5/8. On the longer checkpoints it is fourth of eight at 105 items (73, after Flash-Next 89, SGLang 80 and vLLM 77) and first of the four routes that answered all 144 (99, Kolibri 96, Hy4-Flash 91, Inkling 73); format-tolerant: Kolibri 101, Hy4-Flash 100.

## Short tool-use test (tool-calling ranking)

`fast_chain.sh` on the shared 55 items (BFCL v4, seed 20261122, temperature 0.6, top-p 0.95, 2,048 tokens, thinking as served, one request at a time), large group.

| Score (49 items) | Single turn /40 | Episodes /9 | 15-episode score | Parallel | Irrelevance | Simple | Load | Items |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **54.9** | 35 | 2 | 63.8 (6/15) | 12/15 | 14/15 | 9/10 | 25 s | 7.8 min |

Full coverage, no timeouts. Episodes by kind (of 5 each): base 3, missing parameter 2, missing function 1. **Fourth of the five routes run on the shared items** so far (SGLang 77.1, vLLM 66.5, Inkling 64.7, Qwen4 54.9, Kolibri 44.3; [results](results/tooluse-short-shared-2026-12.json)). The NVIDIA server's run of the same route the same morning scored 56.2 (29/40, 4/9).

## gBench template and tool cases

`run_golden.py --engine-check`, slow class: **6 of 6 passed**, both chat-template pairs healthy; warm-up 17 s, 7 s of cases. Tokenizer: the revision NVIDIA pins (`849378c8db0d`), copied from NVIDIA into `hardware/generated/gbench-tokenizers/` (not committed), with the Hugging Face-format files from that revision's `tokenizer-compat/` folder. The repository root holds a custom tiktoken tokenizer.

Afterwards: hub idle with no backend, both cards at 140 / 73 MiB, no GPU-LOCK.
