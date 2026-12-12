# Qwen4 production on two RX 7900 XTX cards

December 12, 2026 · [Validation results](results/qwen4-tp2-production-2026-12-12.json) · [Active ranking](results/qwen4-tp2-active-ranking-2026-12-12.md)

The existing `qwen4-35b-strata` API now runs [Strata-rdna3 1789baa](https://github.com/nicejunjie/Strata-rdna3/tree/1789baa73c1d6b7ed44a33dec9100a8548fd95cb) with the [Q4_K down-projection patch](patches/strata-rdna3-1789baa-q4-down.patch). Both [Radiance 2.9.0 routes](RADIANCE-PRODUCTION-2026-12-12.md) were already enabled and retained CPU shard packing, BF16 KV and their original P2P settings (on for IQ4R, off for IQ8R). All three use DFlash2, two GPUs and one 131,072-token session. The hub serves one backend at a time. The eleven API names are unchanged.

## Production checks

Each model loaded through the hub, made exactly one successful DSH read call, returned the exact random marker on step two and unloaded. The table gives first-step client measurements after load. All prompts had zero cache hits. Short streamed replies are sensitive to chunk buffering.

| Route | Load (s) | Input / output tokens | First token (s) | Effective prefill (tok/s) | Client decode (tok/s) |
|---|---:|---:|---:|---:|---:|
| `qwen4-35b-strata` | 17.02 | 5,722 / 37 | 1.29 | 4,430.7 | 165.2 |
| `qwen4-35b-radiance-iq4r` | 39.10 | 5,728 / 38 | 4.28 | 1,338.1 | 300.9 |
| `qwen4-35b-radiance-iq8r` | 27.32 | 5,728 / 38 | 6.68 | 858.1 | 171.4 |

The production Strata log confirmed tensor parallel mode 2, both GPU sessions and the DFlash2 drafter. Authenticated catalog and health checks from the server passed on loopback, LAN and Tailscale. No external device was tested. No GPU job, hold or KFD client remained after validation.

## Build and rollback

The [validated executable](STRATA-RDNA3-TP2-2026-12-12.md) has SHA-256 `cdd4993f700397337c7fd03792aeb3a4da061b1a9ca2ab5af83b0653a4113b7e`. The manually pinned package uses the fork's control code, a 20-layer split, 2,048 MiB per-card reserve, INT8 KV growth and unchanged UD-IQ4_XS files. The previous single-GPU build remains in runtimes. For rollback restore the previous AMD profile, registry, seal and manifest together, check runtime pins and rerun the strict hub check. Public paths are examples and require local qualification.

The [matched retrieval](QWEN4-FOUR-2026-12-12.md) and [quality and sustained generation](QWEN4-TP2-QUALITY-2026-12-12.md) results belong to this build before promotion. The active ranking uses its original test label `qwen4-35b-strata-rdna3-tp2` for `qwen4-35b-strata`, replacing the archived single-card grades. No duplicate API was added. The 54.9 short tool-use score belongs to the old build. That separate suite has not run on TP2.

## Offline verification

The private hardware suite passed 735 tests with two skipped. All 76 private DSH tests passed. The eight Qwen4 admission tests passed in both trees. The full public hardware suite reported nine errors and two failures, reproduced on the preceding public commit a012446. The public VRAM defaults tests reference retired Empero data and the Strata memory test assumes locally qualified profiles. The public package still requires independent local qualification.
