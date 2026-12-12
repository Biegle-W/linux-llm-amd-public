# Custom engines for dual RX 7900 XTX · December 12, 2026

**Investigate Strata-rdna3 first for Qwen4-35B-A3B on two GPUs.** Keep the working Radiance and Strata builds. This review covers source, profiles and published evidence. No candidate ran locally. See the [community source log](FORUM-OPTIMIZATION-SOURCES.md#custom-engines-december-12-2026).

## What would improve on this server?

On the [same 130,579-token ledger](ALL-ROUTES-LONG-CONTEXT-2026-12-12.md), Radiance IQ4R-V4 took 35.72 seconds, IQ8R took 52.28 and single-card Strata UD-IQ4_XS took 52.46. All three retrieved the answer. The practical question is whether two-card Strata can beat 35.72 seconds with correct retrieval and reliable tools. That short-answer test measures mostly prompt processing. It cannot establish sustained generation speed.

## Why this fork

- [Ben Lee, December 9, lcz.me](https://lcz.me/topic/3742) used revision 5e057d5dc, two 24 GB RX 7900 XTX cards, a Ryzen 5 9600X, 64 GB DDR5 and ROCm 7.2.3. Qwen4 UD-Q4_K_M with DFlash2 at 64K reached 12,488 prompt and 200 generated tokens/s for English. The headline 554 generated tokens/s was Python at 64K. The CPU, quant and prompts differ here.
- [nicejunjie, December 11 sweep](https://github.com/nicejunjie/Strata-rdna3/blob/1789baa73c1d6b7ed44a33dec9100a8548fd95cb/README.md) used the same model and quant on dual XTX with 128 GB RAM and TheRock ROCm 7.10. At about 64K the author reports 12,320 prompt tokens/s across English and code and 303.1 English decode tokens/s. At 256K those rates were 11,128 and 259.3. Neither study measures our quant or the December 12 revision.
- [December 12 race fix](https://github.com/nicejunjie/Strata-rdna3/commit/bb0781374ced7941796f1b3b0b4a9baff893a904) uses four exchange buffers and guards against reuse before the peer finishes reading. The author reproduced changed greedy replies by delaying one card with two buffers. [Reviewed head 1789baa](https://github.com/nicejunjie/Strata-rdna3/commit/1789baa73c1d6b7ed44a33dec9100a8548fd95cb) also changes the handoff of host KV pages. Use this revision over the older benchmark build for an isolated trial. The race fix is specific to q4_lite.

## Can we reuse existing weights?

Try the existing files read-only first. The [fork splitter](https://github.com/nicejunjie/Strata-rdna3/blob/1789baa73c1d6b7ed44a33dec9100a8548fd95cb/tools/qwen4_split_gguf.py) explicitly handles IQ4_XS rows. A diff against the December 7 local source showed only the GGUF library import changed. Both use a 40-layer trunk plus the original shard for the per-layer embedding table. The [TP2 example](https://github.com/nicejunjie/Strata-rdna3/blob/1789baa73c1d6b7ed44a33dec9100a8548fd95cb/docs/qwen4/strata-qwen4-best-tp.json) also uses INT8 KV and a Q8 block-input DFlash2 drafter. Those similarities do not prove the TP kernels, expert pack, draft vocabulary or loader accept the existing artifacts.

The [local single-card build](https://github.com/Niko1221/Strata/pull/7797) includes the Qwen4 drafter changes, disables FP8 KV and runs on ROCm 7.2.3. Preserve its 12 GiB locked-memory limit, RAM embedding table and resource guards. Start with its 4,096-token prefill chunk and speculation settings where supported. The fork example uses 16,384 and a different draft threshold. Reproducing the published quant would require separate UD-Q4_K_M weights and trunk, with the storage placement check before any download. Never overwrite the current trunk or use Radiance containers as GGUF.

## Limits and proposed validation

The [maintainer's memory notes and open issue](https://github.com/nicejunjie/Strata-rdna3/blob/1789baa73c1d6b7ed44a33dec9100a8548fd95cb/README.md) report roughly 57 GiB host use for two cards at 1M and a kernel bad-page report on single-card prompts above roughly 500K. This server has about 61.55 GiB visible RAM. Avoid the example's 1M window. The author also reports wording changes for 11 of 46 replies when disabling both RDNA hyper-connection switches. Do not infer identical output or transfer Qwen4 settings to Flash-Next.

If authorized, check job ownership, locks, device users, memory and runtime pins again. Verify the pack metadata and build separately for gfx1100 with the local SDK. Use an isolated two-card profile, one sequence and a 131,072-token cap. Stop on faults or memory pressure. Run only the strict DSH read-tool round trip and unload the owned backend. A pass establishes tool compatibility only. A separate owner-requested comparison could replay the same ledger and measure generation separately. No deployment or schedule change is proposed.

## Other candidates

- [胡世杨, December 7](https://lcz.me/topic/3654) reported 6,494 prompt and 179 decode tokens/s on one XTX with 32 GB RAM, Qwen4 IQ4R-V4, about 52K input and 4K output. [koala, December 9](https://lcz.me/topic/3716) reported tool corruption with two MTP tokens on a single XTX using Radiance 2.6.0, IQ4R-V4 and INT8 KV, with 12/12 successes at one. Their 1M configuration reached about 770K input. These are different from our dual-card DFlash2 routes.
- [syhu-cell's gfx1100 port](https://github.com/syhu-cell/radiance/blob/78c8ac501963ef317e3eb56e52966bf95ca35bf7/README.md) explicitly retires its 2.6.0 branch in favor of native upstream support. No RADIANCE_PACK_SHARDS switch was found in that tree. Keep [official 2.9.0](https://codeberg.org/StillDeadcode/radiance/commit/acd90986892f8c6da16342989a24fc4850191d2a) with the [local CPU packing fix](RADIANCE-IQ8R-FIX-2026-12-12.md) and [per-quant P2P settings](RADIANCE-PRODUCTION-2026-12-12.md).
- [Standard Strata v0.2.30](https://github.com/Niko1221/Strata/releases/tag/v0.2.30) is newer than the routine 0.2.29 installation. Handle it separately from the manually pinned Qwen4 build. [Maya v1.2.14](https://github.com/mw00/project-maya/releases/tag/v1.2.14) and the [SGLang gfx1100 branch](https://github.com/StevenChenSE/sglang/commit/f84475ccf593087df3d1da13c9e675eadee12352) matched the checked pins.

[Wendell, Level1Techs, October 6](https://forum.level1techs.com/t/ultimate-2x-r9700-guide-for-qwen-3-8-27b-mxfp4-200t-s-c-1-500t-s-at-c-8/257789) covers dual RDNA4 R9700 cards and Qwen3.8-27B MXFP4 coding at concurrency one and eight. [Digital Spaceport's Local AI FAQ](https://digitalspaceport.com/local-ai-faq/) discusses multi-GPU capacity. Neither provides a comparable Qwen4 gfx1100 result. All three community sites were accessible through public pages. Private discussions were outside this review.
