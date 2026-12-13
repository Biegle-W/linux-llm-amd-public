# AMD project audit — December 13, 2026

## Operational checks

Both AMD trees started clean at their upstream revisions. Git object checks passed. The shared handoff matched the private copy. The hub and gateway were active on the selected kernel. No GPU hold, inference worker or KFD client was present at cleanup. A hub-managed Qwen4 Strata worker appeared later and was left running. The 04:30 weights tracker ran successfully and no user service was failed.

The server's authenticated loopback, LAN and Tailscale checks returned 11 routes and rejected missing and wrong credentials. These checks ran on the server. After cleanup all 11 routes passed the relevant pre-launch checks, including the Strata, Maya and Radiance profiles and both ROCm launchers. Graphics runtime selection and the runtime pin check passed. The audit initiated no inference, quality test, engine upgrade or service restart.

## Cleanup

Removed 4,638 ignored build products from four superseded Maya stages dated December 8, 9 and 11. The files occupied 13,085,470,720 allocated bytes. System-drive available space increased from 600.4 to 613.5 GB. The cleanup was restricted to object files, static libraries and compiled test or parity programs listed in the Ninja build graph and log. Checked source control, file identity, timestamps, links, open files and running jobs before removal. Rebuilding an old test requires recompilation.

Source, logs, validation evidence, engine programs, pinned runtimes, rollback copies and weights were retained. The morning inventory flagged two 0.8 GB draft source copies and a 2.0 GB Qwen4 MTP folder for review. The MTP folder has historical references. No weight was moved or deleted. System, shared SATA and shared NVMe usage remained below the 90% limit.

## Verification

| Suite | AMD private | AMD public |
|---|---|---|
| Hardware | 735 passed, 2 skipped | 735 passed, 2 skipped |
| DSH | 76 passed | 76 passed |
| Shared router | 109 passed, 2 skipped | 109 passed, 2 skipped |
| Rank runner and scorer | 28 passed, 1 skipped | 28 passed, 1 skipped |
| Graphics CPU tests | 11 passed | 11 passed |
| Shared DSH contract | 3 passed | Private only |

Graphics discovery also imports a ComfyUI plugin that requires Torch outside the system Python environment. Ran the two CPU test files directly with Python. The private context tooling self-test passed. Tracked Python compilation, JSON parsing, Bash syntax, relative inline Markdown targets and both website generators passed. Link checks exclude anchors and external sites. Public privacy-filter hits were reviewed as examples, test fixtures, path checks or subnet definitions. The review covered the current tracked files only.

## Follow-up

The [combined Qwen4 deployment](STRATA-COMBINED-2026-12-12.md) passed strict hub validation. Its 72.8 tool score remains isolated. The 54.9 hub result predates the current settings. Earlier [fault](STRATA-AUTO-2026-12-12.md) and [draft-head workaround](STRATA-DF2-2026-12-12.md) records remain available.

The manual update check reported Strata v0.2.30 current, Maya 58ad9406b093 available and inactive llama.cpp 5dbb191752a2 available. The installed versions and update schedule stayed unchanged.
