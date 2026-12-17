# Radiance 2.10.1 on two RX 7900 XTX cards · December 17, 2026

Qwen4-35B-A3B returned an empty second turn after a valid tool call on IQ4R-V4. The same saved exchange produced the exact 44-character reply on 2.9.0. Disabling checkpoint reuse and adding continuation guidance did not help. A diagnostic build suppressed both end tokens for the first output position. The second GPU reported negative infinity for both logits, yet the scheduler received the end token. No sampling or prompt workaround shipped.

## What broke

The [two-rank gather helper](https://codeberg.org/StillDeadcode/radiance/src/commit/fb0b4a3cfdf4f810592f1bdb3d02dd1f10fa8949/libhalo/halo_ar_gather_2rank.hip#L43) used the output pitch for a single explicit row. For a row of N words per GPU, the second contribution started at 2N instead of N. This leaves the expected slot stale and can write beyond the logical row. The [sampler](https://codeberg.org/StillDeadcode/radiance/src/commit/fb0b4a3cfdf4f810592f1bdb3d02dd1f10fa8949/core/sample/sampler.cpp) merges both GPUs’ candidates there. The gfx1100 [build](https://codeberg.org/StillDeadcode/radiance/src/commit/fb0b4a3cfdf4f810592f1bdb3d02dd1f10fa8949/libr3d/CMakeLists.txt) compiles this shared HIP file. The [patch](patches/radiance-2101-gather.patch) preserves the separate rank stride for implicit rows and matches the [general gather implementation](https://codeberg.org/StillDeadcode/radiance/src/commit/fb0b4a3cfdf4f810592f1bdb3d02dd1f10fa8949/kernelcommon/rad_gpu_ar_gather_Nrank.h#L61) for explicit rows.

## Reproduce and verify

Use the [2.10.1 tree](https://codeberg.org/StillDeadcode/radiance/src/commit/fb0b4a3cfdf4f810592f1bdb3d02dd1f10fa8949/) at `fb0b4a3cfdf4`. Run `python3 -B hardware/patches/check_radiance_gather.py /path/to/radiance` from the Linux project with a C++ compiler. It compiles the actual offset helper on the CPU and checks both ranks, padded and tight layouts, and one through eight rows. The original failed 2,046 offsets. The patched helper failed zero. Apply the [CPU packing patch](patches/radiance-290-pack-shards.patch) and gather patch with `git apply` inside the engine checkout before building HIP for gfx1100. Rebuild libr3d and verify its hash as well as the executable. Keep the [TP2 setup](RADIANCE-PRODUCTION-2026-12-12.md) with [RAM n-grams](RADIANCE-RAM-2026-12-14.md), DFlash2, BF16 KV, 131,072 context and CPU shard packing. IQ4R-V4 uses peer access and IQ8R disables it.

Both cards passed 24 dense IQR differential cases each. The saved IQ4R-V4 replay matched exactly. Both routes then passed fresh isolated checks and strict hub checks with matching read IDs, exact follow-up and owned unload. These are single validation calls. Existing quality and long-context results describe earlier builds.

| Route | Load s | Prompt / output | Cached | TTFT s | Prompt tok/s | Decode tok/s |
|---|---:|---:|---:|---:|---:|---:|
| `qwen4-35b-radiance-iq4r` | 54.13 | 5,731 / 54 | 0 | 0.88 | 6,506.0 | 320.9 |
| `qwen4-35b-radiance-iq8r` | 44.09 | 5,731 / 39 | 0 | 1.46 | 3,913.5 | 212.4 |

[Community review](FORUM-OPTIMIZATION-SOURCES.md) · [Engine ledger](DAILY-UPDATES.md)
