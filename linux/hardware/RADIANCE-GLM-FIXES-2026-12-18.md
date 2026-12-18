# Radiance IQ8R host-fence and GLM CPU thermal fixes · December 18, 2026

Both open issues from the [December 17 sustained runs](STRATA-MAYA-SUSTAINED-2026-12-17.md) have mitigations that passed production validation. Both Radiance guard latches are cleared.

## Radiance IQ8R queue stall

On December 17, `qwen4-35b-radiance-iq8r` (`p2p: off`, host-memory all-reduce) stalled on stream 22 (64K Python) with GPU 0 in `halo_ar_hc_write_kernel` and GPU 1 in `halo_ar_gather_hc_write_kernel` ([report](AMD-PRODUCTION-2026-12-17.md)).

The [host-fence patch](patches/radiance-2101-host-fence.patch) sets `cfgv.drain = 1` and `cfgv.acq = 1` when `in->host` is true in `rad_ar_gather_hc_write` and `rad_ar_hc_write` (`kernelcommon/rad_ar_entry.h`), fencing TP2 host-mailbox writers before flag publication and readers after flag observation while leaving peer-to-peer traffic (`in->host == 0`) unchanged. The build retains the [CPU shard packing](patches/radiance-290-pack-shards.patch) and [two-rank gather](patches/radiance-2101-gather.patch) patches on Radiance 2.10.1 (`fb0b4a3cfdf4`), pinned in `runtimes/radiance-2.10.1-host-fence/` (`bin/radiance` SHA-256 `5e571408eebc5f6281228624d2b7d8e6efb902d0a7df40a169306fb467bc222f`, `libr3d.so` SHA-256 `bced00f8c6a27e0b4158d1752730b33931f6baffcb6704531065f994bd50ce23`, `kernels.rkb` SHA-256 `1ef17fb9cf0a5401f8426b110fcc665c9a70ef6c568b7cf01e8141a17c6a92dd`). Previous `radiance-2.10.1-gather` and `radiance-2.9.0-pack` builds remain available for rollback.

- **Per-card parity:** both RX 7900 XTX cards passed 24/24 dense IQR differential cases each.
- **Isolated checks:** IQ4R-V4 and IQ8R both passed strict DSH read-tool round trips.
- **Isolated IQ8R sustained replay (30.7 minutes):** 36/36 full 4,096-token streams completed across 32K, 64K and 128K tiers, including the exact 64K Python request #22 (seed `306402`) that stalled on December 17. Zero GPU faults, zero VRAM spill, peak GPU 85/77 °C, peak CPU 73 °C, minimum available RAM 34.8 GiB.

| IQ8R isolated replay tier | Actual input tokens | Streams | Median first content (s) | Prose tok/s | Python tok/s |
|---|---:|---:|---:|---:|---:|
| 32K | 32,734–32,886 | 12 | 6.45 | 81.1 | 175.0 |
| 64K | 65,584–65,823 | 12 | 12.85 | 85.6 | 170.5 |
| 128K | 126,032–126,429 | 12 | 25.05 | 83.7 | 176.3 |

The first live IQ4R-V4 hub check failed step 1 at `temperature: 0` by echoing the random temp fixture path and answering in plain text without calling `read`; the candidate rolled back cleanly with no fault. Replaying that exact saved request against the previous `radiance-2.10.1-gather` build produced the identical plain-text reply (`finish=stop`, zero tool calls), showing the earlier build also missed this tool call. A fresh guarded production stage then passed both routes and cleared both latches.

## GLM-5.3-Flash CPU temperature

During the [December 17 sustained run](STRATA-MAYA-SUSTAINED-2026-12-17.md), `glm-5.3-flash-maya` reached 97 °C CPU package temperature (3 °C below the 100 °C stop) while reading the second long prompt because Maya offloaded prompt-prefill experts to CPU threads on both cards.

Setting `MAYA_GLM_PREFILL_CPU=0` in `dsh/maya-glm-profile.json` (resealed in `dsh/qualified-native-profiles.json`) disables CPU expert work during prefill (`cpu 0 (0 rows, 0 ms)` logged on both cards) while keeping CPU assistance during decode.

- **Isolated check:** passed strict DSH read-tool round trip with gfx1100 hipBLASLt tuning table `100202`.
- **Matched sustained replay:** replayed the 25,160-token prose and 25,186-token Python 4,096-token requests from December 17. Peak CPU package temperature dropped from **97 °C to 88.0 °C** (peak GPU 82/74 °C, zero spill, zero faults). Client decode was 22.6 tok/s prose and 19.9 tok/s Python (first content 36.31 s and 37.90 s), compared with 21.2 and 18.2 tok/s on December 17.

## Production hub validation

Each touched route completed one strict two-step DSH read-tool round trip and exact follow-up through the production hub, followed by owned unload with zero remaining KFD clients. Short client timings exclude model loading and had zero cached tokens.

| Route | Load s | Prompt / output | Cached | TTFT s | Prompt tok/s | Decode tok/s |
|---|---:|---:|---:|---:|---:|---:|
| `qwen4-35b-radiance-iq4r` | 57.04 | 5,734 / 56 | 0 | 0.89 | 6,418.5 | 353.5 |
| `qwen4-35b-radiance-iq8r` | 92.06 | 5,737 / 41 | 0 | 1.50 | 3,833.0 | 180.2 |
| `glm-5.3-flash-maya` | 123.16 | 5,444 / 25 | 0 | 43.02 | 126.5 | 7.3 |

[Engine ledger](DAILY-UPDATES.md) · [Current results](CURRENT-AMD-BENCHMARKS.md)

## Post-reboot verification

The hub and API were active, with ten routes, no latched models and no GPU client. The three Radiance digests matched the tested build. GLM passed profile admission. No AMD GPU fault, reset or timeout appeared in the boot kernel log. The replay supports the mitigation, but the original stall cause remains unconfirmed. Watch subsequent long sessions for recurrence.
