# Current AMD results — November 25, 2026

One row per route measured in the November 9–11 runs (routes retired since are marked; ten routes are enabled now), from the [November 9 rerun](AMD-ALL-MODELS-TOOL-AND-QUALITY-2026-11-09.md) and the [November 10–11 public-benchmark suite](PUBLIC-QUALITY-SUITE-2026-11-11.md). Every number comes from a short guarded check or the graded quality suites; none is a sustained or full-context benchmark. Older results are in the [benchmark history](BENCHMARK-HISTORY.md) and the [changelog](CHANGELOG.md). **Last updated December 1, 2026: engine update to Maya 1.1.89 and llama.cpp b12910** ([ledger](DAILY-UPDATES.md); both Maya routes pass at the same speed). November 30: engine update to Maya 1.1.86, Strata 0.2.23 and llama.cpp b12858 ([ledger](DAILY-UPDATES.md); Inkling now drafts with DFlash 2, agent-turn decode 128 against 92 tok/s with DSpark on 0.2.22). **November 26, 2026: broad ranking test on all ten routes (November 25–26), now the main quality ranking** ([report](RANK-TEST-2026-11-26.md), table [below](#broad-ranking-test-november-26)). November 25 (evening): engine update to Strata 0.2.22, Maya 1.1.81 and llama.cpp b12738 ([ledger](DAILY-UPDATES.md)). Earlier that day: **Hy4-Flash SQ-64 became the hub route `hy4-flash-sq-64-strata`** (owner decision; strict tool check in the first table, tool-use score 72.1 from its November 24 side-server run; [report](HY4-FLASH-RETRY-2026-11-24.md)). November 24 (evening): the short tool-use test ran on all nine routes then enabled and is now the quality ranking ([report](TOOLUSE-SHORT-TEST-2026-11-24.md), table [below](#short-tool-use-ranking)). Earlier that day: Kolibri 1.1 was tried, then became the hub route `kolibri-1.1-iq4_xs` (owner decision; its strict tool check is in the first table, its quick test in the last; [report](KOLIBRI-1.1-TRIAL-2026-11-24.md)). November 23: Flash-Next moved to upstream Strata 0.2.20, and `empero-qwen3.8-35b-a3b`, `nemotron-3.5-bolt-vllm`, `inkling-2-mini-q8` and the one-card `inkling-2-mini-sq-20-strata` were retired. **November 22:** the `inkling-2-mini-q8` speed columns now come from the RX 7900 XTX build of llama.cpp that the route moved to that day. November 21: `inkling-2-mini-q8` added ([report](INKLING-2-MINI-2026-11-21.md)); the other rows were not remeasured on the new llama.cpp build. November 18: the Flash-Next speed columns now come from the current engine and profile, and the November 18 memory-guard changes are noted at the end of the notes; no other row was rerun.

| Route | Engine | Tool call | Decode tok/s | Prompt read tok/s | Load s | 54-item suite | 64-item suite | Public suite (216) | Old rank (216) | Tool-use /100 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `empero-qwen3.8-35b-a3b` (retired Nov 23) | llama.cpp | passed | 173.3 | 2,893 | 47.7 | 53 | 62 | 151 | 6 | — |
| `inkling-2-mini-q8` (retired Nov 23) | llama.cpp (RDNA3 branch) | passed | 43.0 | 1,508 | 48.7 | — | — | 149# | 7 | — |
| `qwen3.8-27b-vllm` | vLLM TP2 | passed | 155.1 | 1,766 | 89.5 | 52 | 62 | 157 | 5 | 71.5 |
| `qwen3.8-27b-sglang-dflash2` | SGLang TP2 | passed | 211.2 | 1,736 | 34.4 | 52 | 62 | 163 | 4 | 74.6 |
| `nemotron-3.5-bolt-vllm` (retired Nov 23) | vLLM | passed | 40.1 | 1,963 | 219.4 | 52 | 61 | 143 | 8 | — |
| `ripple-65b-vllm` | vLLM TP2 0.34.0 since Nov 30 (figures from dev229) | passed | 28.0 | 764 | 117.6 | 53* | 63* | 134§ | 10 | 62.2 |
| `qwen3.8-flash-next-iq3_xxs` | Strata 0.2.23 since Nov 30 (figures from the RDNA3 fork‖) | passed | 86.3‖ | 740‖ | 86.8 | 51 | 62 | 169‖ | 1 | 52.9 |
| `deepseek-v4.1-flash-1017-strata-unsloth-q1` | Strata DeepSeek | passed | 5.6 (7.5–10.1†) | 111 | 140.1 | 54 | 62 | 166¶ | 3 | 64.0 |
| `deepseek-v4.1-flash-1017-maya-unsloth-q1` | Maya | passed | 6.8 (9.5–17.1†) | 35 | 72.7 | 54 | 63 | 168 | 2 | 62.2 |
| `glm-5.3-flash-maya` | Maya | passed‡ | 5.2 (17.8–22.1†) | 57 | 119.0 | 53 | 62 | 136 | 9 | 72.1 |
| `kolibri-1.1-iq4_xs` (added Nov 24) | llama.cpp (pull-request build) | passed | 80.3 | 2,466 | 82.8 | — | — | — | — | 45.6 |
| `hy4-flash-sq-64-strata` (added Nov 25) | Strata 0.2.23 `strata-hy4` (figures from 0.2.21.1) | passed | 73.2 | 613 | 34.7 | — | — | — | — | 72.1 |

How to read it:
- **Tool call:** one DSH read-tool round trip with about 6.4K prompt tokens and 25 tool definitions, under the guarded harness ([standard](AMD-ALL-MODELS-SHORT-TOOL-2026-11-07.md)).
- **Decode** is measured on that short tool-call answer (54–171 tokens). **Prompt read** is that prompt divided by time to first token, from a cold start.
- **Suites:** the 54-item suite and the harder 64-item suite from the [quant comparison](QUANT-QUALITY-COMPARISON-2026-11-08.md), through the hub at temperature 0 with thinking off.
- \* Ripple's scores are from the [November 10 rerun](FLINT-RIPPLE-BUDGET-RERUN-2026-11-10.md) with every answer budget raised to at least 4,096 tokens. It keeps reasoning with thinking off, so under the suites' 60-token short-answer limit it returned empty answers and scored 50 and 56 on November 9. Give this route about a thousand answer tokens.
- **Old rank (216):** position by public-suite score, the ranking until November 24; see [Old quality ranking](#old-quality-ranking-216-item-public-suite) for which differences are real.
- **Tool-use /100:** the short tool-use test, the ranking from November 24 to 26 and now the tool-calling ranking; see [Short tool-use ranking](#short-tool-use-ranking). The main quality ranking since November 26 is the [broad ranking test](#broad-ranking-test-november-26).
- **Public suite:** correct answers out of 216 items sampled from MMLU-Pro, MATH-500, AIME, BigCodeBench, IFEval, BFCL and MuSR ([report](PUBLIC-QUALITY-SUITE-2026-11-11.md)). The 95% interval is about ±6 points (±13 items); the top four routes are not separated.
- Ripple on vLLM 0.34.0 (November 30): strict hub check passed and gBench 6 of 6; isolated speed run 30.3 tok/s decode and 845 tok/s on a 30K prompt (616 on dev229) ([report](VLLM-034-RIPPLE-2026-11-30.md)).
- § 65 of Ripple's 216 answers were cut off by the 2,048–4,096-token limit while still reasoning.
- ¶ DeepSeek on Strata, measured November 13 on engine `13eedf552417` with its RAM store turned off (`--ssd-cache 0`): all 216 items answered, no NaN error ([report](STRATA-DEEPSEEK-NO-RAM-STORE-2026-11-12.md)). The first store-off run, on November 12 with engine `c1ff07f1a181`, scored 169; the two runs agree within run-to-run variation (155 items right in both, 11 only in the new run, 14 only in the old). With the 36 GB RAM store on, three earlier attempts stopped on NaN errors (after 4 items, after 88 with 5 errors, and after 17 when the server's kernel crashed). The tool-call figures in this row (5.6, 111, 140.1) were measured with the store on; † has the speed with it off. The suite ran at 8.7 tok/s end to end with the store off (8.6 on November 12), against 7.4 with it on.
- Upstream Strata 0.2.19 was measured against the fork on November 22 (faster prompt reading, slower code decode). The owner then asked for separate entries: `qwen3.8-flash-next-iq3_xxs-upstream` (0.2.19, both cards) and `inkling-2-mini-sq-20-strata` (0.2.19, one card); both moved to 0.2.20 on November 23, and `inkling-2-mini-sq-20-strata-2gpu` (0.2.20, both cards, 262K context, same weights and quality as the one-card entry, code decode 81–84 tok/s) was added that day. Later on November 23 the `-upstream` entry replaced the fork under the main Flash-Next name and the one-card Inkling was retired in favour of the two-card entry: [report](STRATA-0219-RESEARCH-2026-11-22.md).
- ‖ These figures are from the Strata RDNA3 fork. On November 23 the owner replaced it with upstream Strata 0.2.20 (long prompts read about twice as fast, about half the RAM, code decode about 10% slower; same weights, quality not rerun: [report](STRATA-0219-RESEARCH-2026-11-22.md)). Flash-Next ran on the Strata RDNA3 fork (`nicejunjie/Strata-rdna3` at `8b01b0c8512d`, engine 0.1.49.1) since the evening of November 17, by the owner's choice. Later that evening the owner asked for the NVIDIA server's RAM policy: no fixed expert RAM budget. The engine holds the same 21.4 GiB of experts in RAM as under the 24 GiB cap, and the file cache now serves the prompt path. With that setting: 169 of 216 on the public suite (166 with the cap; 162 items right on both, 7 only without the cap, 4 only with it, which is run-to-run variation; the top three routes are within each other's intervals), suite pace 120.0 tok/s, strict tool check first token 8.4 s and 3.5 s. The decode, prompt-read and load columns in this row are from that tool check (the table's standard test, run in the early hours of November 18 on the current engine and profile): 80 answer tokens in 0.93 s after the first token, a 6,202-token prompt read in 8.4 s from a cold start, load 86.8 s. They replace 66.3 tok/s, 710 tok/s and 69.5 s from November 9 on the previous engine. On the fixed request set through the hub: agent turn with a 12.9K-token prompt 7.7 s, long prompt (47.7K tokens) 26.3 s, prompt reading 1,738–2,304 tok/s, decode 96–164 tok/s. The rest of this note is the capped setting it replaced. On the fork with the 24 GiB cap: 166 of 216 on the public suite (158 items right on both builds, 8 only on the fork, 9 only on the previous build, which is run-to-run variation), suite pace 94.6 tok/s against 66.2, strict tool check first token 5.8 s and 5.0 s. On the fixed request set through the hub the fork decodes at 133–174 tok/s (52–74 before) and reads prompts at 1,368–1,571 tok/s (1,755–2,673 before); an agent turn with a 12.9K-token prompt takes 8.9 s (7.8 s before). ([report](STRATA-RDNA3-FORK-TEST-2026-11-17.md)). Earlier on November 17, on upstream Strata 0.2.15, the route had been given a tuned profile (automatic prompt chunks, 4-token drafts, pipelined windows, adaptive expert swaps; same build, same 12 GiB RAM budget). On the tuned profile: 167 of 216 on the public suite (158 items right both before and after, 9 only after, 6 only before, which is run-to-run variation), suite pace 66.2 tok/s against 54.3, and on the strict tool check first token in 5.1 s against 7.0 s. On a fixed set of requests the tuned profile read prompts at 1,755–2,673 tok/s through the hub against 909–932 before, and decoded at 52–99 tok/s against 50–74 ([report](STRATA-RDNA3-FORK-TEST-2026-11-17.md)). The pairwise "measurably better than" test was not rerun.
- Flash-Next on Strata was rerun on November 15 on engine `baf16363b440` (release 0.2.14, prompt reading on Strata's own kernels): 164 of 216 again, with 157 items right in both runs, 7 only in the new run and 7 only in the old; no request error and no fault. The category counts in the quality table are from this rerun. Suite pace 54.3 tok/s against 53.6 on the same items before. The speed columns in the first table were not remeasured on the new build.
- † 400-token answers through the hub on November 8 ([report](GLM-DEEPSEEK-RAM-RESERVE-TUNING-2026-11-08.md)). Strata DeepSeek measured the same way after the November 11 engine update: 4.2 for the first answer after load, then 8.0–10.2; prompt read 119–132 tok/s with one sample at 63 ([results](results/strata-dsv41-speed-2026-11-11.json)). With the RAM store off on November 12, same method: 4.2 for the first answer after load, then 10.7–12.2; prompt read 125–143 tok/s with one sample at 79; the first answer from a cold start came after 82 s, against 71 ([results](results/strata-dsv41-speed-no-ram-store-2026-11-12.json)).
- ‡ GLM ran with a 30 s watchdog heartbeat instead of 6 s (owner choice), because its expert warm-up stalls disk writes on the system drive.
- # Inkling 2 Mini, added November 21 (UD-Q8_K_XL file, both cards, 131,072 tokens of context). It reasons before every answer even at reasoning effort `none`; 45 of its 216 answers were cut off by the token limit and scored wrong, so 149 is a lower bound. It was scored alone, so it is not in the paired test, and the 54- and 64-item suites were not run. Since November 22 the route runs on a third-party llama.cpp branch tuned for this card (`GodGMN/llama.cpp` `inkling-rdna3` at `cb0e469607c1`, owner decision): decode 43.0 tok/s and prompt read 1,508 tok/s, against 25.9 and 615 on upstream. The 149 was scored on upstream; the branch scored 144 on the same items, with no difference detected (137 right on both, 12 only on upstream, 7 only on the branch), and the owner kept 149 as the route's figure. Graph capture is off on both builds: with it on, VRAM grows until the server fails ([report](INKLING-2-MINI-2026-11-21.md)).
- `kolibri-1.1-iq4_xs`, added November 24: Kolibri 1.1 IQ4_XS on both cards with 262,144 context, on llama.cpp pull request #32891 at `5f4d222898dd`, pinned for this route only. Strict tool check through the hub: 82 answer tokens in 1.01 s after the first token, a 6,351-token prompt read in 2.58 s from a cold start, load 82.8 s, at least 2.2 GB free on each card. It has not run the 54-, 64- or 216-item suites; its quick-test scores are in the last table ([report](KOLIBRI-1.1-TRIAL-2026-11-24.md)).
- `hy4-flash-sq-64-strata`, added November 25: Hy4-Flash SQ-64 on Strata 0.2.21.1 `strata-hy4` across both cards (expert parallel, experts capped at 32 GB in VRAM), 32,768 context. Strict tool check through the hub: 69 answer tokens in 0.93 s after the first token, a 6,239-token prompt read in 10.2 s from a cold start, load 34.7 s, at least 2.4 GiB free on each card. Its tool-use score is from the November 24 side-server run with the same engine and settings; it has not run the 54-, 64- or 216-item suites ([report](HY4-FLASH-RETRY-2026-11-24.md)).
- **November 18 memory-guard changes (owner decisions), no speed or quality figure affected.** Every model load is admitted on 1 GiB of available RAM instead of a per-model figure (was 28.4 GiB for Flash-Next, 52 GiB for GLM and both DeepSeek routes), and after a backend switch Maya and Strata DeepSeek wait up to 15 s for the cards to report the stopped model's VRAM as free. One short request per affected route through the hub, load plus answer, not a benchmark: Flash-Next 65 s, DeepSeek Q1 on Maya 225 s, GLM on Maya 165 s, DeepSeek Q1 on Strata 84 s. Switching straight between loaded models was then verified the same way: Flash-Next 98 s, to DeepSeek Q1 on Maya 77 s, back to Flash-Next 148 s ([guard policy](RESOURCE-GUARDS-2026-11-03.md), [results](results/ram-floor-load-check-2026-11-18.json)).
- Machine-readable results: [results/AMD-ALL-MODELS-TOOL-AND-QUALITY-2026-11-09.json](results/AMD-ALL-MODELS-TOOL-AND-QUALITY-2026-11-09.json), [results/public-quality-suite-2026-11-11.json](results/public-quality-suite-2026-11-11.json).

## Broad ranking test (November 26)

**The main quality ranking since November 26** (owner: "Yes, make it main"; it replaces the short tool-use test, which stays below as the tool-calling ranking). Owner request, November 25–26: a broad mix in 15 minutes for smaller models and 30 for large ones. The [rank tier](quant-eval/rank/README.md): a 30-item core from the public suite, then up to 144 items while the next one fits. All ten routes ran it on November 25–26 ([report](RANK-TEST-2026-11-26.md)). Ranked on the first 45 items, which every route reached; a shared letter means not separated (exact McNemar, Holm, 5%).

| Rank | Route | Correct /45 | Format-tolerant /45 | Group | Core /30 | Items answered | Minutes |
|---:|---|---:|---:|---|---:|---:|---:|
| 1 | `qwen3.8-flash-next-iq3_xxs` | 37 | 37 | A B | 24 | 137 | 14.8 |
| 2 | `qwen3.8-27b-sglang-dflash2` | 36 | 36 | A | 26 | 134 | 14.8 |
| 3 | `deepseek-v4.1-flash-1017-maya-unsloth-q1` | 35 | 35 | A C | 24 | 51 | 30.0 |
| 4 | `kolibri-1.1-iq4_xs` | 34 | 34 | A B C D | 23 | 144 | 13.0 |
| 4 | `qwen3.8-27b-vllm` | 34 | 34 | A B C D | 25 | 123 | 15.0 |
| 6 | `deepseek-v4.1-flash-1017-strata-unsloth-q1` | 33 | 34 | A B C D | 23 | 50 | 30.0 |
| 7 | `ripple-65b-vllm` | 29 | 29 | A B C D | 21 | 47 | 29.4 |
| 8 | `hy4-flash-sq-64-strata` | 28 | 29 | A B C D | 18 | 144 | 16.4 |
| 9 | `inkling-2-mini-sq-20-strata-2gpu` | 23 | 27 | C D | 16 | 144 | 13.9 |
| 10 | `glm-5.3-flash-maya` | 22 | 22 | B D | 16 | 111 | 30.0 |

- On 45 items the 95% interval is about ±12 points; most of the order is not resolved. On the 30-item core no pair is separated.
- Among the seven routes that reached 105 items, Flash-Next (89) is separated from Hy4-Flash, Kolibri, GLM and Inkling, and SGLang (80) from Inkling.
- Format-tolerant: the answers the frozen grader could not read, re-graded after removing bold marks and splitting run-together answer markers (Inkling on Strata). Official scores use the frozen grader. With it, Flash-Next and SGLang are no longer separated from Inkling at 45 items.

## Short tool-use ranking

The quality ranking from November 24 to 26 (owner: "Use the short tool-use test as the ranking", "Rebuild it on AMD"); since November 26 the tool-calling ranking beside the broad test above. The NVIDIA server's method, rebuilt from BFCL v4 with seed 20261122: 40 single-turn tool-call items (parallel calls 15, irrelevance 15, simple 10) and 9 multi-turn episodes, through the hub, temperature 0.6. Score = 50 x single-turn correct / 40 + 50 x episodes passed / 9. The larger models also ran 6 extra episodes (15-episode score in brackets). Every route covered all 49 scored items with no timeout. [Report](TOOLUSE-SHORT-TEST-2026-11-24.md) · [results JSON](results/tooluse-short-2026-11-24.json) · [test code](quant-eval/tooluse/README.md)

| Rank | Route | Engine at the run | Score /100 | Single-turn /40 | Episodes /9 | Load s | Items min |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `qwen3.8-27b-sglang-dflash2` | SGLang TP2 | 74.6 | 33 | 6 | 80 | 3.2 |
| 2 | `glm-5.3-flash-maya` | Maya 1.1.73 | 72.1 (68.8) | 31 | 6 | 151 | 35.2 |
| 2 | `hy4-flash-sq-64-strata` | Strata 0.2.21.1 `strata-hy4`, side server‡‡ | 72.1 (62.1) | 31 | 6 | under 60 | 47 |
| 4 | `qwen3.8-27b-vllm` | vLLM TP2 | 71.5 | 35 | 5 | 45 | 3.5 |
| 5 | `deepseek-v4.1-flash-1017-strata-unsloth-q1` | Strata DeepSeek `13eedf552417` | 64.0 (52.9†) | 29 | 5 | 72 | 56.0 |
| 6 | `deepseek-v4.1-flash-1017-maya-unsloth-q1` | Maya 1.1.73 | 62.2 (56.7†) | 32 | 4 | 70 | 56.0 |
| 6 | `ripple-65b-vllm` | vLLM TP2 | 62.2 (56.7) | 32 | 4 | 121 | 35.3 |
| 8 | `inkling-2-mini-sq-20-strata-2gpu` | Strata 0.2.20 `strata-inkling` | 60.4 | 35 | 3 | 58 | 10.0 |
| 9 | `qwen3.8-flash-next-iq3_xxs` | Strata 0.2.20 | 52.9 | 29 | 3 | 149 | 9.1 |
| 10 | `kolibri-1.1-iq4_xs` | llama.cpp PR 32891 | 45.6 | 32 | 1 | 85 | 2.7 |

- One episode moves the score by 5.6 points, one single-turn item by 1.25; routes a few points apart are not separated (no significance test was run).
- † The 56-minute item budget ended before the last extra episodes (DeepSeek on Strata ran 11 of 15, on Maya 13 of 15); unrun episodes count as not passed in the bracket. The ranking score is complete.
- The items were drawn by the NVIDIA rule but need not match the NVIDIA server's frozen list; compare ranks within one machine.
- ‡‡ Hy4-Flash ran through a Strata 0.2.21.1 side server on November 24 (55 items, 7 of 15 episodes in the large group), before it became the route `hy4-flash-sq-64-strata` on November 25 with the same engine and settings; the other routes ran through the hub ([report](HY4-FLASH-RETRY-2026-11-24.md)).

## Old quality ranking (216-item public suite)

The ranking until November 24, kept as reference.

Ranked by correct answers on the 216-item public suite, the only quality test here that spreads the routes out. The 54- and 64-item suites do not rank them: the nine routes scored on them all got 51–54 and 61–63, and they are retired from routine use.

| Rank | Route | Correct / 216 | Score | 95% interval | Cut off | Code /20 | Instructions /32 | Knowledge /60 | Math /40 | Reasoning /32 | Tools /32 | Measurably better than |
|---:|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | `qwen3.8-flash-next-iq3_xxs` | 169 | 78.2% | 72.3–83.2% | 17 | 12 | 30 | 48 | 33 | 23 | 23 | not retested |
| 2 | `deepseek-v4.1-flash-1017-maya-unsloth-q1` | 168 | 77.8% | 71.8–82.8% | 13 | 12 | 28 | 51 | 29 | 22 | 26 | Nemotron, GLM, Ripple |
| 3 | `deepseek-v4.1-flash-1017-strata-unsloth-q1` | 166 | 76.9% | 70.8–82.0% | 12 | 11 | 27 | 52 | 31 | 19 | 26 | not tested |
| 4 | `qwen3.8-27b-sglang-dflash2` | 163 | 75.5% | 69.3–80.7% | 21 | 8 | 31 | 47 | 32 | 18 | 27 | Ripple |
| 5 | `qwen3.8-27b-vllm` | 157 | 72.7% | 66.4–78.2% | 26 | 10 | 28 | 45 | 31 | 19 | 24 | Ripple |
| 6 | `empero-qwen3.8-35b-a3b` (retired Nov 23) | 151 | 69.9% | 63.5–75.6% | 12 | 11 | 25 | 47 | 24 | 16 | 28 | — |
| 7 | `inkling-2-mini-q8` (retired Nov 23) | 149 | 69.0% | 62.5–74.8% | 45 | 8 | 26 | 41 | 33 | 19 | 22 | not tested |
| 8 | `nemotron-3.5-bolt-vllm` (retired Nov 23) | 143 | 66.2% | 59.7–72.2% | 13 | 7 | 23 | 46 | 30 | 15 | 22 | — |
| 9 | `glm-5.3-flash-maya` | 136 | 63.0% | 56.3–69.1% | 0 | 10 | 25 | 43 | 11 | 21 | 26 | — |
| 10 | `ripple-65b-vllm` | 134 | 62.0% | 55.4–68.2% | 65 | 5 | 17 | 42 | 32 | 14 | 24 | — |

- **Ranks 1–5 are a tie.** No difference among DeepSeek on Strata, DeepSeek on Maya, Flash-Next and the two Qwen3.8-27B routes is statistically detected. The same holds among ranks 6–9.
- **Measurably better than** lists the routes a route beats on the paired test (exact McNemar, Holm-corrected over the 55 pairs of the eleven routes scored on November 11, before three were removed). An empty cell means the suite cannot tell the route from any route below it.
- **Cut off** counts answers that hit the 2,048–4,096-token limit and were scored wrong. Ripple (65) is held down by this; its rank is a lower bound.
- DeepSeek on Strata uses the same weights as DeepSeek on Maya and scores the same: 166 against 168, with 160 items right on both, 6 only on Strata and 8 only on Maya (169 against 168 in the November 12 run). It was scored on November 13, after the other routes, so it is not in the paired test behind the last column.
- **Removed November 11 (owner request):** `ornith-1.5-122b` (146, rank 6 of 11), `sage-a1.5` (142, rank 8) and `flint-40b-a2.5b` (121, rank 11). Ranks here are renumbered among the remaining routes; the removed routes' results stay in the report.
- One attempt per item, temperature 0, thinking off. Details and per-pair numbers: [report](PUBLIC-QUALITY-SUITE-2026-11-11.md).
Not measured yet: a sustained, matched benchmark across all 9 enabled routes, thinking mode, and full-context quality.

## Quick quality test (new models, from November 22)

| Model | State | Harness tasks, core (12) | Harness extra (8) | Function calls (16) | General (10) | Decode tok/s | Minutes |
|---|---|---:|---:|---:|---:|---:|---:|
| Hy4-Flash SQ-64 on Strata 0.2.18 | trial on a side install (one card); the same weights became the hub route `hy4-flash-sq-64-strata` on November 25 | 12 | 8 | 9 | 5 | 26–30 | 11 |
| `inkling-2-mini-sq-20-strata` (Inkling 2 Mini SQ-20 on Strata 0.2.19, one card) | hub route November 23, retired the same day for `inkling-2-mini-sq-20-strata-2gpu` (same weights) | 12 | 8 | 11 | 4 | 86–90 | 11 |
| Hy4-Flash Maya-M on Maya 1.1.73, both cards | trial on a side copy, not a hub route | 11 | 8 | 9 | 6 | 13–32 (median 26.5) | 11 |
| Kolibri 1.1 IQ4_XS on a llama.cpp pull-request build, both cards | hub route `kolibri-1.1-iq4_xs` since November 24 (tested as a trial with the same build and settings); block G 14 of 14 | 8 | 7 | 12 | 7 | 77 short, 52 at 21K, 12 at 238K tokens | 3 |

The function-call and general columns use 26 items shared with the 216-item suite. Rescored from saved answers, without rerunning, the existing routes get 8–14 and 3–10 on them (Flash-Next 9 and 7, DeepSeek on Maya 12 and 10, GLM 12 and 4, Inkling 10 and 4). Twenty-six items do not rank models. [Hy4-Flash on Strata](HY4-FLASH-SQ64-2026-11-22.md) · [Hy4-Flash on Maya](HY4-FLASH-MAYA-M-2026-11-22.md) · [Kolibri 1.1](KOLIBRI-1.1-TRIAL-2026-11-24.md) · [How the test works](quant-eval/quick/README.md)

**From November 22 (owner):** routes already in this table are not rerun. A new model or new weight file gets the [quick quality test](quant-eval/quick/README.md) once: gBench's Golden Set serving check first (added November 23), then harness tool tasks, 15 minutes for a fast model and 60 for a slow one. Its scores will be shown in their own columns; they are not comparable with the 216-item column above except through the 60 items both share.
