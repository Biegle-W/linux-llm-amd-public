# Qwen4-35B-A3B on llama.cpp, and the SGLang path — December 4, 2026

**Owner:** "test the qwen4 weights on the latest llama.cpp", then "do more research the sglang qwen 4weights for 7900xtx, don't download yet".

**Result.** The same unsloth UD-IQ4_XS weights that serve as `qwen4-35b-strata` run on llama.cpp b12981 on one card. With its built-in MTP head at depth 2, llama.cpp is level with the Strata route on the same cases. Decode is 166 against 169 tok/s on a short tool-call answer, 133 against 130 on code and 119 against 114 on prose. It reads a 7K-token agent prompt faster (first token 2.45 against 3.41 s) and a 42.6K-token prompt about 6% slower (18.1 against 17.0 s). Without MTP, llama.cpp decodes at about 80 tok/s. Nothing changed in production: b12981 was built in a stage folder and is not installed, and no route moved. SGLang cannot run these GGUF weights. A SGLang path needs about 46 GB of other weights and a port into the gfx1100 fork; nothing was downloaded.

## llama.cpp b12981

- **Build:** b12981 (`df636cd876f2`, December 4) in `hardware/generated/daily-update/2026-12-04T-llama-b12981/`, built the same way as the installed engine. The installed b12910 cannot load these weights. Qwen4 support (the `qwen4` pre-tokenizer and the Qwen4 tool and thinking parser) arrived in b12969 (PR #33626).
- **Kernel tests on each card** (`test-backend-ops`, built separately from the same source and settings): flash attention 4,466 of 4,466, matrix multiply 2,845 of 2,845, expert matrix multiply 1,099 of 1,099. All passed, with no GPU error.
- **Research before the test:** from the source, every Qwen4 operation has a HIP kernel. The sparse-attention gather kernel is not enabled on RDNA3, so those layers use the dense masked kernel and slow down as the context grows. Open upstream issue #33673 reports a crash with MTP at depth 2 or more on CUDA. It did not occur here.

### Side-server runs

Weights: `models/streaming/Strata/qwen4-35b-a3b/UD-IQ4_XS/` (both shards). Requests were at temperature 0 with thinking off. Every run passed every case: arithmetic, a tool call with 25 tool definitions and a 7,002-token prompt, the follow-up after the tool result, a 512-token code answer, prose, and a code word in a 42,617-token prompt. Speeds are llama.cpp's own counters.

| Setup | Decode, tool call / code / prose (tok/s) | 7K prompt read | 42.6K prompt read | MTP drafts accepted (code / prose) | VRAM |
|---|---|---:|---:|---|---|
| (a) one card, n-gram table in RAM, no MTP | 77 / 81 / 81 | 3,220 tok/s | (over the 32K context) | — | 20.5 GB |
| (b) both cards, layer split, no MTP | 68 / 68 / 68 | 4,959 tok/s | 4,664 tok/s | — | 11.5 + 10.9 GB |
| (c) one card, built-in MTP, depth 1 | 108 / 117 / 103 | 2,991 tok/s | 2,365 tok/s | 96% / 72% | 22.0 GB |
| **(d) one card, built-in MTP, depth 2** | **115 / 132 / 118** | 2,978 tok/s | 2,357 tok/s | 75% / 61% | 22.0 GB |
| (e) one card, built-in MTP, depth 3 | 117 / 134 / 111 | 2,981 tok/s | 2,359 tok/s | 60% / 44% | 22.0 GB |
| (f) one card, separate Q8_0 MTP file, depth 2 | 115 / 131 / 107 | 2,965 tok/s | 2,347 tok/s | 77% / 54% | 23.3 GB |

Settings for (d): `-dev ROCm0 -ngl 99 -fa on -c 49152 -ub 512 -ctk f16 -ctv f16 --load-mode mmap --lazy-mode on -ot per_layer_token_embd=CPU --reasoning off --spec-type draft-mtp --spec-draft-n-max 2 -np 1 --jinja`. The n-gram table (shard 2) stays in system RAM, read through mmap, as Unsloth suggests. Loading took 4 to 5 s from the file cache.

- **MTP works on llama.cpp.** On the Strata route it was dropped because Strata's HIP build accepted 1 of 194 drafts. Depth 2 is the best overall; depth 3 gains about 1% on code and loses on prose.
- **The separate Q8_0 MTP file** (`MTP/mtp-Qwen4-35B-A3B-Q8_0.gguf`) gives the same acceptance as the head built into shard 1 and uses 1.4 GB more VRAM, so it brings nothing here. It was deleted afterwards at the owner's request (2.0 GB freed).
- **Two cards** read prompts about 1.6 to 2 times faster but decode slower (68 against 81 tok/s without MTP).
- **Outputs differ slightly** with and without MTP at temperature 0 (for example 1,469 against 1,332 characters of code). Upstream reports the same on HIP.

### Same cases against the Strata route, timed the same way

Both measured by streaming: first token is the time to the first streamed token; decode is the tokens after the first divided by the time after it. The Strata route was called through the hub with the model already loaded. llama.cpp is setup (d).

| Case | Strata route `qwen4-35b-strata` | llama.cpp b12981, setup (d) |
|---|---|---|
| Tool call, 7,002-token prompt: first token / decode | 3.41 s / 169 tok/s | **2.45 s** / 166 tok/s |
| Follow-up after the tool result | 0.14 s / 132 tok/s | 0.13 s / 136 tok/s |
| Code, 512 tokens | 130 tok/s | 133 tok/s |
| Prose, about 250 tokens | 114 tok/s | 119 tok/s |
| 42,630-token prompt, first token | **17.0 s** | 18.1 s |
| VRAM on card 0 | 23.5 GB (route figure) | 22.0 GB peak |

Within run-to-run variation the two engines decode at the same speed. llama.cpp reads the 7K agent prompt about 1 s faster, and Strata reads the 42.6K prompt about 1 s faster. The Strata route's 188 tok/s in its strict check is the hub's own DSH test, which repeats text the drafter can predict; it is not comparable with these cases.

## SGLang: research only, nothing downloaded

Read-only research (two researchers, each followed by a fact-checker, then a synthesis).

- **These GGUF weights cannot be used.** SGLang loads safetensors, and its n-gram table can only be BF16 or FP8, not the 4-bit table in the GGUF.
- **Best candidate weights if you try it later:** `Tech2wild/Qwen4-35B-A3B-W4A16-FP8PLE` (45.72 GB). Experts are INT4 symmetric with group 32 in compressed-tensors format, the n-gram table is Qwen's FP8 table, and the rest is BF16. That is about 12 GiB per card at tensor parallel 2, plus about 21 GB of pinned system RAM for the n-gram table. It is the only build with measurements on two 24 GB cards: 151 tok/s on two RTX 3090s without NVLink, under vLLM with MTP. The drafter would be `RadixArk/Qwen4-35B-A3B-Dflash2` (0.79 GB; its card states no license). Avoid:
  - the FP8, MXFP4 and NVFP4 builds (no native path on these cards)
  - the BF16-table GPTQ builds (about 66 GB each)
  - `palmfuture/Qwen4-35B-A3B-GPTQ-Int4`, which is missing a file
- **Code work needed:** the fork (`gfx1100-support`, September 11) has a `qwen4_exp` model from the earlier Flash-Next architecture, but it cannot load this release.
  - The fork lacks the `qwen4_moe` name mapping. Upstream doesn't have it either: it is in open PRs #55182 and #55220.
  - Its sparse-attention decode needs flash-attn. The ROCm Triton version (#38876) landed after the fork branched.
  - Several kernels have never run on RDNA3: top-k with k=512, hyper-connection combine, grouped RMSNorm, the FP4 K/V round trip and the pinned-memory n-gram gather.
  
  The suggested order: port #55220 and #38876, test the kernels with dummy weights on both cards, and only then download.
- **Expected speed:** unknown. No engine has published a Qwen4 number on RDNA3. The closest figure (151 tok/s on a PCIe pair) is not better than what Strata and llama.cpp already reach here.
- **vLLM:** not a better path today. The `qwen4_moe` name mapping (#71659) and the RDNA3 serving and 4-bit n-gram table changes (#60650, #60670) are unmerged.

## Files

- Results: [qwen4-other-engines-2026-12-04.json](results/qwen4-other-engines-2026-12-04.json)
- Stage folder (not in the repo): `hardware/generated/daily-update/2026-12-04T-llama-b12981/` with the build, the kernel-test logs (`s0-ops/`) and one folder per run (`qwen4-*/`: server log, results, memory log).
