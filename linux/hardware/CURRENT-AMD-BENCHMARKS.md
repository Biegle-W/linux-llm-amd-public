# Current AMD results — December 19, 2026

[H3 at 768p](../graphics/H3-768P-2026-12-18.md) · ComfyUI now limits activation memory for two-GPU H3 video. All seven saved workflows passed. The 15 s production candidate took 50 min 01 s from submission. Earlier cold launches took 49 min 29 s for isolated ComfyUI and 52 min 44 s for Tela.

[Dual GPU comparison](../graphics/TELA-TP2-2026-12-18.md) · Tela took 139.3 s and ComfyUI 142.4 s from launch to file for one 39-frame H3 clip. Tela needed BF16 transfers with graphs disabled. ComfyUI remains the default.

[Tela ROCm for MiniMax H3](../graphics/TELA-ROCM-2026-12-18.md) is available separately. ComfyUI results and defaults are unchanged.

[Guard audit](GUARD-AUDIT-2026-12-17.md) · The December 12 vLLM client timing has unknown cache reuse.

[Radiance 2.10.1 host-fence and GLM thermal fixes](RADIANCE-GLM-FIXES-2026-12-18.md) passed strict hub checks on IQ4R-V4, IQ8R and GLM, cleared both Radiance latches after a 36-stream isolated IQ8R replay (128K prose 83.7 / Python 176.3 tok/s), and reduced GLM peak CPU temperature from 97 °C to 88 °C.

[Production measurements](AMD-RUN-2026-12-12.md) cover 96 full streams. At the 128K tier, prose/Python client decode in tokens/s was Strata TP2 260.0/437.6, Radiance IQ4R-V4 121.1/273.0, Radiance IQ8R 61.8/142.0.

[Strata and Maya endurance](STRATA-MAYA-SUSTAINED-2026-12-17.md) · Qwen4 Strata completed 84 streams (128K median prose 254.3 / Python 422.0 tok/s). All six Strata and Maya routes finished, and [December 18 fixes](RADIANCE-GLM-FIXES-2026-12-18.md) resolved the IQ8R stall and GLM 97 °C CPU peak. These are separate from the short checks below.

