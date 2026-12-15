# Qwen4 Radiance n-gram placement on AMD, December 14, 2026

Both 131,072-token routes now copy the 19.07 GiB n-gram table into host RAM on load. The .rad containers remain on NVMe. The one-model hub holds one copy at a time. Longer startup matters for one-off calls.

## Matched strict DSH calls

Two RX 7900 XTX cards, Radiance 2.9.0 with [CPU shard packing](RADIANCE-IQ8R-FIX-2026-12-12.md), TP2, BF16 KV, DFlash2 auto, one sequence, P2P on for IQ4R-V4 and off for IQ8R. Each trial used a fresh isolated worker, the same first request within each quant, 25 tools, temperature zero, thinking off, one read and an exact marker reply. We unloaded each worker. IQ4R ran SSD, RAM, RAM, SSD. IQ8R ran RAM, SSD, SSD, RAM using its December 12 hub fixture. No OS cache flush. The first request had zero cached tokens. Times are seconds. Request time sums the two streamed model steps, excluding load and tool execution. Rates use the shared first-step client clock.

| Quant | Table | Load | First token | Prompt tok/s | Decode tok/s | Request time | Min available GiB |
|---|---|---:|---:|---:|---:|---:|---:|
| IQ4R | disk 1 | 38 | 5.87 | 977.3 | 244.8 | 6.85 | 54.8 |
| IQ4R | ram 1 | 76 | 1.52 | 3,784.0 | 326.7 | 2.36 | 36.1 |
| IQ4R | ram 2 | 54 | 0.86 | 6,672.9 | 336.7 | 1.70 | 35.7 |
| IQ4R | disk 2 | 40 | 5.37 | 1,069.2 | 242.5 | 6.35 | 54.6 |
| IQ8R | ram 1 | 40 | 1.45 | 3,962.1 | 210.8 | 2.71 | 35.7 |
| IQ8R | disk 1 | 26 | 6.69 | 856.6 | 169.2 | 8.06 | 54.6 |
| IQ8R | disk 2 | 27 | 6.72 | 853.0 | 174.0 | 8.08 | 54.6 |
| IQ8R | ram 2 | 38 | 1.44 | 3,986.3 | 210.8 | 2.70 | 35.3 |

IQ4R averaged 6.60 s on SSD and 2.03 s in RAM (69% less time). Mean startup went from 39 to 65 s. IQ8R averaged 8.07 s on SSD and 2.71 s in RAM (66% less time). Mean startup went from 26.5 to 39 s.

An initial IQ4R SSD check at the container default temperature of 1 returned a path without calling the tool. An initial IQ8R SSD check at temperature zero also returned the path on a fresh fixture. Both failed and are excluded from the matched timings. These failures show that tool use can vary with the prompt. The eight matched calls passed with no dedicated VRAM spill or kernel fault. Two samples per placement describe this short workload only. The [December 12 sustained tests](AMD-RUN-2026-12-12.md) and quality scores predate RAM placement.

## Hub validation

| Route | Prompt / output | Load s | TTFT s | Prompt tok/s | Decode tok/s |
|---|---:|---:|---:|---:|---:|
| qwen4-35b-radiance-iq4r | 5,737 / 58 | 53.1 | 0.88 | 6,527.3 | 340.3 |
| qwen4-35b-radiance-iq8r | 5,731 / 39 | 43.0 | 1.45 | 3,943.0 | 208.0 |

Both routes passed the same strict check through the hub and unloaded cleanly. [Radiance RAM placement](https://codeberg.org/StillDeadcode/radiance/src/commit/acd90986892f8c6da16342989a24fc4850191d2a/spec.md#L896) copies the table at startup for the cards to read. Linux reported the full table resident during sampling. The 12 GiB memlock limit prevented an additional OS lock on the 19.07 GiB range, so it can still swap under pressure. Keep the existing memory guards. To roll back, restore disk placement in the launcher and its test and revalidate each changed route. See the [source log](FORUM-OPTIMIZATION-SOURCES.md#qwen4-radiance-n-grams-december-14-2026).
