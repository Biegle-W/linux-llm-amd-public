# Maya 1214 long-context retrieval and generation

December 14, 2026 (Toronto) · Dual RX 7900 XTX · DeepSeek V4.1 Flash 1214 AtomicChat IQ1_M · Maya 1.2.16 (58ad9406b093)

Maya 1214 retrieved all three codes in order and generated 512 tokens at 32K, 64K, 128K and 256K. Production remains at 32K. [Measurements](results/maya-1214-context-2026-12-14.json) · [Production profile](MAYA-1214-PRODUCTION-2026-12-14.md)

| Limit | Input tokens | Load s | First token s | Input tok/s | Decode tok/s | Request s | Retrieval |
|---|---:|---:|---:|---:|---:|---:|---:|
| 32K | 32,124 | 46.45 | 52.62 | 610.43 | 10.07 | 103.48 | 3/3 |
| 64K | 64,881 | 43.96 | 80.26 | 808.41 | 11.58 | 124.51 | 3/3 |
| 128K | 130,437 | 46.21 | 129.43 | 1007.78 | 11.23 | 174.94 | 3/3 |
| 256K | 261,474 | 49.97 | 288.85 | 905.23 | 8.58 | 348.52 | 3/3 |

Each tier used a fresh isolated backend and a new synthetic inventory ledger. The test placed independent 12-character references at 5%, 50% and 95% of the rows, following the [ledger method](radiance_long_context.py). The prompt required exactly those three codes on the first line, followed by a long guide to inventory auditing. Temperature was zero. All responses reached the 512-token cap. Maya reported the exact pre-counted input lengths and zero cached prompt tokens. First-token time starts at chat dispatch, excluding load and token counting. Input rate divides input tokens by that time. Decode measures 511 token intervals between first and last streamed content.

| Limit | Peak VRAM used per card (GiB) | Minimum free per card (GiB) | Minimum system RAM available (GiB) | Peak worker swap (MiB) |
|---|---:|---:|---:|---:|
| 32K | 22.73 / 22.67 | 1.25 / 1.31 | 51.29 | 940.2 |
| 64K | 22.73 / 22.67 | 1.25 / 1.31 | 51.09 | 1173.9 |
| 128K | 22.74 / 22.68 | 1.24 / 1.31 | 50.66 | 2.4 |
| 256K | 22.74 / 22.67 | 1.24 / 1.31 | 50.33 | 1955.4 |

Cards are in PCI order. VRAM includes desktop use. Available RAM includes reclaimable file cache. Swap is peak owned occupancy, not bytes transferred. No VRAM spill, GPU fault or leftover compute client was recorded. Each tier reused the verified shared NVMe shards with a separate expert profile and scratch files. Both GPUs used the automatic layer split. The 32K production seal and API cap were unchanged.

## Scope and repeats

One complete guarded run per tier. The managed backend rejected an initial token-count endpoint before inference. The first 32K generation then returned all codes and 512 tokens at 8.20 tok/s (53.32 s to first token). The guard rejected the harness completion label during cleanup and confirmed empty scopes and no fault. The table uses the fresh 32K repeat after the harness adopted the existing comparison status. No guard policy changed.

A single synthetic retrieval and 512-token response per tier do not establish general accuracy, multi-turn stability or a speed advantage between context settings. The 256K result is an isolated feasibility check. Ranking remains separate.