[December 19 validation](ENGINE-UPDATE-2026-12-19.md) · Twelve routes are enabled ([Maya 1214](MAYA-1214-128K-2026-12-14.md); [Mistral 5 Nano and Muse Glimmer 1.5](GLIMMER-NANO-PRODUCTION-2026-12-19.md) since December 19). Routes retired since November 9 are marked below (`kolibri-1.1-iq4_xs` and `ripple-65b-vllm` were retired on December 5). Speed figures in the first table come from the standard short tool-call check (latest check since each route's current engine was installed; none is a sustained or full-context benchmark). **Main quality ranking:** the broad [rank tier](#broad-ranking-test-november-26) (shared with NVIDIA since December 4). **Tool-calling ranking:** the [short tool-use test](#short-tool-use-ranking) on the shared 55-item list, measured on December 2–17 ([results JSON](results/tooluse-short-shared-2026-12.json)). The December 12 additions were the two [Radiance TP2 routes](RADIANCE-PRODUCTION-2026-12-12.md). [December 15 maintenance](ENGINE-UPDATE-2026-12-15.md) updated llama.cpp 1a7536af0de9, Qwen4 Strata-rdna3 30f2e5f, Strata 0.2.32 and ComfyUI 0.49.0. [Maya 1.2.19](MAYA-1-2-19-2026-12-15.md) subsequently passed both routes. Older history lives in the [benchmark history](BENCHMARK-HISTORY.md) and [changelog](CHANGELOG.md).

[Reader comparison](../../README.md#benchmark-results) · [Measurement guide](../../docs/BENCHMARKS.md). SGLang retains the November 9 timing. For vLLM see the [December 12 client measurement](../../docs/WEBSITE-SUMMARY.md#2-speed-standard-short-tool-call-check).

| Route | Engine | Tool call | Decode tok/s | Prompt read tok/s | Load s | 54-item suite | 64-item suite | Public suite (216) | Old rank (216) | Shared tool-use /100 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `qwen3.8-27b-sglang-dflash2` | SGLang TP2 | passed | 208.5 | 1,736 | 34.4 | 52 | 62 | 163 | 4 | 77.1 |
| `qwen3.8-27b-vllm` | vLLM TP2 | passed | 193.1 | 1,721.1 | — | 52 | 62 | 157 | 5 | 66.5 |
| `qwen3.8-flash-next-iq3_xxs` | Strata 0.2.34 (Dec 19) | passed | 197.2 | 1,408.9 | 142.1 | 51 | 62 | 169‖ | 1 | 66.5 |
| `inkling-2-mini-sq-20-strata-2gpu` | Strata 0.2.34 `strata-inkling` (DFlash 2) | passed | 157.9 | 2,210.6 | 44.1 | — | — | — | — | 64.7 |
| `hy4-flash-sq-64-strata` | Strata 0.2.34 `strata-hy4` (Dec 19) | passed | 91.5 | 561.9 | 49.1 | — | — | — | — | 54.2 |
| `qwen4-35b-radiance-iq4r` | Radiance 2.10.1 TP2 host-fence | passed | 353.5 | 6,418.5 | 57.0 | — | — | — | — | 59.2 |
| `qwen4-35b-radiance-iq8r` | Radiance 2.10.1 TP2 host-fence | passed | 180.2 | 3,833.0 | 92.1 | — | — | — | — | 66.0 |
| `qwen4-35b-strata` | Strata-rdna3 TP2 ec46280 | passed | 216.4¶ | 4,214.6¶ | 22.8¶ | — | — | — | — | 67.2 |
| `deepseek-v4.1-flash-1214-maya-atomic-iq1_m` | Maya 1.2.30 (Dec 19) | passed | 21.0 | 116.0 | 67.1 | — | — | — | — | 64.0 |
| `glm-5.3-flash-maya` | Maya 1.2.30 (`PREFILL_CPU=0`, Dec 19) | passed | 14.9 | 340.4 | 186.2 | 53 | 62 | 136 | 9 | 53.6 |
| `mistral-5-nano-maya` | Maya 1.2.31 `maya-nemochonk` (Dec 19) | passed | 92.5 | 1,981.9 | 107.1 | — | — | — | — | 54.9 |
| `muse-glimmer-1.5-llamacpp` | llama.cpp HIP 76559a2 + DFlash (Dec 19, preloaded repeat) | passed | 228.4 | 1,455.2 | 8.3 | — | — | — | — | 55.4 |
| `empero-qwen3.8-35b-a3b` (retired Nov 23) | llama.cpp | passed | 173.3 | 2,893 | 47.7 | 53 | 62 | 151 | 6 | — |
| `inkling-2-mini-q8` (retired Nov 23) | llama.cpp (RDNA3 branch) | passed | 43.0 | 1,508 | 48.7 | — | — | 149# | 7 | — |
| `nemotron-3.5-bolt-vllm` (retired Nov 23) | vLLM | passed | 40.1 | 1,963 | 219.4 | 52 | 61 | 143 | 8 | — |
| `ripple-65b-vllm` (retired Dec 5) | vLLM TP2 0.34.0 | passed | 28.0 | 764 | 117.6 | 53* | 63* | 134§ | 10 | — |
| `kolibri-1.1-iq4_xs` (retired Dec 5) | llama.cpp (PR #32891) | passed | 80.3 | 2,466 | 82.8 | — | — | — | — | 44.3 |

Maya 1.2.30, Strata 0.2.34 and Qwen4 use the [shared client clock](QWEN4-TP2-PRODUCTION-2026-12-12.md) with 5.4–7K uncached prompt tokens. Client decode on short, buffered tool calls is sensitive to chunk timing. ¶ Qwen4 Strata uses the December 17 hub check; the December 19 reading was a [harness timing artifact](QWEN4-TIMING-2026-12-19.md).

How to read it:
- **Tool call:** one DSH read-tool round trip with about 5.4–7.9K prompt tokens and 25 tool definitions, under the guarded harness ([standard](AMD-ALL-MODELS-SHORT-TOOL-2026-11-07.md)).
- **Decode** is measured on that short tool-call answer (23–171 tokens). **Prompt read** is that prompt divided by time to first token, from a cold start.
- **Suites:** the 54-item suite and the harder 64-item suite from the [quant comparison](QUANT-QUALITY-COMPARISON-2026-11-08.md), through the hub at temperature 0 with thinking off.
- \* Ripple's scores are from the [November 10 rerun](FLINT-RIPPLE-BUDGET-RERUN-2026-11-10.md) with every answer budget raised to at least 4,096 tokens. It keeps reasoning with thinking off, so under the suites' 60-token short-answer limit it returned empty answers and scored 50 and 56 on November 9. Give this route about a thousand answer tokens.
- **Old rank (216):** position by public-suite score, the ranking until November 24; see [Old quality ranking](#old-quality-ranking-216-item-public-suite) for which differences are real.
- **Tool-use /100:** the short tool-use test, the ranking from November 24 to 26 and now the tool-calling ranking; see [Short tool-use ranking](#short-tool-use-ranking). The main quality ranking since November 26 is the [broad ranking test](#broad-ranking-test-november-26).
- **Public suite:** correct answers out of 216 items sampled from MMLU-Pro, MATH-500, AIME, BigCodeBench, IFEval, BFCL and MuSR ([report](PUBLIC-QUALITY-SUITE-2026-11-11.md)). The 95% interval is about ±6 points (±13 items); the top four routes are not separated.
- Ripple on vLLM 0.34.0 (November 30): strict hub check passed and gBench 6 of 6; isolated speed run 30.3 tok/s decode and 845 tok/s on a 30K prompt (616 on dev229) ([report](VLLM-034-RIPPLE-2026-11-30.md)).
- § 65 of Ripple's 216 answers were cut off by the 2,048–4,096-token limit while still reasoning.
- Historical measurement. DeepSeek on Strata, measured November 13 on engine `13eedf552417` with its RAM store turned off (`--ssd-cache 0`): all 216 items answered, no NaN error ([report](STRATA-DEEPSEEK-NO-RAM-STORE-2026-11-12.md)). The first store-off run, on November 12 with engine `c1ff07f1a181`, scored 169; the two runs agree within run-to-run variation (155 items right in both, 11 only in the new run, 14 only in the old). With the 36 GB RAM store on, three earlier attempts stopped on NaN errors (after 4 items, after 88 with 5 errors, and after 17 when the server's kernel crashed). The tool-call figures in this row (5.6, 111, 140.1) were measured with the store on; † has the speed with it off. The suite ran at 8.7 tok/s end to end with the store off (8.6 on November 12), against 7.4 with it on.
- Upstream Strata 0.2.19 was measured against the fork on November 22 (faster prompt reading, slower code decode). The owner then asked for separate entries: `qwen3.8-flash-next-iq3_xxs-upstream` (0.2.19, both cards) and `inkling-2-mini-sq-20-strata` (0.2.19, one card); both moved to 0.2.20 on November 23, and `inkling-2-mini-sq-20-strata-2gpu` (0.2.20, both cards, 262K context, same weights and quality as the one-card entry, code decode 81–84 tok/s) was added that day. Later on November 23 the `-upstream` entry replaced the fork under the main Flash-Next name and the one-card Inkling was retired in favour of the two-card entry: [report](STRATA-0219-RESEARCH-2026-11-22.md).
- Historical Flash-Next results used the Strata RDNA3 fork. On November 23 the owner replaced it with upstream Strata 0.2.20 (long prompts read about twice as fast, about half the RAM, code decode about 10% slower; same weights, quality not rerun: [report](STRATA-0219-RESEARCH-2026-11-22.md)). Flash-Next ran on the Strata RDNA3 fork (`nicejunjie/Strata-rdna3` at `8b01b0c8512d`, engine 0.1.49.1) since the evening of November 17, by the owner's choice. Later that evening the owner asked for the NVIDIA server's RAM policy: no fixed expert RAM budget. The engine holds the same 21.4 GiB of experts in RAM as under the 24 GiB cap, and the file cache now serves the prompt path. With that setting: 169 of 216 on the public suite (166 with the cap; 162 items right on both, 7 only without the cap, 4 only with it, which is run-to-run variation; the top three routes are within each other's intervals), suite pace 120.0 tok/s, strict tool check first token 8.4 s and 3.5 s. The decode, prompt-read and load columns in this row are from that tool check (the table's standard test, run in the early hours of November 18 on the current engine and profile): 80 answer tokens in 0.93 s after the first token, a 6,202-token prompt read in 8.4 s from a cold start, load 86.8 s. They replace 66.3 tok/s, 710 tok/s and 69.5 s from November 9 on the previous engine. On the fixed request set through the hub: agent turn with a 12.9K-token prompt 7.7 s, long prompt (47.7K tokens) 26.3 s, prompt reading 1,738–2,304 tok/s, decode 96–164 tok/s. The rest of this note is the capped setting it replaced. On the fork with the 24 GiB cap: 166 of 216 on the public suite (158 items right on both builds, 8 only on the fork, 9 only on the previous build, which is run-to-run variation), suite pace 94.6 tok/s against 66.2, strict tool check first token 5.8 s and 5.0 s. On the fixed request set through the hub the fork decodes at 133–174 tok/s (52–74 before) and reads prompts at 1,368–1,571 tok/s (1,755–2,673 before); an agent turn with a 12.9K-token prompt takes 8.9 s (7.8 s before). ([report](STRATA-RDNA3-FORK-TEST-2026-11-17.md)). Earlier on November 17, on upstream Strata 0.2.15, the route had been given a tuned profile (automatic prompt chunks, 4-token drafts, pipelined windows, adaptive expert swaps; same build, same 12 GiB RAM budget). On the tuned profile: 167 of 216 on the public suite (158 items right both before and after, 9 only after, 6 only before, which is run-to-run variation), suite pace 66.2 tok/s against 54.3, and on the strict tool check first token in 5.1 s against 7.0 s. On a fixed set of requests the tuned profile read prompts at 1,755–2,673 tok/s through the hub against 909–932 before, and decoded at 52–99 tok/s against 50–74 ([report](STRATA-RDNA3-FORK-TEST-2026-11-17.md)). The pairwise "measurably better than" test was not rerun.
- Flash-Next on Strata was rerun on November 15 on engine `baf16363b440` (release 0.2.14, prompt reading on Strata's own kernels): 164 of 216 again, with 157 items right in both runs, 7 only in the new run and 7 only in the old; no request error and no fault. The category counts in the quality table are from this rerun. Suite pace 54.3 tok/s against 53.6 on the same items before. The speed columns in the first table were not remeasured on the new build.
- Historical measurement. 400-token answers through the hub on November 8 ([report](GLM-DEEPSEEK-RAM-RESERVE-TUNING-2026-11-08.md)). Strata DeepSeek measured the same way after the November 11 engine update: 4.2 for the first answer after load, then 8.0–10.2; prompt read 119–132 tok/s with one sample at 63 ([results](results/strata-dsv41-speed-2026-11-11.json)). With the RAM store off on November 12, same method: 4.2 for the first answer after load, then 10.7–12.2; prompt read 125–143 tok/s with one sample at 79; the first answer from a cold start came after 82 s, against 71 ([results](results/strata-dsv41-speed-no-ram-store-2026-11-12.json)).
- Historical measurement. GLM ran with a 30 s watchdog heartbeat instead of 6 s (owner choice), because its expert warm-up stalls disk writes on the system drive.
- # Inkling 2 Mini, added November 21 (UD-Q8_K_XL file, both cards, 131,072 tokens of context). It reasons before every answer even at reasoning effort `none`; 45 of its 216 answers were cut off by the token limit and scored wrong, so 149 is a lower bound. It was scored alone, so it is not in the paired test, and the 54- and 64-item suites were not run. Since November 22 the route runs on a third-party llama.cpp branch tuned for this card (`GodGMN/llama.cpp` `inkling-rdna3` at `cb0e469607c1`, owner decision): decode 43.0 tok/s and prompt read 1,508 tok/s, against 25.9 and 615 on upstream. The 149 was scored on upstream; the branch scored 144 on the same items, with no difference detected (137 right on both, 12 only on upstream, 7 only on the branch), and the owner kept 149 as the route's figure. Graph capture is off on both builds: with it on, VRAM grows until the server fails ([report](INKLING-2-MINI-2026-11-21.md)).
- `kolibri-1.1-iq4_xs`, added November 24: Kolibri 1.1 IQ4_XS on both cards with 262,144 context, on llama.cpp pull request #32891 at `5f4d222898dd`, pinned for this route only. Strict tool check through the hub: 82 answer tokens in 1.01 s after the first token, a 6,351-token prompt read in 2.58 s from a cold start, load 82.8 s, at least 2.2 GB free on each card. It has not run the 54-, 64- or 216-item suites; its quick-test scores are in the last table ([report](KOLIBRI-1.1-TRIAL-2026-11-24.md)).
- `hy4-flash-sq-64-strata`, added November 25: Hy4-Flash SQ-64 on Strata 0.2.21.1 `strata-hy4` across both cards (expert parallel, experts capped at 32 GB in VRAM), 32,768 context. Strict tool check through the hub: 69 answer tokens in 0.93 s after the first token, a 6,239-token prompt read in 10.2 s from a cold start, load 34.7 s, at least 2.4 GiB free on each card. Its tool-use score is from the November 24 side-server run with the same engine and settings; it has not run the 54-, 64- or 216-item suites ([report](HY4-FLASH-RETRY-2026-11-24.md)).
- **November 18 memory-guard changes (owner decisions), no speed or quality figure affected.** Every model load is admitted on 1 GiB of available RAM instead of a per-model figure (was 28.4 GiB for Flash-Next, 52 GiB for GLM and both DeepSeek routes), and after a backend switch Maya and Strata DeepSeek wait up to 15 s for the cards to report the stopped model's VRAM as free. One short request per affected route through the hub, load plus answer, not a benchmark: Flash-Next 65 s, DeepSeek Q1 on Maya 225 s, GLM on Maya 165 s, DeepSeek Q1 on Strata 84 s. Switching straight between loaded models was then verified the same way: Flash-Next 98 s, to DeepSeek Q1 on Maya 77 s, back to Flash-Next 148 s ([guard policy](RESOURCE-GUARDS-2026-11-03.md), [results](results/ram-floor-load-check-2026-11-18.json)).
- Machine-readable results: [results/AMD-ALL-MODELS-TOOL-AND-QUALITY-2026-11-09.json](results/AMD-ALL-MODELS-TOOL-AND-QUALITY-2026-11-09.json), [results/public-quality-suite-2026-11-11.json](results/public-quality-suite-2026-11-11.json).

## DeepSeek 1214 production and trials

[Maya cache and GLM tuning](MAYA-CACHE-2026-12-15.md) compares eleven isolated checks and both GLM hub checks.

[Hub validation and rankings](MAYA-1214-128K-2026-12-14.md) · Maya 1214 now serves 131,072 tokens. It tied for fourth at 32/45 in the broad ranking and scored 64.0/100 in tool use (rank 7 of 10). Both 1017 routes remain retired.

[DeepSeek V4.1 Flash 1214 IQ1_M](DEEPSEEK-1214-IQ1M-2026-12-14.md) · Maya and frozen Strata passed isolated dual-GPU read-tool validation at 8K. llama.cpp loaded with lazy Engram reads but timed out before the first token. No route was added. The short first-step decode samples were 17.60, 7.71 tok/s respectively. These are outside the rankings.

## Mistral 5 Nano and Muse Glimmer 1.5 in production

[Production report](GLIMMER-NANO-PRODUCTION-2026-12-19.md) · Mistral 5 Nano and Muse Glimmer 1.5 are now hub routes, making twelve. `mistral-5-nano-maya` runs Maya 1.2.31 with Maya-M IQ3_S on both cards at 32K. `muse-glimmer-1.5-llamacpp` runs llama.cpp HIP 76559a2 on both cards at 131K with the DFlash drafter and image input. Both passed strict hub validation. With the drafter, Glimmer generated about 19% slower on two cards than on one and read a 25K prompt about 50% faster.

## Mistral 5 Nano trial

[Mistral 5 Nano](MISTRAL-5-NANO-MAYA-2026-12-19.md) · Maya 1.2.31 `maya-nemochonk` with Maya-M IQ3_S passed isolated dual-GPU read-tool validation at 32K (load 48.5 s, prompt 2,012.8 tok/s, decode 66.4 tok/s in one short sample). No route was added. The figures are outside the rankings.

## New-model quality tests

[Quality tests](NEW-MODEL-QUALITY-2026-12-19.md) · Muse Glimmer 1.5 scored 38/45 on the broad ranking and 55.4/100 on tool use; Mistral 5 Nano scored 34/45 and 54.9/100. Glimmer also passed a two-card validation at 131K context with the drafter and vision projector loaded. Both became routes later that day, and these isolated scores are in the rankings below.

## Muse Glimmer 1.5 trial

[Muse Glimmer 1.5](MUSE-GLIMMER-1.5-LLAMA-2026-12-19.md) · llama.cpp HIP 76559a2 with Meta’s official INT4 Q4_K GGUF passed isolated single-GPU read-tool validation at 32K, with and without the DFlash drafter (engine decode 41.7 and 103.9 tok/s in one short sample each). No route was added. The figures are outside the rankings.

## Long-context retrieval

[Maya 1214](MAYA-1214-LONG-CONTEXT-2026-12-14.md) · Maya 1214 retrieved all three codes in order and generated 512 tokens at 32K, 64K, 128K and 256K. Production now uses 128K. Decode rates were 10.07 / 11.58 / 11.23 / 8.58 tok/s respectively.

[Qwen4 comparison](QWEN4-FOUR-2026-12-12.md) on matched prompts gave 12 exact answers. At 130,579 tokens the isolated Strata-rdna3 TP2 took 19.56 s, Radiance IQ4R 37.24 s, previous single-card Strata 52.35 s and Radiance IQ8R 52.40 s.

Earlier run — [All nine routes and both Radiance trials](ALL-ROUTES-LONG-CONTEXT-2026-12-12.md) found all three codes in each request. One Inkling answer included repeats. Flash-Next finished the longest ledger in 32.10 s, Radiance IQ4R in 35.72 s and Qwen4 Strata in 52.46 s.

## Radiance in production

[RAM placement](RADIANCE-RAM-2026-12-14.md) · Both Radiance routes use 19.07 GiB of host RAM for n-grams. Matched DSH calls were faster after loading, with longer startup. The long-context and quality results below used disk n-grams.

[Long-context checks](RADIANCE-LONG-CONTEXT-2026-12-12.md) passed at 32,777, 65,567 and 130,579 input tokens on both TP2 configurations. At the longest prompt IQ4R-V4 took 35.72 s and IQ8R 52.28 s, with zero cached tokens.

[Qwen4-35B-A3B on Radiance 2.9.0](RADIANCE-COMPAT-2026-12-12.md) passed strict read-tool validation with IQ4R-V4 on one card and TP2 at 16K. [IQ8R with CPU packing](RADIANCE-IQ8R-FIX-2026-12-12.md) passed at 16K with P2P off after the owner released the hold. Both [production routes](RADIANCE-PRODUCTION-2026-12-12.md) passed at 131,072 tokens of configured capacity.

## Broad ranking test (November 26)

[December 17 hub runs](AMD-PRODUCTION-2026-12-17.md) refreshed all three Qwen4 entries. The other seven retain their earlier grades. Mistral 5 Nano and Muse Glimmer 1.5 were graded on [isolated servers on December 19](NEW-MODEL-QUALITY-2026-12-19.md), Glimmer on one card, before they became routes.

Eight shared API names cover seven model families. The DeepSeek revisions differ. Validation now uses the same strict two-step DSH task and client timing definitions. Both servers rank the first 45 frozen items and report core and coverage separately. Historical engine timings retain their original definitions.

The [shared rank tier](../benchmarks/shared/rank/README.md) uses the same first 45 strict grades on all enabled routes. Ties share rank. The first 30 items form the core. Each route continues in fixed order up to 144 items within its 15- or 30-minute budget. Time excludes loading, warm-up and grading.

| Rank | Route | Strict /45 | Core /30 | Items graded | Minutes |
|---:|---|---:|---:|---:|---:|
| 1 | `muse-glimmer-1.5-llamacpp` | 38 | 26 | 144 | 11.49 |
| 2 | `qwen3.8-flash-next-iq3_xxs` | 37 | 24 | 137 | 14.77 |
| 3 | `qwen3.8-27b-sglang-dflash2` | 36 | 26 | 134 | 14.84 |
| 4 | `qwen3.8-27b-vllm` | 34 | 25 | 123 | 14.97 |
| 4 | `mistral-5-nano-maya` | 34 | 24 | 144 | 17.29 |
| 6 | `deepseek-v4.1-flash-1214-maya-atomic-iq1_m` | 32 | 24 | 45 | 29.58 |
| 6 | `qwen4-35b-radiance-iq8r` | 32 | 21 | 144 | 8.97 |
| 8 | `qwen4-35b-strata` | 31 | 21 | 144 | 3.62 |
| 9 | `qwen4-35b-radiance-iq4r` | 30 | 19 | 144 | 4.51 |
| 10 | `hy4-flash-sq-64-strata` | 28 | 18 | 144 | 16.43 |
| 11 | `inkling-2-mini-sq-20-strata-2gpu` | 23 | 16 | 144 | 13.94 |
| 12 | `glm-5.3-flash-maya` | 22 | 16 | 111 | 30.00 |

[Active results](results/amd-production-2026-12-17.json) include the December 17 Qwen4 grades and the previous seven measurements.

## Short tool-use ranking

[December 17 tool test](AMD-PRODUCTION-2026-12-17.md) · Qwen4 Strata scored 67.2/100 through the hub, up from 54.9. It passed 36/40 single turns and 4/9 core episodes. The isolated 72.8 run passed one more episode.

Tool-calling ranking beside the broad test above, run on the **shared 55-item BFCL v4 list** (`benchmarks/shared/tooluse-short-manifest.json`, seed `20261122`, identical to the NVIDIA server): 40 single-turn tool-call items (parallel calls 15, irrelevance 15, simple 10) and 9 core multi-turn episodes, through the hub at temperature 0.6. Score = 50 × single-turn correct / 40 + 50 × episodes passed / 9. Larger models also ran 6 extra episodes (15-episode score in brackets). [Maya 1214](results/maya-1214-tooluse-2026-12-14.json) ran December 14 with 0 timeouts. Qwen4 ran December 17. Other rows retain their December 2–12 measurements. [Shared results JSON](results/tooluse-short-shared-2026-12.json) · [earlier Nov 24 unshared report](TOOLUSE-SHORT-TEST-2026-11-24.md) · [test code](quant-eval/tooluse/README.md)

| Rank | Route | Engine at the run | Score /100 | Single-turn /40 | Episodes /9 | Load s | Items min |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `qwen3.8-27b-sglang-dflash2` | SGLang TP2 (Dec 2) | 77.1 | 35 | 6 | 85 | 3.1 |
| 2 | `qwen4-35b-strata` | Strata-rdna3 TP2 29ab4f2 (Dec 17) | 67.2 (65.0) | 36 | 4 | 87 | 3.5 |
| 3 | `qwen3.8-27b-vllm` | vLLM TP2 (Dec 2) | 66.5 | 31 | 5 | 45 | 3.2 |
| 3 | `qwen3.8-flash-next-iq3_xxs` | Strata 0.2.29 (Dec 9) | 66.5 (62.1) | 31 | 5 | 112 | 18.5 |
| 5 | `qwen4-35b-radiance-iq8r` | Radiance 2.10.1 TP2 (Dec 17) | 66.0 (63.8) | 35 | 4 | 47 | 8.7 |
| 6 | `inkling-2-mini-sq-20-strata-2gpu` | Strata 0.2.23 `strata-inkling` DFlash 2 (Dec 4) | 64.7 | 34 | 4 | 88 | 5.7 |
| 7 | `deepseek-v4.1-flash-1214-maya-atomic-iq1_m` | Maya 1.2.16 (Dec 14) | 64.0 (59.6) | 29 | 5 | 52 | 47.9 |
| 8 | `qwen4-35b-radiance-iq4r` | Radiance 2.10.1 TP2 (Dec 17) | 59.2 (59.2) | 34 | 3 | 57 | 4.7 |
| 9 | `muse-glimmer-1.5-llamacpp` | llama.cpp HIP 76559a2 + DFlash, isolated one-card run (Dec 19) | 55.4 | 31 | 3 | — | 5.6 |
| 10 | `mistral-5-nano-maya` | Maya 1.2.31, isolated run (Dec 19) | 54.9 (53.8) | 35 | 2 | — | 17.8 |
| 11 | `hy4-flash-sq-64-strata` | Strata 0.2.29 `strata-hy4` (Dec 9) | 54.2 (54.2†) | 30 | 3 | 51 | 56.0 |
| 12 | `glm-5.3-flash-maya` | Maya 1.2.9 (Dec 9) | 53.6 (52.5) | 34 | 2 | 104 | 34.4 |

- One episode moves the score by 5.6 points, one single-turn item by 1.25; routes a few points apart are not separated (no significance test was run).
- † Hy4-Flash completed all 40 single-turn items and 9/9 core episodes; the 56-minute item budget ended after 14 of 15 total episodes (1 extra episode unrun).
- Earlier November 24 scores (unshared AMD draw; [report](TOOLUSE-SHORT-TEST-2026-11-24.md), [JSON](results/tooluse-short-2026-11-24.json)) are kept as historical reference and are not directly comparable with the shared list above.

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
| 10 | `ripple-65b-vllm` (retired Dec 5) | 134 | 62.0% | 55.4–68.2% | 65 | 5 | 17 | 42 | 32 | 14 | 24 | — |

- **Ranks 1–5 are a tie.** No difference among DeepSeek on Strata, DeepSeek on Maya, Flash-Next and the two Qwen3.8-27B routes is statistically detected. The same holds among ranks 6–9.
- **Measurably better than** lists the routes a route beats on the paired test (exact McNemar, Holm-corrected over the 55 pairs of the eleven routes scored on November 11, before three were removed). An empty cell means the suite cannot tell the route from any route below it.
- **Cut off** counts answers that hit the 2,048–4,096-token limit and were scored wrong. Ripple (65) is held down by this; its rank is a lower bound.
- DeepSeek on Strata uses the same weights as DeepSeek on Maya and scores the same: 166 against 168, with 160 items right on both, 6 only on Strata and 8 only on Maya (169 against 168 in the November 12 run). It was scored on November 13, after the other routes, so it is not in the paired test behind the last column.
- **Removed November 11 (owner request):** `ornith-1.5-122b` (146, rank 6 of 11), `sage-a1.5` (142, rank 8) and `flint-40b-a2.5b` (121, rank 11). Ranks here are renumbered among the remaining routes; the removed routes' results stay in the report.
- One attempt per item, temperature 0, thinking off. Details and per-pair numbers: [report](PUBLIC-QUALITY-SUITE-2026-11-11.md).
Not measured yet: a sustained, matched benchmark across all 10 enabled routes, thinking mode, and full-context quality.

## Quick quality test (new models, from November 22)

| Model | State | Harness tasks, core (12) | Harness extra (8) | Function calls (16) | General (10) | Decode tok/s | Minutes |
|---|---|---:|---:|---:|---:|---:|---:|
| Hy4-Flash SQ-64 on Strata 0.2.18 | trial on a side install (one card); the same weights became the hub route `hy4-flash-sq-64-strata` on November 25 | 12 | 8 | 9 | 5 | 26–30 | 11 |
| `inkling-2-mini-sq-20-strata` (Inkling 2 Mini SQ-20 on Strata 0.2.19, one card) | hub route November 23, retired the same day for `inkling-2-mini-sq-20-strata-2gpu` (same weights) | 12 | 8 | 11 | 4 | 86–90 | 11 |
| Hy4-Flash Maya-M on Maya 1.1.73, both cards | trial on a side copy, not a hub route | 11 | 8 | 9 | 6 | 13–32 (median 26.5) | 11 |
| Kolibri 1.1 IQ4_XS on a llama.cpp pull-request build, both cards | hub route `kolibri-1.1-iq4_xs` from November 24 to December 5, when it was retired (tested as a trial with the same build and settings); block G 14 of 14 | 8 | 7 | 12 | 7 | 77 short, 52 at 21K, 12 at 238K tokens | 3 |

The function-call and general columns use 26 items shared with the 216-item suite. Rescored from saved answers, without rerunning, the existing routes get 8–14 and 3–10 on them (Flash-Next 9 and 7, DeepSeek on Maya 12 and 10, GLM 12 and 4, Inkling 10 and 4). Twenty-six items do not rank models. [Hy4-Flash on Strata](HY4-FLASH-SQ64-2026-11-22.md) · [Hy4-Flash on Maya](HY4-FLASH-MAYA-M-2026-11-22.md) · [Kolibri 1.1](KOLIBRI-1.1-TRIAL-2026-11-24.md) · [How the test works](quant-eval/quick/README.md)

The [quick quality test](quant-eval/quick/README.md) runs only on request, including for new weights. Its scores are separate from the main ranking. Routine validation uses the strict DSH read-tool round trip and owned unload.
