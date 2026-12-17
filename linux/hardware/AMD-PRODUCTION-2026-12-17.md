# Production quality and endurance on dual RX 7900 XTX · December 17, 2026

**Radiance IQ8R failed sustained generation.** After 21 complete streams, the fourth 64K Python request returned HTTP 503. The Radiance 2.10.1 device watchdog reported 60 seconds without queue progress and exited. The last queue dump showed GPU 0 in `halo_ar_hc_write_kernel` and GPU 1 in `halo_ar_gather_hc_write_kernel`. Those locations identify where execution stopped. They do not establish the cause. The server guard also logged a telemetry read error during shutdown. The hub reported both Radiance entries latched. No kernel GPU reset, OOM or remaining KFD worker was observed. A persistent GPU hold stopped the remaining runs. No retry or route change.

[Machine-readable scores, prompt hashes and stream metrics](results/amd-production-2026-12-17.json) · [Earlier comparison](AMD-RUN-2026-12-12.md) · [Gather fix](RADIANCE-GATHER-2026-12-17.md)

## Production hub quality

The three Qwen4 routes ran in sequence through the production hub. The other seven rows in the [active rankings](CURRENT-AMD-BENCHMARKS.md) retain earlier scores. Both patched Radiance TP2 routes used CPU shard packing and DFlash2, with peer access on for IQ4R-V4 and off for IQ8R. Strata-rdna3 29ab4f2 used TP2, automatic tool guidance and the single-GPU draft head.

| Qwen4 route | Broad before → now /45 | Core /30 | All /144 | Tool before → now /100 | Singles /40 | Core episodes /9 | Extended episodes /15 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `qwen4-35b-radiance-iq4r` | 32 → 30 | 19 | 99 | 57.9 → 59.2 | 34 | 3 | 5 |
| `qwen4-35b-radiance-iq8r` | 32 → 32 | 21 | 101 | 66.0 → 66.0 | 35 | 4 | 6 |
| `qwen4-35b-strata` | 31 → 31 | 21 | 96 | 54.9 → 67.2 | 36 | 4 | 6 |

All 165 tool cases finished with zero timeouts on the shared BFCL list at temperature 0.6. The score gives equal weight to 40 singles and nine core episodes. The six extras are reported separately. Strata passed one fewer core episode than in its isolated 72.8 run. Its 1.2-point lead over IQ8R is smaller than one single-turn item.

The broad test used the frozen order at temperature zero, thinking disabled and sandboxed grading. IQ4R-V4 lost one tool, one knowledge and one reasoning item and gained an instruction item among the first 45. IQ8R and Strata matched their prior pass/fail results there. One run cannot establish a build regression.

## Sustained generation

The target was at least 30 minutes per Qwen4 route, finishing the current six-stream cycle. Each cycle alternated prose and Python on seeded inventory ledgers of 906, 1,814 and 3,490 rows, with thinking off, temperature zero and a 4,096-token output budget. Decode uses completion tokens minus one divided by elapsed time from first to last visible content. TTFT includes prefill and excludes model load. Only completed streams contribute. IQ8R stopped early, so its medians are provisional. Strata, Flash-Next, Inkling, Hy4-Flash, GLM and DeepSeek sustained tests remain pending.

| Route | Tier | Actual input tokens | Streams | Median first content s | Median prose tok/s | Median Python tok/s |
|---|---:|---:|---:|---:|---:|---:|
| `qwen4-35b-radiance-iq4r` | 32K | 32,734–32,920 | 26 | 3.73 | 184.2 | 379.4 |
| `qwen4-35b-radiance-iq4r` | 64K | 65,571–65,823 | 26 | 7.48 | 187.7 | 380.9 |
| `qwen4-35b-radiance-iq4r` | 128K | 126,032–126,429 | 26 | 14.76 | 186.1 | 381.2 |
| `qwen4-35b-radiance-iq8r` | 32K | 32,734–32,886 | 8 | 6.44 | 83.3 | 174.8 |
| `qwen4-35b-radiance-iq8r` | 64K | 65,584–65,823 | 7 | 12.91 | 87.4 | 167.4 |
| `qwen4-35b-radiance-iq8r` | 128K | 126,074–126,343 | 6 | 25.17 | 83.0 | 176.4 |

IQ4R-V4 completed 78 full streams in 32.3 minutes. All 99 completed streams reached 4,096 tokens without replacement characters. This measures delivery, not answer correctness. Sampled peak GPU temperatures were 91/82 °C on IQ4R-V4 and 89/79 °C on IQ8R. Minimum available host RAM exceeded 36 GiB. JSON sensor order is CPU, two GPUs and two NVMe devices. Interrupted duration is null.

## Storage

Removing five retired DeepSeek 1017 UD-IQ1_S GGUF shards and four corresponding links freed 233.0 GB. Shared NVMe use dropped from 89.11% to 65.82%, with 341.9 GB free. Both 1017 profiles remain disabled. Their reference configurations and local metadata remain, but restoring either route requires reacquiring the weights. DeepSeek 1214 and all active weights were preserved.

## Verification and recovery

The backend exited while the hub still listed IQ8R as selected. The managed unload did not complete. The hub confirmed the reservation. Preserve the hold until owner release, then verify idle state, equipment health and backend cleanup before resuming unaffected routes. Keep IQ8R out of further testing until the stall has been addressed.

Runtime pins, the shared catalog check and all seven still-backed profile checks passed. The live reservation interfered with five hardware test cases in the operational checkout. The same hardware suite passed in an isolated copy of tracked files (753 tests, two skipped). Other offline suites and the public checks passed with the hold untouched.
