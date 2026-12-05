# qwen4-35b-strata on the PR build + rdna_gr fix with the MTP drafter (AMD, 2026-12-05)

Owner: "so it's faster. then yes" (after the side test). Validation test only.

## Change
- Engine: Strata PR #7774 `ac85058cad20` + cherry-pick of the rdna_gr geometry fix `34c5ec664257` (Niko1221/Strata; reported in Strata PR #7830), built like the PR build (HIP gfx1100, q4_lite, native experts, ROCm 7.2.3 SDK). Folder `hardware/generated/strata-qwen4-ac85058-rdnagr-2026-12-05/Strata`, binary sha256 `8ee39246c922…`.
- Drafting: `--spec 2` with prompt-lookup drafts → MTP drafter `mtp/rt` with `--spec 4 --spec-min-p 0.5`. Every other flag, the weights, card 0 and the route id are unchanged.
- Admission (`dsh/strata_runtime.py`, `dsh/strata_qwen_qualification.py`): Qwen4 may now carry `--mtp` (once) and `--spec-min-p`; the four `mtp/rt` files are part of its asset list and sealed by hash in `dsh/qualified-strata-qwen-profiles.json`.
- Rollback: the PR build stays in `hardware/generated/strata-qwen4-pr7774-ac85058-gfx1100`; pre-images of every changed file are in the stage folder's `pre-images/` (copy back; the launcher reads them at each start).

## Side test (card 1, before the switch)
Stage `REPORT.md`: with the fix, 77-100% of MTP drafts were accepted (1 of 194 before it). Warm decode on the short tool-call test: 173 / 163 tok/s against 140 / 114 for the PR build with `--spec 2`. The engine's start-up self-check reports that the rdna read matches the plain read (max diff 9.5e-7).

## Validation test: strict DSH read-tool check through the hub — PASS
Stage `hardware/generated/daily-update/2026-12-05T-qwen4-strata-mtp-rdnagr` (`MANUALUPD_RECHECK=1 … recheck strata`, transient user unit with `LimitMEMLOCK=12G`). `read` tool called, result ids matched, final marker correct, owned unload.

| | PR build, `--spec 2` (Dec 5 rollback check) | fixed build + MTP |
|---|---|---|
| Load | 23.7 s | 28.7 s |
| First token (6.6K-token prompt) | 4.32 s | 4.49 s (prefill 1,525 tok/s) |
| Decode, turn 1 | 191.0 tok/s (42 of 46 drafts) | 192.3 tok/s (59 of 69 MTP drafts) |
| Follow-up decode | 180.1 tok/s | 172.8 tok/s (13 of 15; 5,009 tokens reused) |
| Card 0 VRAM | 23.5 of 25.8 GB | 25.4 of 25.8 GB (drafter 2.0 GiB; 10,066 of 10,240 experts in VRAM) |
| PLE table | locked | locked |

The strict check's answers are short (81 and 20 tokens) and come from a cold start, so it shows no gain there; the side test's warm runs showed +24% / +42%. Afterwards no Strata process, no GPU-LOCK, both cards at 140 / 73 MiB.
