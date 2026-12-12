# Qwen4-35B-A3B on two RX 7900 XTX cards with Strata-rdna3

December 12, 2026 · isolated validation · no production change

## What was tested

The enabled Qwen4 Strata route uses ROCm 0. Other Strata routes already use both cards, including Flash-Next, DeepSeek, Inkling and Hy4-Flash. This trial used the [reviewed fork](CUSTOM-ENGINES-2026-12-12.md) and the same UD-IQ4_XS files as the single-card Qwen4 route. [Community reports](FORUM-OPTIMIZATION-SOURCES.md#custom-engines-december-12-2026) use a different quant.

- Built [1789baa73](https://github.com/nicejunjie/Strata-rdna3/tree/1789baa73c1d6b7ed44a33dec9100a8548fd95cb) for gfx1100 on ROCm 7.2.3 and rocWMMA 7.2.3, Release, q4_lite, HIP, native experts, PREFILL_MMQ and MMQ_KQUANTS enabled. Stock binary SHA-256 was `2c46cfe309eac7da8245ad5b7b26f269f6b2c3420bdc24653c9225d3880f3066`.
- Existing 40-layer GGUF trunk, original PLE shard in RAM with a 12 GiB locked-memory limit, expert profile and Q8 DFlash2 pack with block-input taps. No new weights. One sequence, 131,072 token limit, INT8 KV with growth, 4,096 prefill chunk, speculation depth 6 and confidence 0.5, 2,048 MiB reserve per GPU.
- [Two-card mode](https://github.com/nicejunjie/Strata-rdna3/blob/1789baa73c1d6b7ed44a33dec9100a8548fd95cb/src/program/generate.cpp#L6112-L6122) requested a layer split at 20, tensor parallel mode 2, DFlash2 with fallback disabled and eight hardware queues. The fork served loopback directly in an isolated worker under the project watchdog. The strict DSH check requires a single read call, matching tool result, exact random marker in the second response and owned unload.

## Why the stock build stopped

The log identified devices 0 and 1 and split 20. The [loader](https://github.com/nicejunjie/Strata-rdna3/blob/1789baa73c1d6b7ed44a33dec9100a8548fd95cb/src/program/generate.cpp#L4107-L4119) then refused layer 0 before serving a request. All 40 layers list IQ4_XS gate/up and Q4_K down (GGML types 23 and 12). The [fork's format lists](https://github.com/nicejunjie/Strata-rdna3/blob/1789baa73c1d6b7ed44a33dec9100a8548fd95cb/src/kernels/cuda/iq_kernels.cu#L767-L777) include 23 on gate/up but omit 12 on down. No fault evidence or leftover device user was found.

The [local patch](patches/strata-rdna3-1789baa-q4-down.patch) adds type 12 to both compile-time variants of STRATA_D_FMTS. That instantiates the existing [generic down projection](https://github.com/nicejunjie/Strata-rdna3/blob/1789baa73c1d6b7ed44a33dec9100a8548fd95cb/src/kernels/cuda/iq_kernels.cu#L6143-L6149) and registers its block size. The loader still checks geometry, row size and supported types. Apply to the pinned fork before building. See the [upstream license](https://github.com/nicejunjie/Strata-rdna3/blob/1789baa73c1d6b7ed44a33dec9100a8548fd95cb/LICENSE).

## Patched build passed

Patched binary SHA-256 was `cdd4993f700397337c7fd03792aeb3a4da061b1a9ca2ab5af83b0653a4113b7e`. The new guarded stage reached ready in 89.03 s. The engine confirmed DFlash2 and a TP session for every layer on each GPU, each handling 8 of 16 GDN key heads and 1 of 2 KV heads. All 10,240 experts were resident, split evenly. Total device use at ready was 18.52 and 18.38 GiB respectively, including other allocations on each card.

DSH made exactly one read call in two model steps. The call and result IDs matched, the read completed and the final random marker matched exactly. The first step had 5,732 uncached input tokens and 41 output tokens. The client measured 1.30 s to first token after loading, 4,415 input tokens/s effective and 251.9 generated tokens/s. Engine timing for the same step was 4,888.8 prompt and 185.1 generated tokens/s. Client streaming and engine timing have different boundaries. The second step reused 5,009 tokens and generated 32.

The guard passed with 336 samples, zero dedicated VRAM spill, at least 25.86 GiB host memory available and at least 5.35 and 5.50 GiB free on the two cards. The owned unload completed, no KFD clients or hold remained and runtime pins passed inspection.

This confirms one short tool exchange. The 131,072-token window was configured, not filled. No full-window retrieval, sustained speed, numerical parity or quality ranking was tested. Keep the single-card route pinned. A separate comparison would need identical tasks and timing boundaries before deciding whether to use both GPUs in production.
