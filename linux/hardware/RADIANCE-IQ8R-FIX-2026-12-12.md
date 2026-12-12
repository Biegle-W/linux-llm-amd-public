# Radiance IQ8R loader workaround on dual RX 7900 XTX

December 12, 2026 · Isolated validation · No production change

**Qwen4-35B-A3B IQ8R passed strict DSH validation with CPU packing.** The owner authorized release of the [previous hold](RADIANCE-COMPAT-2026-12-12.md) after clean preflight checks. The new guard released its lock normally.

## Failure and workaround

Both failed uploads on card 1 reported pitched GPU copy kernels, first for byte copies and then for aligned 16-byte copies. The second fault happened with peer access off and the n-gram table on disk. The active packet alone cannot establish the exact cause.

The [patch](patches/radiance-290-pack-shards.patch) adds an opt-in path in the multi-rank weight loader. It checks complete row groups against the file segment and scratch capacity, packs selected columns on the CPU, submits a linear upload and waits for the rank stream before reusing scratch. Split rows keep their existing linear path. This trades upload concurrency and one host buffer (normally 64 MiB) for simpler memory access.

## Reproduction

In a clean [Radiance 2.9.0 checkout](https://codeberg.org/StillDeadcode/radiance/commit/acd90986892f8c6da16342989a24fc4850191d2a), set `PATCHES` to the absolute path of this report’s sibling `patches` directory.

```sh
git apply --check "$PATCHES/radiance-290-pack-shards.patch"
git apply "$PATCHES/radiance-290-pack-shards.patch"
g++ -std=c++17 -O1 -fsanitize=address,undefined -Icore \
  "$PATCHES/radiance-pack-shards-test.cpp" -o test-pack-shards
./test-pack-shards
```

The [CPU test](patches/radiance-pack-shards-test.cpp) passed 10,000 randomized layouts with unaligned offsets, exact fits and undersized buffers, plus invalid and overflow cases. Applying the saved patch to pristine source reproduced both tested files byte for byte.

Rebuild for gfx1100 with ROCm 7.2.3. This trial recompiled the loader and relinked a separate executable with the original kernel libraries. Set `RADIANCE_PACK_SHARDS=1` only in the guarded side server. Confirm `CPU packing strided shards` in its log. Without the variable the original path remains in use. Tested binary SHA-256 `0aaf9b0770b1a7f958d61251542b4a279ef0892d46c7708a1b56e0bd08f10244`.

## Guarded validation

Same [IQ8R container](https://huggingface.co/StillDeadcode/qwen4-35b-a3b-iq8r-rtn) and settings as the second failure. TP2, P2P off, BF16 KV, automatic DFlash2 depth 7, 16,384 context, one sequence, four checkpoint slots, 256 MiB prefix cache, disk n-gram table, 12 GiB memlock limit, 1 GiB GPU and 6 GiB host headroom.

- Read 34.29 GiB in 22.3 seconds. Ready after 27 seconds including polling.
- Two completed requests, one read, matching tool IDs and the exact random marker. First turn 6,621 prompt tokens, 64 output tokens, first output 7.498 seconds, follow-up 0.619 seconds.
- Prompt 883 tokens/s. Harness decode 169.2 tokens/s, engine decode 138.8 tokens/s. Stream buffering changes the short timing interval. No sustained or quality benchmark ran.
- Peak GPU temperature 72 °C. At least 5.25 GiB free VRAM per card. Zero spill, no kernel fault, empty worker cgroup and no KFD clients after unload.

One configuration passed once. P2P on, 131K context and INT8 KV remain unverified with the patch. It does not add the missing INT8 DFlash2 attention kernel.
