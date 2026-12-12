# Radiance on the production AMD hub

December 12, 2026 · Qwen4-35B-A3B on two RX 7900 XTX cards

## Main quality ranking

| Rank | Route | Strict /45 | Core /30 | Items graded | Minutes |
|---:|---|---:|---:|---:|---:|
| 6 | `qwen4-35b-radiance-iq4r` | 32 | 21 | 144 | 6.99 |
| 6 | `qwen4-35b-radiance-iq8r` | 32 | 21 | 144 | 11.91 |
| 8 | `qwen4-35b-strata` | 31 | 23 | 144 | 10.27 |

Both Radiance routes tied for sixth among eleven active routes. IQ4R-V4 finished 295 seconds sooner than IQ8R. Both scored one more correct answer than the December Strata run on the first 45 and on the full set. Neither difference from Strata was statistically significant at the headline checkpoint. [Current ranking](CURRENT-AMD-BENCHMARKS.md#broad-ranking-test-november-26) · [Full scoring report](results/radiance-production-2026-12-12/ranking.md) · [Validation and coverage](results/radiance-production-2026-12-12/results.json)

Both Radiance routes ran through the production hub in frozen order at temperature zero with thinking off. The [shared rank tier](../benchmarks/shared/rank/README.md) gives them 30 minutes each because the n-gram table streams from SSD. Load, warm-up and sandbox grading are outside that clock. The forecast uses the first validation rates with neutral verbosity and 0.2 seconds of overhead, then adjusts to observed pace.

- IQ4R-V4 scored 100/144 across its full run with 2 capped answers and 0 request errors. The runner recorded `complete`.
- IQ8R scored 100/144 across its full run with 1 capped answer and 0 request errors. The runner recorded `complete`.

Peak sampled GPU temperatures during the ranking runs were 76 °C for IQ4R-V4 and 65 °C for IQ8R. Both workers unloaded cleanly and the kernel log showed no new GPU fault.

The first 45 strict grades decide rank, with equal ranks for ties. The first 30 are the core. The scorer used the archived first attempts for the nine existing routes, including the December 4 Strata run. Only the two Radiance routes were tested for this comparison. The [pairwise results](results/radiance-production-2026-12-12/ranking.json) use exact McNemar tests with Holm correction across the 55 pairs at 45 items. Separate short tool-use, gBench and 216-item suites were outside this run.

## Production validation

Both passed the strict shared DSH task through the hub. Each made exactly one read call, received the matching result, returned the exact marker on the second step and unloaded with no remaining GPU clients. The first request used 25 tools and a 128-token cap.

| Weights | Load s | Prompt / output | Cached | First token s | Effective prefill tok/s | Client decode tok/s | Chunks |
|---|---:|---:|---:|---:|---:|---:|---:|
| IQ4R-V4 | 39.06 | 5,734 / 56 | 0 | 4.47 | 1,283.1 | 303.4 | 9 |
| IQ8R | 27.33 | 5,731 / 39 | 0 | 7.83 | 732.1 | 172.5 | 6 |

The client clock excludes loading. Short streamed tool calls can arrive in bursts. These rates do not establish sustained throughput or a direct speed advantage over the older Strata timing method. [Isolated long-context measurements](RADIANCE-LONG-CONTEXT-2026-12-12.md) used the same layouts.

## Runtime and safeguards

The AMD-only IDs above work through the existing authenticated gateway. Server-side loopback, LAN and Tailscale checks each found eleven models with matching contexts and rejected missing or incorrect credentials. The nine shared API names remain unchanged. Validation and ranking used Chat Completions. Native Responses was not exercised in this run.

- [Radiance 2.9.0 source](https://codeberg.org/StillDeadcode/radiance/commit/acd90986892f8c6da16342989a24fc4850191d2a), gfx1100, ROCm 7.2.3, with the [local CPU packing fix](RADIANCE-IQ8R-FIX-2026-12-12.md). The guarded launcher checks binary SHA-256 `0aaf9b0770b1a7f958d61251542b4a279ef0892d46c7708a1b56e0bd08f10244` and sets `RADIANCE_PACK_SHARDS=1`. The binary and kernels live in `runtimes/radiance-2.9.0-pack/`. Keep this manual pin until a replacement passes isolated qualification.
- [Profiles](../dsh/radiance-profiles.json) and [admission](../dsh/radiance_runtime.py) fix TP2, cards 0 and 1, one 131,072-token sequence, BF16 KV, DFlash2, four checkpoint slots and a 256 MiB prefix cache. IQ4R-V4 uses peer access. IQ8R keeps it off. Both reuse the [verified containers](RADIANCE-COMPAT-2026-12-12.md) in `Radiance-Qwen4` on the streaming NVMe. The launcher checks the volume, filename, size and modification time.
- The hub starts the native router on loopback 30040 and its scoped worker on 30041 with the existing 12 GiB memlock limit. The managed lifecycle includes thermal, storage, RAM, VRAM, spill and swap checks, one active backend and a ten-minute idle unload. The idle check reads the worker’s running and waiting request counts.
- If a new GPU fault occurs, preserve the hold for owner review. Disable affected entries in `dsh/radiance-profiles.json` and refresh the idle services before returning to the existing Strata route. Never substitute the unpatched loader.
