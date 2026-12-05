# qwen4-35b-strata rolled back to the PR #7774 build on AMD (2026-12-04, late)

Owner: "roll back AMD Qwen4 to the PR build". Validation test only.

## Why

Strata v0.2.27 (`117c554a849e`, HIP gfx1100 q4_lite) decoded about 25% slower than the PR #7774 build `ac85058cad20` on the 7900 XTX: 143 against 190 tok/s in the route's strict check, and 108 against 138 tok/s on a side server ([0.2.27 report](QWEN4-STRATA-0227-2026-12-04.md)).
A side test on card 1 (`hardware/generated/strata-0227-qwen4-2026-12-04/SWITCH-TEST-2026-12-05.md`) tried the four 0.2.27 HIP defaults that upstream tuned on other cards. None recovered the speed (median turn-1 decode, 3 runs each):

| Arm | tok/s |
|---|---|
| 0.2.27 as-is | 108.3 |
| `STRATA_Q4_GRAPH=1` | 108.6 |
| `STRATA_ATTN_DAILY=0` | 108.3 |
| both | 107.4 |
| both + `STRATA_Q4_HIP_NO_CHUNK=1` | 108.6 |
| `--elastic off` | not accepted by `--serve` (exit 2) |

These switches are read only in `engine/src/q4lite/`, and this model decodes on the native `strata generate` path. So the loss comes from another change between `ac85058` and v0.2.27.

## Rollback

The six files in `hardware/generated/strata-0227-qwen4-2026-12-04/pre-images/` were copied back. They are byte-identical to the versions before the 0.2.27 commit, and only the `qwen4-35b-strata` entries differ from the current files.
The profile again points at `hardware/generated/strata-qwen4-pr7774-ac85058-gfx1100/build-q4lite-gfx1100/strata`. The sealed `binary_sha256` `10ce542fcebd…` matches the file on disk. The 0.2.27 build stays in its folder.
No hub restart was needed: the launcher reads these files at each start.

## Validation test: strict DSH read-tool check through the hub — PASS

Stage `hardware/generated/daily-update/2026-12-05T-qwen4-strata-rollback-memlock` (`MANUALUPD_RECHECK=1 … recheck strata`, transient user unit with `LimitMEMLOCK=12G`, like the hub). The `read` tool was called, the result id matched, the final marker was correct and the unload was owned. Afterwards there was no Strata process and no GPU-LOCK.

| | v0.2.27 (Dec 4) | PR build (rollback) |
|---|---|---|
| Load | 26.7 s | 23.7 s |
| First token (6.6K-token prompt) | 4.16 s | 4.32 s (1,527 tok/s) |
| Decode, turn 1 | 143.4 tok/s | 191.0 tok/s (42 of 46 drafts) |
| Follow-up decode | 128.9 tok/s | 180.1 tok/s (5,009 tokens reused) |
| PLE table | locked | locked |

An earlier run of the same check from a plain ssh shell (stage `…-rollback`) also passed at 188.7 tok/s. That shell's memlock limit left the PLE table unlocked, so the run was repeated under the hub's limit.
