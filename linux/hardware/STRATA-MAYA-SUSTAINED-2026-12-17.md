# Sustained generation on Strata and Maya · December 17, 2026

Qwen4 Strata completed 84 streams. At the 128K tier its median client decode was 254.3 tok/s for prose and 422.0 for Python. All six Strata and Maya routes finished. Both Radiance routes remain latched after the IQ8R stall.

**Thermal watch.** GLM reached 97 °C on the CPU package, confirmed in the launcher telemetry. That leaves 3 °C before the 100 °C stop. Check cooling before extending GLM runs. Sampled GPU peaks stayed at or below 86 °C. No new GPU fault was detected.

## Client measurements

| Route | Tier | Actual input tokens | Streams | Median first content (s) | Prose tok/s | Python tok/s |
|---|---:|---:|---:|---:|---:|---:|
| `qwen4-35b-strata` | 32K | 32,734–32,920 | 28 | 4.37 | 260.3 | 430.0 |
| `qwen4-35b-strata` | 64K | 65,571–65,823 | 28 | 8.55 | 252.9 | 427.0 |
| `qwen4-35b-strata` | 128K | 126,032–126,429 | 28 | 16.44 | 254.3 | 422.0 |
| `qwen3.8-flash-next-iq3_xxs` | 32K | 32,790–32,875 | 2 | 10.72 | 140.7 | 139.7 |
| `qwen3.8-flash-next-iq3_xxs` | 64K | 65,573–65,630 | 2 | 17.10 | 116.4 | 159.8 |
| `qwen3.8-flash-next-iq3_xxs` | 128K | 126,063–126,161 | 2 | 30.64 | 122.9 | 155.2 |
| `inkling-2-mini-sq-20-strata-2gpu` | 32K | 27,015–27,021 | 2 | 11.97 | 106.8 | 84.8 |
| `inkling-2-mini-sq-20-strata-2gpu` | 64K | 53,850–53,939 | 2 | 27.89 | 70.0 | 77.9 |
| `inkling-2-mini-sq-20-strata-2gpu` | 128K | 103,814–103,842 | 2 | 68.66 | 56.3 | 63.7 |
| `hy4-flash-sq-64-strata` | 32K | 24,057–24,115 | 2 | 34.47 | 35.9 | 36.6 |
| `glm-5.3-flash-maya` | 32K | 25,160–25,186 | 2 | 41.24 | 21.2 | 18.2 |
| `deepseek-v4.1-flash-1214-maya-atomic-iq1_m` | 32K | 27,183–27,231 | 2 | 69.31 | 15.2 | 14.0 |

The production hub served one route at a time on two RX 7900 XTX cards. Qwen4 Strata-rdna3 29ab4f2 ran 14 cycles over 31.7 minutes. Flash-Next and Inkling on Strata 0.2.33 ran one cycle each. Hy4-Flash on Strata 0.2.33 and GLM and DeepSeek 1214 on Maya 1.2.22 ran one prose and one Python stream each at the 32K tier only. Only Qwen4 had repeated measurements per cell.

We reused the [Radiance workload](AMD-PRODUCTION-2026-12-17.md) with seeded inventory ledgers, temperature zero, thinking disabled and 4,096 requested tokens. The 32K, 64K and 128K tiers used 906, 1,814 and 3,490 rows, respectively. GLM and Hy4 used 800 rows to leave room for output. Tokenizers differ. The tier names describe workloads, not exact input lengths. Client decode divides completion tokens minus one by time from first to last content. First content includes prefill and excludes loading.

All 102 streams completed. Inkling stopped normally after 2,601 and 3,157 tokens in the 64K and 128K prose cases. The other 100 reached the requested cap. No replacement characters were observed. This measures streaming behavior, not answer quality.

## Recovery and checks

After owner release for Strata and Maya only, the hub refused a managed unload of the degraded Radiance session. The hold was restored during cleanup. The idle test launcher was stopped and the idle hub restarted to clear stale state. Preflight passed before testing. The final owned unload left no managed backend or KFD client. Both Radiance guard latches remained set. Do not explicitly select either route pending owner review. The IQ8R queue stall remains unresolved.

[Per-stream data and prompt hashes](results/strata-maya-sustained-2026-12-17.json) include duration in seconds, minimum available RAM in MiB and sampled temperature peaks in °C ordered as CPU, two GPUs and two NVMe drives.
