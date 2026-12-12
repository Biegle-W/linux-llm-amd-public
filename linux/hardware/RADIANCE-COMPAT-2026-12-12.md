# Radiance 2.9.0 compatibility with Qwen4-35B-A3B on RX 7900 XTX

December 12, 2026 · Isolated validation · No production route or runtime change

The owner later released this hold. [Patched IQ8R validation](RADIANCE-IQ8R-FIX-2026-12-12.md) passed.

## What changed since the first attempt

The original IQ8R trial used four sequences, 131,072 context, 8 MiB of locked memory and a RAM-backed 19.07 GiB n-gram table. INT8 KV with DFlash2 failed kernel selection. With BF16 KV, card 1 faulted during weight upload. The owner subsequently cleared the hold and the production Strata route passed its tool check.

These trials used the same [Radiance revision](https://codeberg.org/StillDeadcode/radiance/commit/acd90986892f8c6da16342989a24fc4850191d2a) built for gfx1100 with ROCm 7.2.3. The binary SHA-256 was `37e77c1121577e599c9a777da1831170ae4c39ec81f78c6e48ed9d814d1e6ae2`.

- Each side server used one sequence, 16,384 context, four checkpoint slots, 256 MiB prefix cache, 1 GiB GPU headroom per card and 6 GiB host headroom. The transient unit used the existing 12 GiB hard memlock limit. The n-gram table was read from the NVMe container with `ngram-placement: disk`.
- One card means the non-display card. TP2 uses both cards. The BF16 KV trials used the embedded DFlash2 drafter at its automatic depth of seven.
- Verified the downloaded [IQ4R-V4 DFlash2](https://huggingface.co/davetha/Qwen4-35B-A3B-Radiance-IQ4R-V4-DFlash2) and [IQ8R DFlash2](https://huggingface.co/StillDeadcode/qwen4-35b-a3b-iq8r-rtn) containers against their published SHA-256 values, respectively `4c352ed3c09b60c9f5846059f29b21cf05da381ecc34822845ef3a1cf98924d1` and `0d1e5635e201971665c6e304e85fe039d8a2bbbe8d857a19f70318e9b0428494`.

## Strict read-tool checks

Each passing row required two completed streaming requests, one successful DSH read with matching call and result IDs, the exact random marker in the final reply and an owned unload. The side server used the project’s DSH harness and result parser with a loopback proxy and a dedicated side-test guard. No quality tests ran.

| Configuration | Ready s | Prompt tokens | Answer tokens | First token s | Prompt tok/s | Harness decode tok/s | Engine decode tok/s | Follow-up first token s | Min free VRAM GiB | Peak GPU °C |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| IQ4R-V4, card 1 | 52 | 6615 | 62 | 5.747 | 1151 | 251.3 | 211.2 | 0.47 | 4.68 | 59.0 |
| IQ4R-V4, TP2, P2P on | 39 | 6618 | 63 | 4.161 | 1591 | 312.2 | 253.8 | 0.375 | 13.0 | 61.0 |

Readiness includes guard startup and polling. The harness divides first-request prompt tokens by time to first streamed output and answer tokens by the remaining request time. Radiance times generation internally. A buffered tool call leaves a very short interval after the first streamed chunk, so the harness can overstate generation speed. These single checks establish compatibility only. They do not measure sustained throughput, long context or quality.

Both IQ4R-V4 runs passed. The guard found no spill, no remaining KFD clients and no new GPU faults after each owned unload.

## IQ8R fault and stop

With TP2 and P2P explicitly off, Radiance confirmed that collectives used host memory. It reported 8.09 GiB of 34.29 GiB read before a page-not-present fault on card 1. The active packet was `aql_copy2d16`. The earlier IQ8R run with P2P on had reported `aql_copy2d1`. Both are pitched copy kernels in [aql_blit.hip](https://codeberg.org/StillDeadcode/radiance/src/commit/acd90986892f8c6da16342989a24fc4850191d2a/core/device/aql_blit.hip). The weight loader issues these copies from staging windows in [engine_load.cpp](https://codeberg.org/StillDeadcode/radiance/src/commit/acd90986892f8c6da16342989a24fc4850191d2a/core/engine_load.cpp#L1201). A running packet alone does not establish the cause.

The kernel attributed the gfxhub read faults to Radiance. The guard sampled at least 54.2 GiB available RAM and 6.1 GiB free VRAM per card, with zero spill. No GPU reset was logged. The worker exited, the owned cgroup emptied, KFD clients cleared and VRAM returned to its pre-test level. The guard retained the fault hold for owner review. No further GPU work ran. The planned IQ8R P2P-on and INT8 KV without a drafter checks remain untested in this configuration.

Disabling P2P, avoiding the large pinned table and increasing the scoped memlock allowance together did not prevent the failure. P2P is therefore unnecessary for this failure pattern. The exact cause remains open. A useful next investigation is to trace source window bounds, pitches and event completion at the IQ8R load calls before another GPU attempt.
