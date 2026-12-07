# qwen4-35b-strata on Strata 0.2.28 + PR #7797 with the DFlash2 drafter (AMD, 2026-12-07)

Owner: "switch both" (after the side test on both servers). Validation test only. Source of the settings: lcz.me topics 3611, 3639, 3568 and 3630; no forum attachments were downloaded.

## Change
- Engine: Niko1221/Strata main `f60fcb314` (v0.2.28 `e654c315` merged) + cherry-pick of PR #7797 `9ebb780e2` (Qwen4 DFlash2 shapes) + FP8 K/V compiled out (issue #8089, `STRATA_KV_FP8` off in `engine/cmake/strata_geometry.cmake`). HIP gfx1100, q4_lite, native experts, ROCm 7.2.3 SDK. Folder `hardware/generated/strata-0228-qwen4-dflash2-2026-12-07/Strata`, engine 0.1.75.0, binary sha256 `de3a2c6c659c…`. The rdna_gr fix is part of this base.
- Drafting: MTP drafter `mtp/rt` (`--spec 4 --spec-min-p 0.5`) → DFlash2 drafter. Hugging Face `RadixArk/Qwen4-35B-A3B-Dflash2` (`model.safetensors` sha256 `50dd263ecee4…`, matches the publisher), packed to Q8 with the build's `terminal/tools/dflash2_pack.py`: `dflash2/dflash2-qwen4-q8.pack` in the model folder, 539 MB, sha256 `1893319cd75f…`. The run config names the pack and the block-input tap; the control then writes `--draft dflash2 --draft-fallback none --spec 6 --draft-conf 0.5 --draft-tap block-input` and its bundled draft vocabulary (without the named pack it drops DFlash2 for Qwen4). Environment adds `STRATA_GDN_CHUNKED=1 STRATA_SPEC_CUM=0.5`. Weights, card 0, context, K/V and the route id are unchanged.
- Admission (`dsh/strata_runtime.py`): Qwen4 takes either the MTP layer or the DFlash2 pack named in the run config (block-input tap, no draft flags in `args`, no `user_args`); the pack and the draft vocabulary are sealed by hash in `dsh/qualified-strata-qwen-profiles.json`.
- Rollback: the December 5 build stays in `hardware/generated/strata-qwen4-ac85058-rdnagr-2026-12-05` and the MTP files stay on disk; pre-images of every changed file are in the stage folder's `pre-images/` (copy back, restart the hub).

## Side test (card 1, before the switch)
Stage `REPORT.md`. Same prompts on every arm, 3 runs, medians, temperature 0, thinking off, engine timings; tool call and follow-up correct in every arm.

| arm | build | drafting | chat decode | agent decode | 4K prefill | 16K prefill | drafts accepted (chat / agent) | experts in VRAM | card VRAM |
|---|---|---|---|---|---|---|---|---|---|
| P | December 5 build (prod) | MTP `--spec 4 --spec-min-p 0.5` | 121.3 | 193.6 | 2,324 | 2,641 | 112/181, 181/200 | 10,060 | 24.07 GB |
| A | new | same as prod | 122.2 | 193.4 | 2,318 | 2,646 | 112/181, 181/200 | 10,060 | 24.08 GB |
| B | new | DFlash2 spec 6 conf 0.5, output tap | 139.3 | 244.5 | 2,414 | 2,766 | 95/164, 188/235 | 10,240 | 23.16 GB |
| **C** | new | DFlash2 spec 6 conf 0.5, block-input tap | **151.1** | **291.8** | 2,423 | 2,788 | 110/175, 205/230 | 10,240 | 23.17 GB |
| D | new | DFlash2 spec 5 conf 0.2, block-input | 156.2 | 271.8 | 2,423 | 2,789 | 138/326, 197/231 | 10,240 | 23.12 GB |
| E | new | DFlash2 spec 6 conf 0.7, block-input | 142.9 | 287.6 | 2,421 | 2,775 | 93/121, 201/218 | 10,240 | 23.17 GB |

Arm C is what the route now runs: chat +25%, agent +51%, prefill +4% / +6% against prod. The new build with the old flags (A) equals prod, so the 0.2.27 slowdown does not come back with FP8 K/V compiled out. The forum's prefill figures (5,941 / 6,887 tok/s) were not reproduced; that post used a hipBLASLt tuning table and a multilingual draft vocabulary that are forum attachments, on another fork and ROCm version.

## Validation test: strict DSH read-tool check through the hub — PASS
Stage `hardware/generated/daily-update/2026-12-07T-qwen4-strata-dflash2` (`MANUALUPD_RECHECK=1 … recheck strata`, transient user unit with `LimitMEMLOCK=12G`), after a hub restart. `read` tool called, result ids matched, final marker correct, owned unload.

| | December 5 build + MTP (Dec 5) | new build + DFlash2 |
|---|---|---|
| Load | 28.7 s | 34.7 s |
| First token (6.6K-token prompt) | 4.49 s (prefill 1,525 tok/s) | 4.37 s (prefill 1,596 tok/s) |
| Decode, turn 1 | 192.3 tok/s (59 of 69 MTP drafts) | 165.9 tok/s (45 of 82 DFlash2 drafts) |
| Follow-up decode | 172.8 tok/s (13 of 15) | 157.0 tok/s (9 of 13) |
| Card 0 VRAM | 25.4 of 25.8 GB (10,066 experts) | 24.3 of 25.8 GB (all 10,240 experts) |

The strict check's answers are short tool-call text from a cold start (79 and 18 tokens), where the MTP layer drafted better; on the longer chat and agent answers of the side test DFlash2 is faster. Not tested: quality, long context, the two-card split (it would take card 1 from the other routes). Afterwards no Strata process, no GPU-LOCK, both cards idle.
