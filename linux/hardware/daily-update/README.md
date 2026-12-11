# Daily engine updater

**Retired November 9, 2026 (owner): "instead of using a script to upgrade, you should actively monitor the updates from now on".** `llm-daily-update.timer` is disabled. Engine updates are checked and installed by hand. The read-only `current()`/`latest()` methods in `daily_update.py` may still be used to compare versions, but the script is not run to upgrade. The unit sources stay in `systemd/`. The recovery service `llm-daily-update-recover.service` stays enabled; it only rolls back a build that an interrupted run left provisionally installed. What follows describes the retired script.

The scheduled CLI is `daily_update.py`; it dispatches to `nightly.py`. The older builder APIs remain available to isolated preparation tools. The scheduled path uses **one strict two-step DSH read-tool round trip per enabled qualified profile**, then owned unload. That is the whole validation test after an engine update; the six gBench template and tool cases are a quality test and run only when the owner asks (owner, December 4). It does not run the former same-night baseline, routine full-window tests or throughput promotion gates.

## Maya build time (owner, December 11)

The Maya staging build leaves out Maya's own Qwen4 engine (no route uses it), builds only the two engines and the executables of the parity tests, and uses a compile cache outside the stage folders when `ccache` is installed (`sudo apt install ccache`; cache in `hardware/generated/build-cache/maya`, safe to delete). A fresh checkout in a fresh stage folder as before. Measured on v1.2.12: 3 min 31 s, against about 25 minutes. If a parity test ever needs a target outside that list, the build falls back to building everything; a new parity test whose executable has another name goes into `MAYA_PARITY_TARGETS`.

## Promotion policy (owner, November 7)

Always update to the latest version unless the update breaks something; a minor performance decrease is never a reason to reject. The nightly path has no throughput gate. A kernel parity row that misses its tolerance by at most 1.5x, identically on both cards, is recorded as a warning (`parity-warnings.json`); crashes, larger misses and card mismatches still reject, and the strict tool check still decides promotion. The legacy comparison gate rejects only severe slowdowns (below 50% speed or above 3x TTFT).

The nightly run skips while any inference process or KFD owner exists, including the resident ComfyUI worker. `publish.py` rewrites everything above the first `## ` heading of `hardware/DAILY-UPDATES.md` with its fixed header, so keep policy text here, not in the ledger.

## Scope and selection

- Six existing components: llama.cpp, the global ROCm vLLM wheel, the gfx1100 SGLang fork, Strata Qwen, Maya and separately qualified Strata DeepSeek.
- Maya/Strata DeepSeek selection comes from the enabled qualified native registry. Their retired legacy source pins are separate. No blanket validation or enablement of disabled profiles occurs.
- Manual source/runtime holds remain excluded from automatic global replacement. A manual unpin requires actual qualification of that profile.
- **Pinned runtimes (owner, December 11):** a promoted build is copied from its stage folder to `runtimes/` (same path below `hardware/generated/`) and the sealed profiles are repointed there with their seals carried over. Native Maya and Strata DeepSeek promotions do it in `native_updates.finalize`; after a hand promotion of the Strata Qwen family run `python3 hardware/pin_runtime.py pin`. `python3 hardware/pin_runtime.py check` exits 1 while any route still points into scratch.
- **Pinned (owner, December 4; moved December 7): `qwen4-35b-strata`** runs a source build of Strata (main `f60fcb314` with v0.2.28 merged + PR #7797 `9ebb780e29a3` + FP8 K/V compiled out, HIP gfx1100, DFlash2 drafter) from `hardware/generated/strata-0228-qwen4-dflash2-2026-12-07/Strata`, outside the Strata release line (`manual_runtime_pin` in `dsh/strata-profiles.json` and its seal record; pins in `dsh/qwen4-35b-strata-runtime.json`). Engine updates leave it alone: a Strata release update rebuilds and reseals only the other Strata routes. It moves only on the owner's word.
- ComfyUI and the separate RDNA3 vLLM checkout remain distinct manual qualification components. The RDNA3 checkout tracks `perf/rdna3_full_stack`; the repository's default branch is not a substitute.
- Weights, quantization, context, selected profile settings, custom-all-reduce exclusions and Torch/ROCm pins remain unchanged by a routine engine update.

## Guarded update and rollback

1. Skip builds/recovery over any GPU lock, STOP, recent/in-progress client request, inference process or KFD owner. A serialization mutex and the owned GPU lock cover preparation, qualification and promotion. Never stop another owner's work.
2. Prepare an isolated source/build or environment. Retain resource, storage-health and 100°C monitoring during CPU work as well as GPU work. Run required per-card parity before native candidates.
3. Snapshot selected runtime files before provisional changes. Provisional native records require a matching ephemeral updater token and a live updater lock owner; ordinary clients reject them.
4. Run the exact current normal profiles through isolated ports, retaining startup capacity checks, RAM/VRAM/spill/phase-aware swap, independent heartbeat and cleanup safeguards. Loading, prefill and generation have finite generous budgets; no three-second inter-token cutoff is enforced.
5. Promote only complete strict tool results for every selected profile. Restore original files/environment/source on failure or interruption. Keep a hardware/watchdog fault hold for review; never retry a rejected revision until upstream changes.
6. Publish only files actually changed by that component plus the current ledger/handoff. Public native records require independent local validation and omit machine-specific backing seals. Publication failures remain queued; a normal push is retried only for an owned publication commit. Remote refs and the exact Shared handoff are verified. Unrelated edits are not staged, and no force push, automatic rebase or model deletion occurs.

`--check` audits versions without building, inference, runtime changes or publication. `--engines` narrows the existing component set. `--no-publish` leaves publication for reviewed manual delivery. Normal scheduled runs do not replay unchanged passed checks. The current selected model/result inventory is in [the runtime handoff](../../network/LINUX-LLM-RUNTIME-HANDOFF.md) and [current results](../CURRENT-AMD-BENCHMARKS.md).
