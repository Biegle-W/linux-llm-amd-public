# Dual-GPU Qwen4 Strata quality and sustained generation

December 12, 2026 · [Measurements](results/qwen4-tp2-quality-2026-12-12.json) · [Shared scoring report](results/qwen4-tp2-ranking-2026-12-12.md) · [Trial build and patch](STRATA-RDNA3-TP2-2026-12-12.md)

**Strata-rdna3 TP2 tied single-card Strata at 31/45, eighth in a comparison of 12 configurations.** The candidate scored 95/144 on the full list, four fewer than the archived Strata run and five fewer than either Radiance run. The [retrieval speed advantage](QWEN4-FOUR-2026-12-12.md) is established on this workload. The scores give no evidence of a quality improvement. The candidate remains isolated.

## Main quality ranking

| Qwen4 configuration | Rank | Core /30 | Headline /45 | Full /144 | Minutes |
|---|---:|---:|---:|---:|---:|
| qwen4-35b-radiance-iq4r | 6 | 21 | 32 | 100 | 6.99 |
| qwen4-35b-radiance-iq8r | 6 | 21 | 32 | 100 | 11.91 |
| qwen4-35b-strata | 8 | 23 | 31 | 99 | 10.27 |
| qwen4-35b-strata-rdna3-tp2 | 8 | 21 | 31 | 95 | 3.40 |

Only the TP2 candidate was rerun for this comparison. The other 11 grades came from the [existing AMD ranking](RADIANCE-PRODUCTION-2026-12-12.md), including one-card Strata from December 4 and Radiance from December 12. The shared scorer compared these 12 runs without changing production rankings. Differences from the three other Qwen4 runs were statistically inconclusive at both 45 and 144 items (paired exact McNemar, Holm adjusted). Different engine revisions and settings prevent attributing any difference to GPU count alone.

The [frozen rank tier](../benchmarks/shared/rank/README.md) ran at temperature zero with thinking disabled. All 144 attempts completed in 203.866 s after warm-up against the 30-minute budget. No request failed or reached its cap. The strict sandboxed grader recorded 95 correct, 47 wrong and two malformed answers (knowledge and reasoning). This test includes single-turn tool calls. It does not measure multi-turn tool use.

| Category | Strata TP2 | Archived Strata | Radiance IQ4R | Radiance IQ8R |
|---|---:|---:|---:|---:|
| Code | 8/13 | 9/13 | 8/13 | 8/13 |
| Instruction | 11/21 | 11/21 | 14/21 | 14/21 |
| Knowledge | 30/38 | 31/38 | 30/38 | 29/38 |
| Math | 26/31 | 27/31 | 25/31 | 26/31 |
| Reasoning | 6/21 | 9/21 | 9/21 | 9/21 |
| Tools | 14/20 | 12/20 | 14/20 | 14/20 |

## Sustained generation

Six consecutive independent streams on one model load used a different seeded inventory ledger for each request. Prose requested a warehouse audit field guide. Python requested an inventory analysis module with tests. Both requested more text than the output cap. Generated Python was never executed. Each stream reached 4,096 output tokens with zero cached input, for 24,576 output tokens total. No forced end-token suppression was used.

| Target | Task | Input tokens | First content (s) | Total (s) | Engine decode (tok/s) | Longest chunk gap (ms) |
|---|---|---:|---:|---:|---:|---:|
| 32K | Prose | 32,886 | 4.40 | 20.16 | 259.1 | 19 |
| 32K | Python | 32,801 | 4.29 | 13.49 | 445.5 | 20 |
| 64K | Prose | 65,584 | 8.56 | 24.42 | 258.6 | 20 |
| 64K | Python | 65,641 | 8.48 | 17.66 | 447.1 | 21 |
| 128K | Prose | 126,172 | 16.64 | 32.32 | 261.7 | 20 |
| 128K | Python | 126,074 | 16.29 | 25.68 | 437.8 | 25 |

The 128K tier reserved output space within the 131,072-token limit. Streaming time to first content and total time are client measurements after load. Decode excludes prompt processing. Gaps are measured between nonempty content chunks and exclude the initial wait. These are single samples of throughput. No prose or Python correctness score is implied, and this short series does not establish multi-hour stability.

## Guard checks

Both isolated stages used the validated gfx1100 build at 1789baa with Q4_K down support, existing UD-IQ4_XS weights, DFlash2, INT8 KV and a 20-layer split with tensor parallel mode 2. No route, pin or weight changed.

| Stage | Peak sensor °C per GPU | Minimum free GiB per GPU | Minimum available RAM (GiB) |
|---|---|---|---:|
| Ranking | 89.0 / 76.0 | 5.35 / 5.5 | 25.24 |
| Sustained | 89.0 / 79.0 | 4.56 / 4.71 | 26.03 |

Both stages unloaded cleanly with no fault evidence, dedicated VRAM spill or remaining KFD clients.
