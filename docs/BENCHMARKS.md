# Compare workloads on dual RX 7900 XTX

[All ten configurations](../README.md#benchmark-results) · [Setup](SETUP.md) · [Profiles](PROFILES.md) · [Raw measurements](../linux/hardware/results/)

## Which Qwen4 engine finishes a long prompt first?

The December 12 retrieval test asked for three codes in order. All twelve answers were correct. These are elapsed seconds per request, lower is better. The headers give the actual input lengths.

| Qwen4-35B-A3B | 32,777 tokens | 65,567 tokens | 130,579 tokens |
|---|---:|---:|---:|
| Strata-rdna3, two GPUs | **4.551** | **8.726** | **19.561** |
| Strata, one GPU | 13.742 | 26.641 | 52.348 |
| Radiance IQ4R-V4 | 14.200 | 20.369 | 37.244 |
| Radiance IQ8R | 21.594 | 28.952 | 52.396 |

[Four-way test and prompt hashes](../linux/hardware/QWEN4-FOUR-2026-12-12.md) · [All-model retrieval](../linux/hardware/ALL-ROUTES-LONG-CONTEXT-2026-12-12.md)

The [December 14 Radiance change](../linux/hardware/RADIANCE-RAM-2026-12-14.md) put 19.07 GiB of n-grams in host RAM. That increased load time and reduced short request time. The table predates that change. The README speed columns measure short tool calls after loading. Neither test establishes the current long-prompt winner on the revised builds.

## How fast is a long answer?

[Strata and Maya endurance](../linux/hardware/STRATA-MAYA-SUSTAINED-2026-12-17.md) · Qwen4 Strata completed 84 streams (128K median prose 254.3 / Python 422.0 tok/s) across six finished routes. [December 18 fixes](../linux/hardware/RADIANCE-GLM-FIXES-2026-12-18.md) resolved the IQ8R stall (36 isolated streams, 128K prose 83.7 / Python 176.3 tok/s, zero faults, latches cleared) and cut GLM peak CPU temperature from 97 °C to 88 °C. These streams requested 4,096 output tokens. The linked reports list actual input lengths, time to first content and per-stream measurements.

[DeepSeek 1214 on Maya](../linux/hardware/MAYA-1214-LONG-CONTEXT-2026-12-14.md) retrieved all three codes at every length. With 130,437 input tokens, it took 129.43 s to first token and generated 512 tokens at 11.23 tok/s. The 256K experiment succeeded at 8.58 tok/s. [The deployed limit is 128K](../linux/hardware/MAYA-1214-128K-2026-12-14.md).

## What do the quality scores mean?

- [Broad ranking](../linux/hardware/results/maya-1214-active-ranking-2026-12-14.md) counts exact passes on the same 45 items at temperature zero with thinking off. Coverage beyond that common set varies under the time budget. Check the paired comparisons before treating a one-point lead as decisive.
- [Tool use](../linux/hardware/results/tooluse-short-shared-2026-12.json) gives half the score to 40 single-turn items and half to nine multi-turn episodes. Six extra episodes for larger models are reported separately. A high single-turn score can hide problems with follow-up requests.
- [Route validation](../linux/benchmarks/shared/README.md#tests) checks one tool call, the exact follow-up and an owned unload. It confirms that the integration works. Quality and sustained generation require separate runs.

## Record a comparable run

1. Record GPU models, PCIe layout, driver, ROCm, engine revision, weight quantization, draft model, cache type, context limit and disk placement. Run one request at a time.
2. Time model loading separately. Record the first valid request, cache hits and any warm repeats separately. Keep the prompt, chat template, tool definitions, sampling and output cap fixed.
3. For streaming, time from request submission to first meaningful content. Divide input tokens by those seconds for gross prompt rate. With no cached input this gives the effective prefill figure used here. For client decode, divide answer tokens minus one by seconds between first and last meaningful deltas per the [shared protocol](../linux/benchmarks/shared/README.md) and report buffering or missing cache data.
4. Check the answer as well as elapsed time. For retrieval, place distinct codes near the start, middle and end and require all three in order. Leave room for the answer. A small local chat request tests connectivity only.

| Build / quant | Input / cached / output tokens | Load s | First token s | Client decode tok/s | Total request s | Correct? |
|---|---|---:|---:|---:|---:|---|
| Your run | | | | | | |

[Measurement index](../linux/hardware/CURRENT-AMD-BENCHMARKS.md) · [Trials](../TRIALS.md) · [Earlier results](../linux/hardware/BENCHMARK-HISTORY.md)
