# Engine updates

Daily agent maintenance runs at 03:00 Toronto time for Maya, llama.cpp, Strata including Qwen4, vLLM, SGLang, Radiance and ComfyUI. Validate eligible updates individually and roll back failed changes. The retired systemd updater stays disabled.

**Policy:** see [Promotion policy](daily-update/README.md#promotion-policy-owner-november-7). The Strata DeepSeek `146df3c` rejection (IQ3_XXS 3.14e-3 vs 3e-3, unchanged since October 25) was cleared for retry.

## December 19, 2026

[Production checks](ENGINE-UPDATE-2026-12-19.md) · llama.cpp 76559a2 (inactive), Maya 1.2.30, Qwen4 Strata-rdna3 ec46280, Strata 0.2.34.

## December 18, 2026

[Radiance 2.10.1 host-fence and GLM thermal fixes](RADIANCE-GLM-FIXES-2026-12-18.md) · Promoted `runtimes/radiance-2.10.1-host-fence/` (CPU packing + gather + host-mailbox fences) after 24/24 per-card parity, 36-stream isolated IQ8R replay and strict hub checks on both routes; cleared both Radiance latches. Enabled `MAYA_GLM_PREFILL_CPU=0` on `glm-5.3-flash-maya` (peak CPU 88 °C vs 97 °C) and passed strict hub validation.

## December 17, 2026

[Radiance 2.10.1](RADIANCE-GATHER-2026-12-17.md) promoted on both routes with CPU packing and corrected two-rank gather. Retain 2.9.0 for rollback. Check the gather helper and both tool continuations before replacing the patch.

[Production checks](ENGINE-UPDATE-2026-12-17.md) · llama.cpp 0c93da0d76cb (inactive), Maya 1.2.22, Qwen4 Strata-rdna3 29ab4f2, Strata 0.2.33.

## December 16, 2026

[Validation and selections](ENGINE-UPDATE-2026-12-16.md) · llama.cpp 3be4d10d9b05 and Qwen4 Strata-rdna3 b69cf81. Qwen4 passed the strict hub check.

## December 15, 2026

[Maya 1.2.19](MAYA-1-2-19-2026-12-15.md) replaced 1.2.16 after both isolated and hub checks passed.

[Validation and selections](ENGINE-UPDATE-2026-12-15.md) · llama.cpp 1a7536af0de9, Qwen4 Strata-rdna3 30f2e5f, Strata 0.2.32 and ComfyUI 0.49.0. Maya 1.2.18 failed the DeepSeek tool check and rolled back to 1.2.16.

## December 14, 2026

[Seven-engine review and validation](ENGINE-UPDATE-2026-12-14.md) updated Strata 0.2.31, Qwen4 Strata-rdna3 0ffc979 and llama.cpp 0980447e53de plus ComfyUI 0.48.0.

## December 13, 2026

[Build, parity and strict validation](ENGINE-UPDATE-2026-12-13.md) for Maya 1.2.16 and llama.cpp 261cd49cda06.

## Strata and llama.cpp on December 12, 2026

[Strata v0.2.30](https://github.com/Niko1221/Strata/commit/68d642db54d4e41054f74ff09d9d173dbcaa446d) replaced v0.2.29 for three routes. The updater now retrieves the Inkling linker command from the bundled Ninja command database for the required non-PIE fallback. The first attempt failed at that step. A second build was stopped to correct the tool path. The fresh third build succeeded. All 22 weight and tokenizer hashes matched. The previous binaries remain available. Qwen4 and frozen DeepSeek stayed pinned.

Each route passed one strict DSH read and follow-up through the hub, then unloaded. The client clock excludes load, with zero cached tokens. Short responses are sensitive to buffering. The figures below do not measure sustained decode. Earlier quality scores retain their original test dates.

| API ID | Load s | Prompt | TTFT s | Prompt tok/s | Output | Client decode tok/s | Follow-up TTFT s |
|---|---:|---:|---:|---:|---:|---:|---:|
| `hy4-flash-strata` | 39.09 | 5,530 | 9.57 | 577.9 | 27 | 104.5 | 0.63 |
| `inkling-2-mini-strata` | 32.03 | 6,976 | 3.13 | 2,231.5 | 98 | 144.2 | 0.29 |
| `qwen3.8-flash-next-strata` | 102.08 | 5,601 | 3.75 | 1,495.1 | 39 | 218.6 | 2.92 |

[llama.cpp 767a4df74d7c](https://github.com/ggml-org/llama.cpp/commit/767a4df74d7c5d7e955d7d202c815fe5b9401318) replaced 6d0716cff496 in the inactive HIP runtime. Build only, with no enabled route for DSH. Maya remained at 7feea0abca26.

## Maya 1.2.14 on December 12, 2026

Promoted `7feea0abca26` from `b77079680433` after an isolated build and guarded validation. The release changes RDNA3 GLM attention and expert kernels. The upstream mixed-GPU figures use different hardware. Both local routes retained their settings. Each GPU passed 17 of 18 parity checks. The same nonblocking `hip_prefill_fused_parity` failure occurred on 1.2.13. The guard recorded no spill or faults and released the lock with no remaining GPU clients. Both pinned binaries matched the tested builds by SHA-256.

| Route | Load s | Prompt tokens | First token s | Prompt tok/s | Answer tokens | Decode tok/s | Follow-up first token s |
|---|---:|---:|---:|---:|---:|---:|---:|
| DeepSeek | 116.0 | 6671 | 81.0 | 82 | 105 | 10.2 | 4.5 |
| GLM | 113.4 | 6318 | 45.0 | 140 | 55 | 13.1 | 4.5 |

Each route passed one strict DSH read-tool round trip and owned unload. Rates use first-request tokens divided by time to first token for prompt and by remaining time for decode. Quality scores are unchanged. Rollback to 1.2.13 with `manual_update.py rollback maya --tag 2026-12-12T-maya-b`.

## 2026-12-12 — Maya 1.2.13 promoted for GLM and DeepSeek (first install from the reduced build)

Up 20 hours, no lock, hub idle, all six sealed routes passed admission; desktop apps held 426 MB on the first card, inside the Maya routes' headroom. Upstream (`manual_update.py check`): Maya had moved. **Strata** v0.2.29, **vLLM** and **SGLang**: current. **llama.cpp**: b13209 exists, installed is b12910, not installed (no route). **`qwen4-35b-strata`**: pinned, left alone.

Research (`c3aeeefda94f..b77079680433`; v1.2.13, a fixes release on top of 1.2.12): new AVX1 and IQ1 row kernels for CPUs without AVX2 (not this machine), GLM V100 kernel fixes (NVIDIA only), small changes in the CPU expert layout and `generate.cpp`. No setting renamed.

| Engine | From → to | Check | Result |
|---|---|---|---|
| Maya (GLM, DeepSeek) | `c3aeeefda94f` (v1.2.12) → `b77079680433` (v1.2.13) | Reduced build in a fresh stage (`2026-12-12T-maya`: the two engines and the 18 parity programs, no Qwen4 engine, 8 jobs, 205 s), 3 minutes for the drives to settle, parity tests on each card, provisional install, one strict DSH read-tool check per route (validation test only), owned unload | **Promoted.** Parity 17 of 18 per card as before (`hip_prefill_fused_parity`, not blocking), so the reduced build runs the same tests as the full one. DeepSeek load 54 s, first token 77.6 s, 12.2 tok/s (6.8 on 1.2.12 yesterday), follow-up first token 4.7 s. GLM load 108 s, first token 37.4 s, 12.7 tok/s (12.5), follow-up first token 4.2 s. Both called the read tool, followed up and unloaded; lock released by the stage, no hold, no swap to disk beyond the usual 2 GB. |

Installed files confirmed after promotion: `native_updates.finalize` copied the build to `runtimes/daily-update/2026-12-12T-maya/` and repointed both profiles there; `maya` (`fa0329cd2087…`) and `maya-ds4` (`11f841ed39c8…`) in the pinned folder have the same sha256 as in the stage and as the sealed profiles record; all six sealed routes pass admission. The checks ran from the stage folder before the copy; the pinned copy was verified by hash, not by a second load.

DeepSeek at 12.2 tok/s is the best short check of this route since the weights moved; one run, so read it with the 6.8–9.3 range of the last week rather than as a new level. Decode is the harness figure: answer tokens ÷ (elapsed − first token), first request. Rollback: `manual_update.py rollback maya --tag 2026-12-12T-maya` (1.2.12 stays pinned in `runtimes/daily-update/2026-12-11T-maya-c/`).

## 2026-12-11 (scheduled run) — Maya 1.2.12 promoted for GLM and DeepSeek

The server came back at 08:06 EST after a clean shutdown at 03:01. All six sealed routes passed admission, no lock, the first card free. Upstream (`manual_update.py check`): Maya had moved again. **Strata** v0.2.29, **vLLM** (dev229) and **SGLang** (`f84475ccf593`): current. **llama.cpp**: b13190 exists, installed is b12910, not installed (no route). **`qwen4-35b-strata`**: pinned, left alone.

Research (`f509cbac0669..c3aeeefda94f`; v1.2.12): for GLM, Tesla V100 (`sm_70`) kernels and 3-GPU tensor parallelism (NVIDIA only), multi-shard v4 packs, a documented `MAYA_GLM_PRESTAGE` setting and a new expert-eviction simulator (`glm_heat_evict.cpp`); for DeepSeek a watchdog logging fix (#1318); Inkling 2 Small multi-GPU splitting on AMD, Qwen4 and MiniMax work for models not served here. No setting renamed.

| Engine | From → to | Check | Result |
|---|---|---|---|
| Maya (GLM, DeepSeek) | `f509cbac0669` (v1.2.11) → `c3aeeefda94f` (v1.2.12) | Isolated build in a fresh stage (`2026-12-11T-maya-c`), 3 minutes for the drives to settle, parity tests on each card, provisional install, one strict DSH read-tool check per route (validation test only), owned unload | **Promoted.** Parity 17 of 18 per card as before (`hip_prefill_fused_parity`, not blocking). DeepSeek load 63 s, first token 86.8 s, 6.8 tok/s (7.6 on 1.2.11; 6.82 by the engine count), follow-up first token 5.0 s. GLM load 98 s, first token 35.4 s, 12.5 tok/s (12.8), follow-up first token 4.3 s; SSD wait 81 ms per token (78), same reads per token and cache hits. Both called the read tool, followed up and unloaded; lock released by the stage, no hold, no swap. |

The first build attempt stopped after two minutes: GCC 14.4 (the conda toolchain) crashed with a segmentation fault while compiling the new `src/core/glm_heat_evict.cpp` ("internal compiler error ... during RTL pass: dse1"). The same command compiled the file on two immediate retries, so it was a one-off, not a compiler bug tied to this file; the build was continued in the same stage (which had not run a guarded stage yet). With the wrong sha256 read on December 8 this is the second isolated fault under load on this machine, which has no ECC memory.

DeepSeek at 6.8 tok/s is 10% under the morning run, a warning under the policy; the route has moved between 6.8 and 8.1 on the last five checks with the same engine code path. Decode is the harness figure: answer tokens ÷ (elapsed − first token), first request. Rollback: `manual_update.py rollback maya --tag 2026-12-11T-maya-c`.

## 2026-12-11 (daily) — Maya 1.2.11 promoted for GLM and DeepSeek

The server was off on December 10 (clean shutdown at 13:34) and back in the evening; this run covers both days. All six sealed routes passed admission, no lock. Every engine was checked (`manual_update.py check`). **Strata** v0.2.29: current. **vLLM** (dev229) and **SGLang** (`f84475ccf593`): current. **Strata DeepSeek**: frozen. **llama.cpp**: b13186 exists; installed is b12910, not installed (no route). **`qwen4-35b-strata`**: pinned, left alone.

Research (`07d488cd75c6..f509cbac0669`; v1.2.10 and v1.2.11): mostly the Qwen4 engine (FITQ 4.0 bpw on every backend, hot experts in VRAM). For the routes here: the GLM fast path launches its multi-GPU kernels cooperatively to prevent grid-barrier decode freezes (#1545), and the DeepSeek engine changes its expert store, pool, prompt memory and vision reader. No setting renamed.

| Engine | From → to | Check | Result |
|---|---|---|---|
| Maya (GLM, DeepSeek) | `07d488cd75c6` (v1.2.9) → `f509cbac0669` (v1.2.11) | Isolated build (`manual_update.py prepare`), 3 minutes for the drives to settle, parity tests on each card, provisional install, one strict DSH read-tool check per route (validation test only), owned unload | **Promoted** on the second try. Parity 17 of 18 per card as before (`hip_prefill_fused_parity`, not blocking). DeepSeek load 42 s, first token 86.4 s, 7.6 tok/s (7.4 on 1.2.9; 7.62 by the engine count), follow-up first token 4.7 s. GLM load 97 s, first token 35.7 s, 12.8 tok/s (13.2), follow-up first token 4.3 s; SSD wait 78 ms per token (78), same reads per token and cache hits. Both called the read tool, followed up and unloaded; lock released by the stage, no hold, no swap. |

The first try (stage `2026-12-11T-maya`, 01:10 EST) stopped when DeepSeek loaded: "Maya whole-card startup headroom is below 1 GiB". A game running on the desktop held about 1.1 GB of VRAM on the first card before the load began; the engine plans for 2 GiB free per card. The stage rolled the provisional install back and released its lock (no fault evidence, so no hold). While such an app is open the two Maya routes cannot load in normal use either. After the owner closed it the same build passed in a fresh stage (`2026-12-11T-maya-b`; the build folder was moved there and a link left at the old path for the parity tests).

Decode is the harness figure: answer tokens ÷ (elapsed − first token), first request. Rollback: `manual_update.py rollback maya --tag 2026-12-11T-maya-b`.

## 2026-12-09 (daily) — Maya 1.2.9 promoted for GLM and DeepSeek

Both servers were off in the morning (clean shutdown at 04:22) and back at 14:25 EST. After the boot all six sealed routes passed admission in seconds with new exFAT inode numbers (the December 8 rule); no lock. Every engine was checked against upstream. **Strata** v0.2.29 (`3f72fa282604`): current. **vLLM** (dev229) and **SGLang** (`f84475ccf593`): current. **Strata DeepSeek**: frozen. **llama.cpp**: b13119 exists; installed is b12910, not installed (no route). **`qwen4-35b-strata`**: pinned, left alone.

Research (`78a565993b98..07d488cd75c6`; v1.2.9 and one commit that only changes how a Qwen4 test runs under ctest): Qwen4 engine fixes and setup changes. No GLM or DeepSeek kernel source changed.

| Engine | From → to | Check | Result |
|---|---|---|---|
| Maya (GLM, DeepSeek) | `78a565993b98` (v1.2.8) → `07d488cd75c6` (v1.2.9) | Isolated build in a fresh stage, 3 minutes for the drives to settle, parity tests on each card, provisional install, one strict DSH read-tool check per route (validation test only), owned unload | **Promoted.** Parity 17 of 18 per card as before (`hip_prefill_fused_parity`, not blocking). DeepSeek load 61 s, first token 84.4 s, 7.4 tok/s (6.8 on 1.2.8, 8.1 on 1.2.5), follow-up first token 4.8 s. GLM load 107 s, first token 35.8 s, 13.2 tok/s (13.4), follow-up first token 4.2 s; SSD wait 78 ms per token (75), same reads per token and cache hits. Both called the read tool, followed up and unloaded; the stage released its lock, no hold, no swap. |

Decode is the harness figure: answer tokens ÷ (elapsed − first token), first request. Rollback: `rollback maya` with the stage `hardware/generated/daily-update/2026-12-09T-maya/` (script `<private tune folder>/manualupd-2026-12-09T-maya.py`).

## 2026-12-08 (daily) — Strata 0.2.29 and Maya 1.2.8 promoted; seals refreshed after a reboot

Every engine was checked against upstream. **Maya** v1.2.7 (`b416f306a0f9`) and **Strata** v0.2.29 (`3f72fa282604`; `strata` 0.1.77, `strata-inkling` 0.1.74, `strata-hy4` 0.1.67 as built) are new. **vLLM** (dev229) and **SGLang** (`f84475ccf593`): current. **Strata DeepSeek**: frozen. **llama.cpp**: b13085 exists; installed is b12910, not installed (no route). **`qwen4-35b-strata`**: pinned, left alone.

Research: Maya 1.2.6 and 1.2.7 are Qwen4 engine work (multi-GPU layer split, AMD HIP prompt and decode kernels, a separate MTP drafter file, GSQ-RCO quants) plus setup and `maya.py` changes; no GLM or DeepSeek kernel source changed. Strata 0.2.29 is control 0.1.77 with fixes in the main engine (a STOP sent right after a GEN line is not lost, a borrow that finds its donor gone prefills plainly, RDNA2/3 review fixes, narrower DFlash2 verify windows on out-of-memory) and app work; the #7919 root-checkpoint split is reverted.

| Engine | From → to | Check | Result |
|---|---|---|---|
| Maya (GLM, DeepSeek) | `0131599a9178` (v1.2.5) → `b416f306a0f9` (v1.2.7) | Isolated build, parity 17 of 18 per card as before, provisional install | First try (1.2.7): the DeepSeek check stopped before the engine started, "Qualified native backing identity changed"; the cause was the reboot, not the engine (below). **Promoted in the evening as v1.2.8 (`78a565993b98`, upstream had moved; stage `2026-12-08T-maya-d`):** parity 17 of 18 per card, then DeepSeek load 58 s, first token 83.9 s, 6.8 tok/s (8.1 on 1.2.5), follow-up first token 5.7 s; GLM load 100 s, first token 35.9 s, 13.4 tok/s (13.5), follow-up first token 4.2 s, SSD wait 75 ms per token (73), same reads per token and cache hits. Both called the read tool, followed up and unloaded; no hold, no swap. DeepSeek at 6.8 tok/s on both runs of the day is a warning under the policy (−16%), not a break. Rollback: `rollback maya` with that stage (script `<private tune folder>/manualupd-2026-12-08T-maya-d.py`). |
| Strata (Flash-Next, Inkling, Hy4-Flash) | `v0.2.28` → `v0.2.29` | Isolated CPU build in `hardware/generated/strata-0229-2026-12-08` (`strata-inkling` linked by hand with `-no-pie`) | **Promoted** after the hold was released (`<private tune folder>/promote0229.py`, then one strict DSH read-tool check per route through the hub, one route per stage, `<private tune folder>/s0229_gate.sh`). Flash-Next load 114 s, first token 4.1 s, 180.3 tok/s (172.7 on 0.2.28 the day before), follow-up 3.3 s. Inkling load 35 s, first token 3.6 s, 146.5 tok/s by the engine's count (140.5), follow-up 0.4 s. Hy4-Flash load 32 s, first token 10.6 s, 69.3 tok/s (60.3 then 62.5 on 0.2.28), follow-up 0.8 s. All three called the read tool, followed up and unloaded; no GPU-LOCK left. Decode is the harness figure except Inkling. Rollback: the five files in `<private tune folder>/promote-0229-before`. |

**Seals after the reboot.** The server rebooted this morning. The two NVMe drives swapped device numbers and exFAT gave the weight files moved on December 7 new inode numbers. The native check (`dsh/qualified_native_runtime.py`) admits a device change with the same inode, or an inode change with the same device, but not both, so `glm-5.3-flash-maya` and both DeepSeek routes refused to load; `qwen4-35b-strata` failed on `draft_vocab.bin`, sealed on December 7 without a filesystem UUID; the other Strata routes fell back to hashing their weights at each load. `<private tune folder>/reseal-20261208.py` (the December 5 repair for both registries) re-hashed the 27 affected files and refreshed an identity only where size and sha256 matched: 33 entries, all routes pass admission again. One Flash-Next shard (47 GB) gave a wrong sha256 once and the sealed one on three further reads. Backup: `<private tune folder>/reseal-20261208-before/`. Owner's decision the same afternoon ("Relax the check on those drives"): on `shared NVMe` and `shared SATA` a sealed file is admitted without a re-hash when filesystem UUID, size and mtime match (`relaxed_identity`, eight unit tests). After a second reboot at 11:49 every route passed admission in 3 s with new inode numbers.

**Fault hold (released 17:07 UTC on the owner's word; guard changed the same hour so that a clean failure no longer latches one, see the changelog).** The Maya rerun used the stage folder of the first attempt. It still held that run's `update.watchdog-stop.private.json`, so the prevention watchdog exited at once ("Independent prevention watchdog unavailable") and the guard latched `hardware/generated/GPU-LOCK` as a fault hold: one sample, no model loaded, no kernel fault, no KFD client left. No GPU work until the owner releases it. Lesson: a guarded stage is never rerun in a used stage folder; make a new stage.

## 2026-12-07 (daily) — Maya 1.2.5 promoted for GLM and DeepSeek (standing daily task: engines to the latest version, validation test only)

Every engine was checked against upstream. **Strata** v0.2.28 (`e654c31512de`): current. **vLLM** (dev229) and **SGLang** (`f84475ccf593`): current. **Strata DeepSeek**: frozen. **llama.cpp**: b13046 exists; installed is b12910. No route uses it, so it was not installed (listed only). **`qwen4-35b-strata`**: pinned on its DFlash2 source build (moved earlier today on the owner's word), left alone.

Research (`2d09df1a4509..0131599a9178`; v1.2.3, v1.2.4, v1.2.5): 1.2.3 and 1.2.4 are speed work on the `maya-qwen4moe` engine (no route here uses it). 1.2.5 adds per-request refusal ablation for Qwen4 (off by default) and fixes: DeepSeek `DS4_PROF` diagnostic-build deadlock, a failed expert load names its step, new `MAYA_DS4_BAR1_GB` (#1555, #1549); server reports an engine crash as a crash, not as a lack of RAM (#1533); Hy4, Inkling and MiniMax fixes for models not served here. No GLM kernel source changed and no setting was renamed.

| Engine | From → to | Check | Result |
|---|---|---|---|
| Maya (GLM, DeepSeek) | `2d09df1a4509` (v1.2.2) → `0131599a9178` (v1.2.5) | Isolated build, parity tests on each card, provisional install, one strict DSH read-tool check per route (validation test only), owned unload; repeated once | **Promoted.** Parity 17 of 18 per card as before (`hip_prefill_fused_parity`, not blocking). First check: DeepSeek load 210 s, first token 70.1 s, 1.8 tok/s; GLM load 115 s, first token 53.8 s, 5.0 tok/s. Repeat: DeepSeek load 131 s, first token 93.1 s, 7.7 tok/s (6.3 on 1.2.2), follow-up first token 5.5 s; GLM load 141 s, first token 37.7 s, 11.3 tok/s (8.9), follow-up first token 9.4 s. All four runs called the read tool, followed up and unloaded; no GPU-LOCK, no swap. |

Decode is the harness figure on every run and version: answer tokens ÷ (elapsed − first token), first request. **The first check was slow because of the drive, not the engine.** It started one minute after the 25-minute build finished writing to the same system NVMe drive (Crucial P3 Plus, 82% full). The engine's own counts for GLM's first turn, first check against repeat: disk reads per token 11.1 and 11.4, expert-cache hits 66.5% and 66.4%, CPU lane 31.0 and 32.3 ms/token; only the wait on the SSD differs, 283 against 94 ms/token (145 on December 6, when the check also followed the build by a minute; 86 on December 4). The repeat ran 6 minutes later with nothing else writing. So the December 6 warning has the same cause: time a Maya route only after the drive has been quiet for a few minutes. Rollback: `rollback maya` with the stage `hardware/generated/daily-update/2026-12-07T-maya/` (script `<private tune folder>/manualupd-2026-12-07T-maya.py`; repeat check `<private tune folder>/manualupd-r-2026-12-07T-maya-recheck.py`).

## 2026-12-06 (daily) — Maya 1.2.2 promoted for GLM and DeepSeek (owner: "try amd again"; standing daily task: engines to the latest version, validation test only)

Every engine was checked against upstream. **Strata** v0.2.28 (`e654c31512de`): current. **vLLM** (dev229) and **SGLang** (`f84475ccf593`): current. **Strata DeepSeek**: frozen. **llama.cpp**: b13030 (`527b67126eda`) exists; installed is b12910. No route uses it, so it was not installed (listed only). **`qwen4-35b-strata`**: pinned on the PR #7774 build `ac85058cad20` + `34c5ec664257` with MTP, left alone.

Research (181 commits `cacbe736262f..2d09df1a4509`; v1.2.0, v1.2.1, v1.2.2 and a README commit): nearly all of it is the new `maya-qwen4moe` engine for Qwen4-35B-A3B (HIP wave32 WMMA prompt attention and GEMMs, faster drafting; no route here uses it) plus `maya.py` and serve/dashboard work (end-of-generation sets, flags from other engines accepted and ignored, #1559 fix). No GLM or DeepSeek kernel source changed, and the GLM launch settings, expert plan and tiers in the engine log are the same as on 1.1.94.

| Engine | From → to | Check | Result |
|---|---|---|---|
| Maya (GLM, DeepSeek) | `cacbe736262f` (v1.1.94) → `2d09df1a4509` (v1.2.2 + README) | Isolated build, parity tests on each card, provisional install, one strict DSH read-tool check per route (validation test only), owned unload | **Promoted.** Parity 17 of 18 per card as before (`hip_prefill_fused_parity`, not blocking: production turns that path off). DeepSeek load 88 s, first token 101.4 s (104.9 on 1.1.94), 6.3 tok/s (6.5), follow-up first token 6.0 s (5.9). GLM load 117 s, first token 41.6 s (36.4), 8.9 tok/s (12.6), follow-up first token 8.3 s (4.4). Both called the read tool, followed up and unloaded; no GPU-LOCK, no swap. |

Decode is the harness figure on both versions: answer tokens ÷ (elapsed − first token), first request. **GLM is slower on this run because of disk reads, not engine work.** The engine's own counts for the same 54-token turn: disk reads per token 11.2 (10.8 on 1.1.94), expert-cache hits 66.0% (66.9%), RAM fetches 20.6 (20.0), CPU lane 31.8 ms/token (31.6); only the time spent waiting on the SSD rose, 145 ms/token against 86. The tier warm-up read faster this time (549 against 340 MB/s). This is a warning under the policy, not a break; if a later GLM check is slow again with the same counts, look at the system NVMe drive. Rollback: `rollback maya` with the stage `hardware/generated/daily-update/2026-12-06T-maya/` (script `<private tune folder>/manualupd-2026-12-06T-maya.py`).

## 2026-12-05 (daily) — Strata 0.2.28 promoted for Flash-Next, Inkling and Hy4-Flash (owner: "update the engines to the latest version for both servers. this should be a daily task, verify them only through the short tool call validation test")

Every engine was checked against upstream. **Maya** (`cacbe736262f`, v1.1.94), **vLLM** (dev229) and **SGLang** (`f84475ccf593`): current. **Strata DeepSeek**: frozen. **llama.cpp**: b13005 (`0a069810e605`) exists; installed is b12910. No route uses it, so it was not installed (listed only). **`qwen4-35b-strata`**: pinned on the PR #7774 build `ac85058cad20` (owner rollback the evening before), left alone.

Research (release notes v0.2.26, v0.2.27, v0.2.28): v0.2.26 added the `strata-q4-lite` engine for Qwen4 (first AMD Linux packages, tested on an R9700 and an RX 7900 XT); v0.2.27 renamed the agent configs (Qwen4-35B-A3B, Ling-3.2-Air) and shipped `strata-q4-lite` 0.1.74.1 for AMD Linux (long-chat crash fix); v0.2.28 is control 0.1.75.0 (Drafting Auto by default, Loop off unless asked, `STRATA_SOURCE`, new `strata scan` / `downloads` / `models reset` commands). The notes list the Qwen, Inkling and Ling engines at 0.1.73 and Hy4 at 0.1.67, and no HIP or RDNA3 change. Built from the tag source, our binaries report `strata` 0.1.75.0, `strata-inkling` 0.1.74 and `strata-hy4` 0.1.67.

| Engine | From → to | Check | Result |
|---|---|---|---|
| Strata (Flash-Next, Inkling, Hy4-Flash) | `v0.2.25` `781d7d55abe3` → `v0.2.28` `e654c31512de` (built from source for gfx1100 in `hardware/generated/strata-0228-2026-12-05`; `strata-inkling` linked by hand with `-no-pie`, as before) | Isolated CPU build, reseal (`<private tune folder>/promote0228.py`), then one strict DSH read-tool check per route through the hub, one route per stage, in a transient unit with `LimitMEMLOCK=12G`; Flash-Next and Hy4-Flash checked a second time | **Promoted.** Flash-Next load 167 s, first token 4.9 s, 168.0 then 172.8 tok/s on a repeat (170.9 on 0.2.25), follow-up 3.6 s. Inkling (DFlash 2) load 32 s, first token 3.7 s, 140.5 tok/s by the engine's count (143), follow-up 0.35 s from the cache. Hy4-Flash load 47 s, first token 10.7 s, 60.3 then 62.5 tok/s (70.9), follow-up 0.95 s. All three called the read tool, followed up and unloaded; no GPU-LOCK. |

**Correction (same day, owner: "check again").** The first version of this entry reported Flash-Next and Hy4-Flash about 18% and 25% slower. It compared the engine's own count on 0.2.28 with the harness figure on 0.2.25 (tokens ÷ (elapsed − first token)). Decode above is the harness figure, except Inkling (the engine's count, as on December 4). A side-by-side run of both builds on one side server (127.0.0.1:10200, both cards, hub idle, same flags; warm-up, then 3 runs each, medians): Flash-Next tool call 162.8 → 163.1 and 256-token answer 107.3 → 107.5 tok/s; Hy4-Flash 256-token answer 40.7 → 40.0 tok/s (its 16-token tool call is too short to time: 41 to 73). 0.2.28 is as fast as 0.2.25 (`hardware/generated/strata-0228-2026-12-05/ab-0225-vs-0228/`). Rollback: copy the five files in `<private tune folder>/promote-0228-before` back into `dsh/` (the 0.2.25 build stays in `hardware/generated/strata-0225-2026-12-04/`).

## 2026-12-04 (late) — `qwen4-35b-strata` rolled back to the PR #7774 build (owner: "roll back AMD Qwen4 to the PR build")

The six pre-images in `hardware/generated/strata-0227-qwen4-2026-12-04/pre-images/` were copied back (they equal the files before the 0.2.27 commit; only the Qwen4 entries differ). The pin is again PR #7774 `ac85058cad20` (binary `10ce542fcebd`, seal checked), with the same flags: card 0, `--spec 2`, no MTP. One strict DSH read-tool check through the hub in a transient unit with `LimitMEMLOCK=12G` (validation test only): **pass**. Load 23.7 s, first token 4.3 s on 6.6K tokens, decode 191.0 tok/s (42 of 46 drafts), follow-up 180.1 tok/s, PLE table locked, owned unload, no GPU-LOCK. [Report](QWEN4-STRATA-ROLLBACK-2026-12-04.md)

## 2026-12-04 — `qwen4-35b-strata` moved to Strata 0.2.27 (owner: "yes, update both")

Pinned route, moved by hand: Strata PR #7774 build `ac85058cad20` (0.1.73) → release `v0.2.27` `117c554a849e` (engine 0.1.74.2, HIP gfx1100, q4_lite), built in `hardware/generated/strata-0227-qwen4-2026-12-04`, resealed, then one strict DSH read-tool check through the hub (validation test only). **Pass**: load 26.7 s, first token 4.2 s on 6.6K tokens (4.27 before), decode 143.4 tok/s (189.8 before; about 25% lower, a warning under the policy), follow-up 128.9 tok/s (170.8). MTP tried once on a side server: drafts now accepted on HIP (31 of 33) but not faster on turn 1 (104 against 109 tok/s), so the route keeps no MTP. Rollback: pre-images in `hardware/generated/strata-0227-qwen4-2026-12-04/pre-images/`; the PR build stays. [Report](QWEN4-STRATA-0227-2026-12-04.md)

## 2026-12-04 (daily) — Strata 0.2.25 and Maya 1.1.94 promoted (owner: "update the engines to the latest version for both servers. this should be a daily task, verify them only through the short tool call validation test")

Every engine was checked against upstream and the candidates were researched first (release notes and commit ranges). Validation test only (owner, December 4): one strict DSH read-tool round trip with an owned unload per route; no gBench and no quality test. **vLLM** (dev229 for Qwen) and **SGLang** (`f84475ccf593`): current. **Strata DeepSeek**: frozen. **llama.cpp**: a newer build (`a4e5552dbbb8`) exists; no route uses it and the owner would rather not use llama.cpp, so it was not installed.

| Engine | From → to | Check | Result | What the new version changes here |
|---|---|---|---|---|
| Strata (Flash-Next, Inkling, Hy4-Flash) | `v0.2.24` `70ac2f24647c` → `v0.2.25` `781d7d55abe3` (`strata` and `strata-inkling` 0.1.73 from source for gfx1100, `strata-hy4` 0.1.67; `strata-inkling` linked by hand with `-no-pie`) | Isolated CPU build, reseal, then one strict DSH read-tool check per route through the hub, one route per stage | **Promoted.** Flash-Next load 106 s, first token 4.5 s, 171 tok/s on its 84-token answer (173 on 0.2.24), follow-up 3.3 s. Inkling (DFlash 2) load 31 s, first token 3.7 s, 143 tok/s by the engine's own count (146 on 0.2.24; the harness's stream timing shows 77 because 0.2.25 sends its hidden thinking tokens differently), follow-up 0.55 s from the cache. Hy4-Flash load 31 s, first token 10.3 s, 71 tok/s (69), follow-up 0.78 s. | Control and the Qwen and Inkling engines 0.1.73; a new Ling-3.2-Air engine (no route here). Inkling starts with 128K unless told otherwise (this route sets `--max-context 262144`); the elastic K/V pool stays off with two cards (the engine says so). The `.strata` Hy4 engine is unchanged. Strix Halo MTP fix and Intel kernels do not apply. |
| Maya (GLM, DeepSeek) | `c9f5560142fc` (v1.1.89) → `cacbe736262f` (v1.1.94; 237 commits) | Isolated build, parity tests on each card, provisional install, strict DSH read-tool check on both routes | **Promoted.** Parity 17 of 18 per card as before (`hip_prefill_fused_parity`, not blocking: production turns that path off). GLM load 163 s, first token 36.4 s (36.8 on 1.1.89), 12.6 tok/s (13.1), follow-up 4.4 s. DeepSeek load 99 s, first token 104.9 s (158.5), 6.5 tok/s (6.6), follow-up 5.9 s. | AMD-own IQ1_S / IQ2_XXS expert kernels and a Q8_0 drafter kernel for `maya-ik2` (Inkling; no route here), a GLM verify-window fix at generation end and role tokens at boundaries, DeepSeek pipelined decode across a layer split (opt-in `MAYA_DS4_PIPE`), Hy4 thread-safety fixes (no Hy4 route on Maya here), GLM opt-in batched routing (off). No setting renamed. |

Rollback: Strata, copy the five files in `<private tune folder>/promote-0225-before` back into `dsh/` (the 0.2.24 build stays in `hardware/generated/strata-0224-2026-12-02/`); Maya, `rollback maya` with the stage `hardware/generated/daily-update/2026-12-04T-maya/`.

## 2026-12-04 — Strata 0.2.24 promoted (owner: "the latest version of strata is optimized for hy4"; "go head test the updates on amd")

Researched first (release notes, the 317 commits v0.2.23..v0.2.24, the signed feed). The Hy4 work in 0.2.24 is a new Hy4-Flash **GGUF** path (other weights; NVIDIA only, not built for HIP); the `.strata` Hy4 engine is unchanged (0.1.67), so `hy4-flash-sq-64-strata` gets only the rebuilt control and the new tree. What reaches gfx1100: control 0.1.72 (Inkling end-token batch drain #7246, architecture from the config #7321, thinking-level prompt reuse with two slots); upstream ran the Linux rx7900 Qwen and Inkling HIP packages through package checks only. The R9700 (gfx1201) prompt speedups and `--fast-kernels` do not apply. The Inkling route keeps `--kv fp16` and DFlash 2.

| Engine | From → to | Check | Result |
|---|---|---|---|
| Strata (Flash-Next, Inkling, Hy4-Flash) | `v0.2.23` `4560d0379348` → `v0.2.24` `70ac2f24647c` (`strata` and `strata-inkling` 0.1.72 from source for gfx1100, `strata-hy4` 0.1.67; `strata-inkling` linked by hand with `-no-pie`) | Isolated CPU build (December 2), side-by-side speed run of both versions on each route, reseal, then one strict DSH read-tool check per route through the hub | **Promoted.** Side by side (0.2.23 against 0.2.24): Flash-Next code 146.0 against 138.2 tok/s, prose 77.0 against 98.9, agent turn 234.7 against 247.3, its follow-up 192.0 against 183.6, a 47,716-token prompt read at 3,924 against 3,965 tok/s; Inkling (DFlash 2) agent turn 126.9 against 127.5, follow-up 129.8 against 128.8, prose 91.4 against 91.1, 41K prompt 2,082 against 2,080 tok/s; Hy4-Flash agent turn 117.5 against 88.2 on the first pair and 122.0 against 117.6 on a repeat in reverse order, prose and code the same. Strict check: Flash-Next (December 2) load 180 s, first token 4.5 s, about 173 tok/s on its 83-token answer; Inkling load 37 s, first token 3.5 s, about 148 tok/s on 130 tokens, follow-up 0.34 s from the cache; Hy4-Flash load 32 s, first token 10.2 s, about 69 tok/s on 68 tokens, follow-up 0.77 s. All three called the read tool, followed up and unloaded; no kernel GPU message. |

**Fault hold (operator's harness, no GPU fault).** The first strict check on December 2 ran the three routes in one stage. Flash-Next passed; as the Inkling case started, the guard drained the still-closing Flash-Next worker and read the next case's result file before it existed, failed and latched `GPU-LOCK`. The owner released it on December 4 (`GPU-LOCK.released-20261204T083724Z`). Inkling and Hy4-Flash were then checked as one-route stages (`2026-12-04T-strata-0224-gate-i`, `-h`).

**Reseal after the December 3 reboot.** The block device number of the system drive changed (66307 on December 2, 66309 now) and the exFAT drive gave new inodes, so admission refused the December 2 seal. Every sealed file was hashed again and equals the December 2 seal. One read of the Flash-Next GGUF part 2 hashed differently on the first pass; `sha256sum` and a second full pass both gave the sealed and published hash (`316b46f3…e113`), so it was one bad read, not a changed file. The exFAT drives had not been cleanly unmounted before that reboot.

**Validation test only (owner, December 4).** After an engine update only the strict DSH check runs; the six gBench cases are a quality test (owner: "it should be part of quality test"). A gBench run started before that correction passed Flash-Next 6 of 6 and was stopped. `run_golden.py` now passes the route's shared API name to gBench (since the shared router went live, `/v1/models` lists only those names and gBench refused the route id) and skips an empty second group.

Rollback: copy the five files in `<private tune folder>/promote-0224-before` back into `dsh/` (the 0.2.23 build stays in `hardware/generated/strata-0223-2026-11-30/`).

## 2026-12-01 — Maya 1.1.89 and llama.cpp b12910 promoted (owner: "run engine update on both server")

Every engine was checked against upstream, and the candidates were researched first (release notes and the commit ranges). **vLLM, Qwen track:** `0.33.0rc1.dev229+g3966924d5.rocm72` is still the newest ROCm 7.2 wheel. **vLLM, Ripple track:** `0.34.0+rocm100` is still the newest release build; the only newer builds are `0.34.1rc1` nightlies for ROCm 10.0 and 10.1, published for Python 3.14 only (the Ripple environment is Python 3.12), so they were not installed. **SGLang:** the gfx1100 fork's head is still `f84475ccf593`. **Strata:** v0.2.23 is current (Inkling keeps DFlash 2). **Strata DeepSeek:** frozen. **Kolibri:** pull request #32891 has not moved (`5f4d222898dd`, open).

| Engine | From → to | Check | Result | What the new version changes |
|---|---|---|---|---|
| Maya (GLM, DeepSeek) | `38f1b77fdf42` (v1.1.86) → `c9f5560142fc` (v1.1.89; 45 commits) | Isolated build, parity tests on each card, provisional install, strict DSH read-tool check on both routes, then gBench after the promotion was recorded | **Promoted.** Parity 17 of 18 on each card; `hip_prefill_fused_parity` fails as before (not blocking: production turns that path off). GLM: load 205 s (cold file cache after the 17:48 reboot), first token 36.8 s (35.6 on 1.1.86), decode about 13.1 tok/s (11.2), follow-up 4.5 s from the cache. DeepSeek: load 85 s, first token 158.5 s (160.4), decode about 6.6 tok/s (7.1), follow-up 5.7 s from the cache; it ran right after two source builds, as on November 30. gBench 6 of 6 on both, both chat-template pairs healthy (the first gBench attempt stopped at the warm-up after 2 s because the hub does not start a provisional build; it passed once the promotion was recorded) | GLM with part of the model in RAM keeps more experts in VRAM (#1347; upstream about 8% faster decode on one GPU; answers can differ from 1.1.86 on such layouts); GLM keeps quoted `</think>` tags in reasoning (#1407). DeepSeek: a stopped read no longer makes the next turn read the whole prompt again (#1272); a redundant start step skipped (#1375); `MAYA_DS4_PEER_VMM` opt-in, off. A gcc 13 load crash fixed (#1416). The rest is Inkling 2, EXL3 and Windows work not used here; the new `IK2_*` settings are off on AMD |
| llama.cpp (no route) | `bf062c60187c` (b12858) → `6d0716cff496` (b12910, 52 commits) | Kernel tests (`test-backend-ops`, built separately from the same source and settings) on each card for flash attention, matrix multiply and expert matrix multiply; then a guarded side-server smoke on both cards with the retired Empero weights | **Promoted.** Kernel tests: flash attention 4,466 of 4,466, matrix multiply 2,815 of 2,815, expert matrix multiply 1,097 of 1,097, on each card; no kernel GPU message. Smoke: up in 48 s; arithmetic, a tool round trip and a code word in a 42,619-token prompt passed; prompt read 5,905 tok/s (5,871 on b12858), decode 76.3 (83.3; one run, warning only); about 10.5 GB per card | Shared CUDA/HIP code: one thread per row for soft_max and sum_rows on short rows (#33187), the vector flash-attention kernel reads K/V through `kv_rows` (#32520, #33427), the flash-attention bias API cleaned up (#33178), strided unary ops (#33322). KV cache: SWA cells shared by several sequences reused (#32309), a graph-node budget for KV rotation (#33382). Server: termination unblocks readers (#33404), background shell-tool tasks, a `repetition_penalty` alias; several Jinja fixes. Most other commits are Vulkan, SYCL, Metal, WebGPU and the web UI |

Rollback: Maya, `python3 -B <private tune folder>/manualupd-2026-12-01T-maya.py rollback maya` (stage `hardware/generated/daily-update/2026-12-01T-maya/`); llama.cpp, restore `llama-before.private.json` from the stage folder `hardware/generated/daily-update/2026-12-01T-llama-b12910/`.

## 2026-11-30 (later) — Ripple moved to vLLM 0.34.0+rocm100 (owner: "Qualify and promote Ripple only")

| Engine | From → to | Check | Result | What the new version changes |
|---|---|---|---|---|
| vLLM, `ripple-65b-vllm` only | `0.33.0rc1.dev229+g3966924d5.rocm72` with the out-of-tree Ripple plugin → `0.34.0+rocm100` (ROCm 10.0 SDK as pip wheels in an isolated environment) | Isolated trial with the strict check and a speed set, the six gBench cases on the isolated port, then the route switched to a new launcher and the strict DSH read-tool check and gBench through the hub; Qwen rechecked on dev229 | **Promoted for Ripple.** gBench 6 of 6 on both the isolated port and the hub, both pairs healthy. Hub check: load 32.7 s, first token 8.49 s on 6,381 tokens, follow-up 0.48 s. Isolated speed: 30K prompt read 845 against 616 tok/s, decode the same (30.3 against 29.9). Qwen passed on dev229 (first token 3.81 s, about 148 tok/s). Lowest free VRAM 2.28 GiB per card, no spill | Native Ripple model and `ripple` tool and reasoning parsers (no plugin). Needs `LD_LIBRARY_PATH` set to the venv's `_rocm_sdk_core/lib` (otherwise the system ROCm 7.2 `libhsa` is loaded). `qwen3.8-27b-vllm` stays on dev229 (owner) |

Rollback: copy `<private tune folder>/promote-ripple034-before/vllm-profiles.json` back to `dsh/vllm-profiles.json`; the old launcher `vllm/start-ripple-rocm` is unchanged ([report](VLLM-034-RIPPLE-2026-11-30.md)).

## 2026-11-30 — Maya 1.1.86, Strata 0.2.23 and llama.cpp b12858 promoted (owner: "run engine updates for both servers")

Every engine was checked against upstream, and the candidates were researched first (release notes, the commit ranges and open issues). **vLLM:** the installed nightly `0.33.0rc1.dev229+g3966924d5.rocm72` is still the newest ROCm 7.2 wheel; 0.34.0 for ROCm 10.0 stays the owner's call (November 26). **SGLang:** the gfx1100 fork's head is still `f84475ccf593`. **Strata DeepSeek:** frozen (no upstream). **Kolibri:** pull request #32891 has not moved (`5f4d222898dd`, open). Every route below also passed the six shared gBench template and tool cases (`run_golden.py --engine-check`, 6 of 6 each, both chat-template pairs healthy), the first time that check ran here.

| Engine | From → to | Check | Result | What the new version changes |
|---|---|---|---|---|
| Maya (GLM, DeepSeek) | `53885cef8faf` (1.1.81) → `38f1b77fdf42` (v1.1.86; its `VERSION` file still reads 1.1.85; 227 commits) | Isolated build, parity tests on each card, provisional install, strict DSH read-tool check on both routes, then gBench | **Promoted.** Parity 17 of 18 on each card; `hip_prefill_fused_parity` fails as before (not blocking: production turns that path off). GLM: load 116 s, first token 35.6 s (37.1 on 1.1.81), decode 11.2 tok/s (10.8), follow-up 5.0 s from the cache. DeepSeek: load 83 s, first token 160.4 s (94.5), decode 7.1 tok/s (7.2), follow-up 5.1 s from the cache. The DeepSeek check ran right after two source builds had displaced the file cache (as on November 22, 169 s); its gBench warm-up later the same morning (load and a short answer) took 70 s. Not a reason to reject (under 3× and owner policy) | GLM: a fused DSA indexer for decode and prompts on CUDA only (#1231, #1337; not built for HIP), and `--prefill auto` retries against the measured expert pool instead of falling back to token by token (#1254). DeepSeek and Hy4: new defaults in the shared IQ matrix-vector kernels (two rows per warp for Q6_K/Q8_0, the IQ2_XXS gate/up pair; described upstream as bit-identical). A request with no messages or a template error now gets HTTP 400 (#1290). No setting renamed or removed; a new `maya-ling` build target. Nine reverts landed before the tag. Open upstream: the Hy4 DFly2 drafter crashes on gfx1100 (#1384); no route here runs Hy4 on Maya |
| Strata (Flash-Next, Inkling, Hy4-Flash) | `v0.2.22` `b28ca95e3e68` → `v0.2.23` `4560d0379348` (`strata` and `strata-inkling` 0.1.70 from source, `strata-hy4` 0.1.67) | Side-by-side speed run of both versions on each route (short prose and code, an agent turn of 10.9–13K tokens and its follow-up, a 41–48K-token prompt), then resealed and one strict DSH read-tool check per route through the hub, then gBench | **Promoted.** Flash-Next: the same speed. The first 0.2.23 run looked 6–19% slower on decode; a repeat of both versions gave code 146.0 against 145.1 tok/s, prose 102.3 against 102.2, the agent turn 238.8 against 237.4, and 0.2.23 with `STRATA_DOT_X4=0` the same (146.1), so upstream's AVX2 CPU-kernel regression (#7509) does not show here. Hy4-Flash: the same or faster (agent turn decode 129 against 69 tok/s on one run, prompts the same; its 48K request is past the 32K context and was refused on both, as before). **Inkling: DSpark is gone; DFlash 2 added (owner).** In 0.2.23 the HIP Inkling engine's only drafter is DFlash 2, read from a `dflash2.safetensors` file beside the model; without it the engine starts with no drafter (`--draft dspark` no longer brings DSpark back): agent-turn decode 57 against 92 tok/s on 0.2.22, follow-up 56 against 90. The owner chose "Download and test DFlash 2": Strata's own pinned copy (`strata-engine/Inkling-2-Mini-DFlash2` at `04ecd36faef7`, the pre-quantized mix, 551,600,700 bytes, SHA-256 `cf7dbb08…d387` as pinned in Strata's `inkling_family.py`) was tried first on a side server from a separate folder: agent turn 128 against 56 tok/s without a drafter (92 on 0.2.22 with DSpark), follow-up 130 against 58, prose 91 against 68, code 103 against 69, the 41K prompt 71 against 45; prompt reading the same; about 376 MiB of VRAM. No sign of upstream's gfx1100 DFlash 2 slowdown (#7358). The file now sits beside the model in `LLM-Models/Inkling-2-Mini-Strata`. Strict check: Flash-Next load 105 s, first token 4.2 s, about 178 tok/s on its 83-token answer, follow-up 3.3 s; Inkling without a drafter load 30 s, first token 3.5 s, about 58 tok/s, follow-up 0.32 s from the cache, and with DFlash 2 (rechecked, then gBench 6 of 6) load 31 s, first token 3.6 s, about 148 tok/s on its 134-token answer, follow-up 0.35 s from the cache; Hy4-Flash load 29 s, first token 10.2 s, about 80 tok/s, follow-up 0.78 s from the cache. No swap; lowest free VRAM 1.6 GiB per card | Inkling HIP engine largely rewritten: DFlash 2 ported to RDNA2/3 and the default (and only) drafter, native GGUF IQ1/IQ2/IQ3 expert decode, the 24 GB card reads pictures on the GPU. Qwen engine source: `STRATA_DOT_X4` on from 2 tokens per expert (#7075; upstream regression #7509 on plain-AVX2 CPUs, `STRATA_DOT_X4=0` restores it), a stage-buffer overrun fix. Hy4: only a reader for the new 16 KiB `.strata` layout. Server: Inkling slot routing (#7226, `STRATA_INKLING_KEEP_CHATS` on), engine crashes reported as engine faults (#7245). No sampling-default change. Build: `strata-inkling` still needs the hand link with `-no-pie` |
| llama.cpp (no route) | `b671865c7bd4` (b12782) → `bf062c60187c` (b12858, 76 commits) | Kernel tests (`test-backend-ops`, built separately from the same source and settings) on each card for flash attention, matrix multiply and expert matrix multiply; then a guarded side-server smoke on both cards with the retired Empero weights | **Promoted.** Kernel tests: flash attention 4,465 of 4,465, matrix multiply 2,815 of 2,815, expert matrix multiply 1,097 of 1,097, on each card; no kernel GPU message. Smoke: up in 48 s; arithmetic, a tool round trip and a code word in a 42,619-token prompt passed; prompt read 5,871 tok/s (5,842 on b12782), decode 83.3 (74.6); about 10.5 GB per card; no GPU error | Three default changes reach gfx1100: a new HIP `warp_reduce_sum` used in decode, norm and quantize kernels (#32215; summation order changes), few-row MMQ with WMMA for small batches, tuned on an RX 7900 XTX (#32224; not used for MoE), and flash-attention changes (indexed bias #33063, mma column grouping #32626). A HIP VMM infinite-loop fix (#33227), ADD_ID past 65,535 tokens (#33162). Server: `--json-schema` passed to chat parsing (#31862), Anthropic timings. Upstream ROCm CI green on b12858 (no gfx1100 runner; ROCm 10.0). Open: #33150 (repeated tokens with `-np 2` on gfx1201) |

**Inkling drafter (owner: "Download and test DFlash 2"):** kept, because it passed the strict check and gBench and is faster on agent turns than both no drafter and the old DSpark. To turn it off, move `dflash2.safetensors` out of the model folder (the engine then runs without a drafter); the file is not covered by the route's seal.

Rollback: Strata, copy the files in the promotion backup (`<private tune folder>/promote-0223-before`) back (the 0.2.22 build stays in `hardware/generated/strata-0222-2026-11-25/`); Maya, `rollback maya` with the stage `hardware/generated/daily-update/2026-11-30T-maya/`; llama.cpp, restore `llama-before.private.json` from the stage folder `hardware/generated/daily-update/2026-11-30T-llama-b12858/`.

## 2026-11-26 — llama.cpp b12782 promoted; the other engines current (owner: "run daily update")

Every engine was checked against upstream, and the candidates were researched first (three researchers, each followed by a fact-checker). **vLLM:** no newer ROCm 7.x build exists; the installed nightly `0.33.0rc1.dev229+g3966924d5.rocm72` is the last on the ROCm 7.2 index. vLLM 0.34.0 is published for ROCm 10.0 only (842 commits ahead); it needs a new ROCm user space in its own environment and a multi-gigabyte download, so it was not installed and is left to the owner. **SGLang:** the gfx1100 fork's head is still `f84475ccf593`. **Maya:** 1.1.81 (`53885cef8faf`) is current. **Strata:** no release after v0.2.22; the one commit on main since then only packages a library for the CUDA Docker image, and 0.2.23 is announced without a date. **Strata DeepSeek:** frozen (no upstream). **Kolibri:** pull request #32891 has not moved (open, conflicting, no review).

| Engine | From → to | Check | Result | What the new version changes |
|---|---|---|---|---|
| llama.cpp (no route) | `48ac7369600b` (b12738) → `b671865c7bd4` (b12782, 44 commits) | Kernel tests (`test-backend-ops`, built separately from the same source and settings) on each card for flash attention, matrix multiply and expert matrix multiply; then a guarded side-server smoke on both cards with the retired Empero weights | **Promoted.** Kernel tests: flash attention 4,370 of 4,370, matrix multiply 2,791 of 2,791, expert matrix multiply 1,087 of 1,087, on each card. Smoke: up in 49 s; arithmetic, a tool round trip and a code word in a 42,619-token prompt passed; prompt read 5,842 tok/s (5,685 on b12738), decode 74.6 (75.3); about 10.5 GB per card; no GPU error | The flash-attention data loading was rewritten for the mma and tile kernels (#32901; RDNA uses the tile kernel), and the ROCm abort that came with it (tile kernel on 576-wide heads with GQA ratio 2, #32960) was fixed in b12776 (#33045): the reason builds after b12738 were skipped on November 25. Upstream ROCm tests are green on b12782. Also 64-bit matrix offsets (#33044), a HIP concat fix for very large tensors (#33006), a fused MoE weight-norm kernel (#32943), BF16 inputs to matrix multiply (#32533) and Hy4-Flash model support (#32960). No server or tool-calling code changed. Open upstream issues to watch if a route moves to this build: #33132 (multi-GPU with `--override-tensor` slower, fix #33142 open) and #33126 (lower draft acceptance with MTP) |

Rollback: llama.cpp, restore `llama-before.private.json` from the stage folder `hardware/generated/daily-update/2026-11-26T-llama-b12782/`.

## 2026-11-25 — Strata 0.2.22, Maya 1.1.81 and llama.cpp b12738 promoted (owner: "Run daily update today")

Every engine was checked against upstream. vLLM and SGLang are current. Strata, Maya and llama.cpp had new releases. Strata DeepSeek has no upstream any more: the engine was deleted from Strata on November 11, so `13eedf552417` stays. Release notes, commits and open issues were researched first (three researchers, each followed by a fact-checker); then each update was built in a fresh stage folder, gated, and promoted by policy.

| Engine | From → to | Check | Result | What the new version changes |
|---|---|---|---|---|
| Strata (Flash-Next, two-card Inkling, Hy4-Flash) | `v0.2.21.1` `2af30ccaa072` → `v0.2.22` `b28ca95e3e68` (`strata` and `strata-inkling` 0.1.69, `strata-hy4` 0.1.67) | Side-by-side speed run of both versions on each route (short prose and code, an agent turn of 10.9–13K tokens and its follow-up, a 41–48K-token prompt), then resealed and one strict DSH read-tool check per route through the hub | **Promoted.** Side-by-side (the requests send `temperature: 0`), within run-to-run variation: Flash-Next decode 102/151 against 103/146 tok/s (prose/code), 47.7K prompt read at 4,124 against 4,132 tok/s; Inkling 64/74 on both, 13K agent prompt 5.8 s on both, follow-up first token 0.34/0.33 s (its short follow-up answer decoded at 72 against 90 tok/s); Hy4-Flash 42.6/46.3 against 40.5/44.6, 10.9K agent prompt 13.2 against 13.1 s (its 47.7K request is past the 32K context and was refused on both versions). Strict check: Flash-Next load 146 s, first token 4.4 s, decode 90.5 tok/s in the engine log (138.9 on November 24, see the last column), no cache reuse on the follow-up, as before; Inkling load 33 s, first token 3.8 s, follow-up 0.42 s from the prompt cache; Hy4-Flash load 28 s, first token 10.3 s, follow-up 0.84 s from the cache. No swap; lowest free VRAM 1.6 GiB per card | No change to the HIP engine code of any of the three binaries; an opt-in `STRATA_SPLIT_LEND_RESERVE` switch (off by default); serve-layer fixes (the ready timeout is now an inactivity timer, a `/v1/responses` keep-alive, Inkling tool results carry the tool name, reasoning-effort precedence). Inkling requests that name no sampling also moved from greedy to temperature 1.0 (upstream #7092). **Behaviour change (upstream #7070):** with MTP on, a Flash-Next request that names no sampling no longer runs greedy; it gets the model card's sampling (instruct: temperature 0.7, top_p 0.8, top_k 20, presence penalty 1.5). On the hub check decode fell to about 90 tok/s in the engine log (draft acceptance 60 of 63). A side-server test on 0.2.22 confirmed the cause: the same 13.7K-token prompt decoded at 51–57 tok/s with no sampling settings and at 94–103 tok/s with `temperature: 0` (three requests each, alternated; draft acceptance similar). Requests that send `temperature` are unaffected; a `sampling` block in the route config brings back the old default. Not a reason to reject under the owner's policy. **Greedy restored (owner: "Yes, restore greedy"):** the owner then had greedy restored as the route default (a `"sampling": {"temperature": 0}` block in the route config, resealed); the strict hub recheck after it: load 119 s, 6,335-token prompt first token 4.5 s, 84 answer tokens at 139.0 tok/s in the engine log (138.9 on November 24), drafts accepted 60 of 66, lowest free VRAM 1.65 GiB per card. Requests that set their own sampling still get it |
| Maya (GLM, DeepSeek) | `1530120a124e` (1.1.78) → `53885cef8faf` (1.1.81 plus two README-only commits) | Isolated build, parity tests on each card, provisional install, strict DSH read-tool check on both routes | **Promoted.** Parity 17 of 18 on each card; `hip_prefill_fused_parity` fails as before (not blocking: production turns that path off). DeepSeek: load 75 s, first token 94.5 s (70.4 s on 1.1.78), decode 7.2 tok/s (6.6), follow-up 5.7 s from the cache. GLM: load 167 s, first token 37.1 s (35.9), decode 10.8 (11.1), follow-up 5.2 s from the cache. The DeepSeek engine source did not change, so the slower first prompt (and slower load) most likely comes from a cold file cache; not a reason to reject (owner policy) | No HIP, DeepSeek or KV-cache change. `MAYA_GLM_NO_REUSE` is now read as a true/false switch; re-running setup keeps the thinking budget; the tool-loop guard also catches repeated rounds of 13–100 calls; a wider GLM CPU-lane calibration sample (inert while the saved timing stays); NUMA warnings |
| llama.cpp (no route) | `d141011c2578` (b12681) → `48ac7369600b` (b12738, 57 commits) | Guarded side-server smoke on both cards with the retired Empero weights | **Promoted.** Answers, a tool round trip and a 42,619-token prompt passed: prompt read 5,685 tok/s (5,664 on b12681), decode 75.3 (73.7) | Server prompt-cache fixes; named `tool_choice` and `allowed_tools` now honoured (invalid ones return errors); async host-input copies and a fused norm/rope kernel in the shared CUDA/HIP code. Builds after b12738 were skipped on purpose: they rewrite the flash-attention loading that RDNA3 uses, and one of them turned upstream ROCm CI red. The Kolibri pull request (#32891) has not moved |

Rollback: Strata, copy the files in the promotion backup (kept on the server, outside the repo) back (the 0.2.21.1 package stays in `hardware/generated/strata-0221-2026-11-24/`); Maya, `rollback maya` with the stage `hardware/generated/daily-update/2026-11-25T-maya/`; llama.cpp, restore `llama-before.private.json` from `hardware/generated/daily-update/2026-11-25T-llama-b12738/`.

## 2026-11-24 (evening) — Strata 0.2.21.1 and Maya 1.1.78 promoted (owner: "update the engines to the latest version")

Researched first (release notes and open issues), then built in fresh stage folders, compared or gated, and promoted by policy. vLLM, SGLang and the frozen Strata DeepSeek were not rechecked in this pass.

| Engine | From → to | Check | Result | What the new version changes |
|---|---|---|---|---|
| Strata (Flash-Next, two-card Inkling) | `v0.2.20` `a34979fc94f3` (engines 0.1.66) → `v0.2.21.1` `2af30ccaa072` (engines 0.1.67) | Side-by-side speed run on the same request set (short prose and code, a 12.9K-token agent turn and its follow-up, a 47.7K-token prompt), then resealed and one strict DSH read-tool check per route through the hub | **Promoted.** Flash-Next: the same speed within run-to-run variation (47.7K prompt read 4,137 against 4,148 tok/s); strict check first token 4.1 s, prompt read 1,548 tok/s, decode 173 tok/s, load 178 s from a cold file cache. Inkling: the 13K agent prompt reads in 5.8 s against 7.7 s; the follow-up turn reuses the prompt cache (first token 0.33 s) where 0.2.20 returned no tokens on it; code decode 72 against 66 tok/s, a long answer 44 against 31; strict check first token 3.7 s, prompt read 2,115 tok/s, decode 97 tok/s | Hy4-Flash on several cards over HIP, the RAM budget fix, Inkling expert-plan changes, the adaptive-mid path off on HIP. Build note: `strata-inkling` still needs a hand link with `-no-pie`; 0.2.21 adds `libstrata_quant.a` to that link (the build script now reuses CMake's own link line) |
| Maya | `f9a053dcb5a9` (1.1.73) → `1530120a124e` (1.1.78 plus four README-only commits) | Isolated build, provisional install, strict DSH read-tool check on both routes | **Promoted.** DeepSeek: load 57 s, first token 70.4 s (prompt read 92 tok/s against 37), decode 6.6 tok/s. GLM: load 153 s, first token 35.9 s (170 against 190 tok/s), decode 11.1 against 12.9 tok/s, a minor slowdown that is not a reason to reject (owner policy) | Decode gains on gfx1100, a DeepSeek router GPU-fault fix, tool calls inside thinking, GLM releases about 6.4 GB of RAM after load, `MAYA_GLM_SAME_ANSWERS` on by default (slightly slower prompts, different wording), `STRATA_*` settings renamed `MAYA_*` (old names still read) |

Rollback: Strata, copy the files in the promotion backup (`<private tune folder>/promote-0221-before`, the 0.2.20 package stays in `hardware/generated/strata-0220-2026-11-23/`); Maya, `rollback maya` with the stage `hardware/generated/daily-update/2026-11-24T-maya/`.

## 2026-11-24 — llama.cpp b12681 promoted (no enabled route uses it)

Upstream check (llama.cpp only, at the owner's request): master was 90 commits past the installed `1fb8a269603b`, and the newest build tag, b12681 (`d141011c2578`), 52. Kolibri 1.1's pull request (#32891) had not moved from `5f4d222898dd`. It is still open and conflicting with no review, so `kolibri-1.1-iq4_xs` stays on its own pin. The other engines were not checked in this pass.

| Engine | From → to | Check | Result | What the new version changes (researched before install) |
|---|---|---|---|---|
| llama.cpp | `1fb8a269603b` → `d141011c2578` (b12681, 52 commits) | No enabled route uses the installed build, so there was no strict hub check. Instead: a guarded side-server smoke on both cards with the retired Empero Qwen3.8-35B-A3B IQ4_XS weights (65,536 context, plain `llama-server`, not router mode) | **Promoted.** Up in 55 s; arithmetic right; one well-formed tool call, and the tool result used correctly; code word found in a 42,619-token prompt (prompt read 5,664 tok/s, decode 74 tok/s); about 10 GB per card; no GPU error. | Little for these cards. The one kernel change that runs on gfx1100 (#31669, replay for gated delta net state) acts only with a draft model or MTP on Qwen3.5-style and KDA models, none of which is served. Tool-call parsing changed: token-aware parsing in several parsers (#29307), a lazy grammar for bare-JSON tool calls (#32497), and Inkling 2 parser and tokenizer fixes (#32833, #32799). Clearing the KV cache now uses a device memset (#32574). Router-mode model events were reworked (#32398). Fixes for CDNA3, few-row MMQ, WebGPU, Metal and OpenCL do not apply here. |

The next route placed on this build gets its own strict check, which also covers router mode. To roll back, restore `llama-before.private.json` from the stage folder `hardware/generated/daily-update/2026-11-24T-llama-b12681/`.

## 2026-11-23 — Strata 0.2.20 for Flash-Next and Inkling; the RDNA3 fork deleted

Upstream Strata 0.2.20 (`a34979fc94f3`, engines 0.1.66) was built from source in a fresh stage folder and sealed; Flash-Next and the two-card Inkling passed the strict tool check and were promoted. The owner then had 0.2.20 replace the RDNA3 fork under the main Flash-Next name, and the fork tree and the 0.2.19 build were deleted: there is no fork rollback, and the November 22 note below that Strata shows as behind upstream no longer applies. Four routes were retired the same day, including the last llama.cpp routes, so a llama.cpp update has no route to check until one is added. [Report](STRATA-0219-RESEARCH-2026-11-22.md)

## 2026-11-22 (later) — manual update: llama.cpp, Maya 1.1.73 and the Flash-Next engine promoted

Upstream check: llama.cpp, Maya and the Strata RDNA3 fork were behind and ComfyUI had a new release (0.46.0); vLLM and SGLang were current; Strata DeepSeek stays frozen; the Inkling route's llama.cpp branch had not moved. Changes were researched before install. **New owner rule that day: use the latest version best supported on these RDNA3 cards, not simply the newest release.**

| Engine | From → to | Routes checked | Result | What the new version changes (researched before install) |
|---|---|---|---|---|
| llama.cpp | `19bc41dbb41e` → `1fb8a269603b` (7 commits) | empero | **Promoted.** Bare marker. Load 47 s; tool steps 2.5 s (first token 2.1 s) and 0.3 s, unchanged. | Nothing in the AMD code path: two Vulkan fixes, one OpenCL addition, two models not used here, a batch cap for non-causal models, and `reasoning_effort: none` now reaching templates that support it. Upstream's speed and memory work for Inkling 2 Mini is still unmerged, so that route stays on its pinned branch. |
| Maya | `c89ebef32cdb` → `f9a053dcb5a9` (1.1.65 → 1.1.73, 383 commits) | deepseek-v4.1-flash-1017-maya-unsloth-q1, glm-5.3-flash-maya | **Promoted.** Both bare markers. DeepSeek: load 69 s, first token 169 s and 5.6 s. GLM: load 191 s, first token 31.5 s and 4.1 s. | Two fixes for two AMD cards on DeepSeek (peer buffers that the other card could not see on gfx1100; a hang when the expert cache is on), GLM expert-tier fixes (wrong weights after a double promotion, a drafting stall), the VRAM reserve held for the whole run, and new engines for Hy4-Flash and Inkling 2 Mini that are not used here. |
| Strata (Flash-Next, RDNA3 fork) | `8b01b0c8512d` → `238d6a79966c` (fork branch `rows2-20261116`, 1 commit) | qwen3.8-flash-next-iq3_xxs | **Installed.** Bare marker. Load 164 s; first token 10.8 s and 4.0 s (87 s; 8.4 s and 3.5 s before). | The fork author's stated production build for two RX 7900 XTX. Its one commit adds an optional start-up table of two-card thresholds and changes nothing unless a table is supplied; none is. The fork's `main` head (7 more commits, mostly Windows fixes plus two error-path changes its author has not yet put through the regression suite) was not taken. |

**DeepSeek on the new Maya, after promotion:** upstream has one report of a hang on two Radeon cards with a prompt over 8,192 tokens followed by a warm turn. Checked here through the hub: a 9,671-token prompt answered in 111 s including the load, all three hidden codes right, and the follow-up turn in 2.8 s. The slow first token in the gate (169 s; 71–94 s on earlier days) came right after builds and a large download had displaced the file cache, as on November 16; it was not remeasured warm. The Flash-Next load time (164 s) was taken while a 130 GB download was running and is not a comparison.

**Two fault holds, both the operator's mistakes, no GPU fault in either.**
1. The llama.cpp GPU stage was started while Maya was still compiling. The CPU reached the guard's 100 °C limit and the guard latched the hold. The compile alone had the cores at 90–94 °C; alone, the GPU stage later ran at 44–46 °C.
2. After the owner released that hold, the stage was rerun in the same folder, which still held the interrupted run's stop marker. The stage's watchdog exited at once, which the guard treats as a fault.

Each time the stage had already switched the llama.cpp pin; it was put back to the last qualified build before anything else. The owner released both holds (archived as `GPU-LOCK.released-20261122T080135Z` and `…T080358Z`). Every later stage used a new folder, with no build running and the CPU at or below 60 °C before the start.

**Harness fix.** Two checks (one on November 21, one on November 22) failed with a correct answer from the model because `durable()` in `hardware/daily-update/prevention_guard.py` used one temporary file name per process while two threads wrote the same progress file. The name now includes the thread; a new unit test (`hardware/test_durable_threads.py`) fails on the old code (5 of 6 threads) and passes on the new.

**Not done in this run:** ComfyUI 0.46.0 (researched: no AMD-specific change; the seven workflows still need rerunning on it). No kernel fault at any point. Evidence: `hardware/generated/daily-update/2026-11-22T-llama/`, `2026-11-22T-maya2/`, `2026-11-22T-strata-rows2/` and `2026-11-22T-strata-rows2-gate/`; the interrupted attempts are in `2026-11-22T-daily/` and `2026-11-22T-maya/`.

## 2026-11-22 — Inkling route moved to the RDNA3 llama.cpp branch (owner decision)

Not an upstream update: the owner chose to run `inkling-2-mini-q8` on `GodGMN/llama.cpp`, branch `inkling-rdna3`, a third-party branch tuned for the RX 7900 XTX, after a trial the same night ([report](INKLING-2-MINI-2026-11-21.md#november-22-the-route-moved-to-a-build-tuned-for-this-card-owner-decision)).

| Engine | From → to | Routes checked | Result | What the branch changes (researched before install) |
|---|---|---|---|---|
| llama.cpp (Inkling route only) | upstream `19bc41dbb41e` → branch `cb0e469607c1` | inkling-2-mini-q8, empero | **Installed for this route.** Strict tool check passed, bare marker; first token 5.0 s on 7,600 tokens (12.4 s before), decode 43 tok/s (26), load 49 s. `empero`, still on upstream, passed. | Gains: fused GPU kernels for Inkling's small operations (about 7,650 → 3,000 kernel launches per token by its author's count) and the attention bias computed in-kernel, which removes a 3 GB compute buffer. Losses: output is not identical between identical runs; it is third-party code based on upstream from November 20, so later upstream fixes are absent. |

**From now on upstream llama.cpp updates do not reach this route** (`manual_runtime_pin`); it is updated by hand from the branch's repository. A first attempt at the check stopped on a progress-file rename error inside the test harness with a correct answer from the model; the rerun passed. No kernel fault, no hold. Evidence: `hardware/generated/daily-update/2026-11-22T-inkling-rdna3b/`.

## 2026-11-21 — manual update: llama.cpp promoted; Inkling 2 Mini route added (owner request)

The owner asked for the backend to support Inkling 2 Mini. Upstream check: llama.cpp was 159 commits behind and had merged support for the model on November 20 and 21. Other engines were not checked in this run. Researched before install, as the last column records.

| Engine | From → to | Routes checked | Result | What the new version changes (researched before install) |
|---|---|---|---|---|
| llama.cpp | `9581154a2250` → `19bc41dbb41e` (159 commits) | empero, inkling-2-mini-q8 (new) | **Promoted.** `empero`: bare marker, load 47 s, tool steps 2.5 s (first token 2.1 s) and 0.3 s, unchanged. `inkling-2-mini-q8`: bare marker three times, load 49 s, first token 12.4 s on a 7,594-token prompt. | Inkling 2 Mini (looped layout) and its fix; per-expert scale tensors applied automatically; a NaN that persisted in recurrent state fixed; 64-bit offsets in the quantized matrix multiply; rewritten expert-selection kernel, with no RX 7900 figures upstream; grammar and slot-cache fixes in the server. Upstream's CI fails one gated-delta test on another Radeon; that test passes on both cards here. |

Pre-flight before the guarded stage: backend op tests on both cards, 84 of 84 (gated delta) and 1,077 of 1,077 (expert matrix multiply). In later rechecks that day `empero` wrapped the correct marker in a sentence twice out of six checks, on identical requests; the build was not changed. The Inkling route runs with graph capture off because the ROCm 7.2.3 runtime leaks VRAM on every graph update. No kernel fault and no hold. Unsloth's own llama.cpp build was researched and not installed. Evidence: `hardware/generated/daily-update/2026-11-21T-inkling/` and `2026-11-21T-inkling-gate*/`. [Report](INKLING-2-MINI-2026-11-21.md)

## 2026-11-18 — one free-RAM floor for loading (owner decision; not an engine update)

No engine changed. The memory guards now admit every model load on the 1 GiB host reserve alone, with no per-model available-RAM figure. Unit tests pass (662 and 62). One short request each through the hub: Flash-Next 65 s, DeepSeek Q1 on Maya 225 s, GLM on Maya 165 s, DeepSeek Q1 on Strata 84 s, all answered; no hold, no kernel fault. A switch straight from Flash-Next to Maya was refused twice by the single-read VRAM check; that check now waits up to 15 s for the release (fixed the same day; in the first retest it passed, and the load then stopped on the whole-card headroom check because a game was using the display card). Verified later the same day with the display card free: Flash-Next 98 s, then straight to DeepSeek Q1 on Maya 77 s, then straight back to Flash-Next 148 s, all answered; no hold, no kernel fault. [Guard policy](RESOURCE-GUARDS-2026-11-03.md#november-18-2026-one-free-ram-floor-for-loading-owner-decision)

## 2026-11-17 — Flash-Next moved to the Strata RDNA3 fork (owner decision)

Not an upstream update: the owner chose to run `qwen3.8-flash-next-iq3_xxs` only on `nicejunjie/Strata-rdna3`, a fork of Strata tuned for the RX 7900 XTX, after a side-by-side test the same day ([report](STRATA-RDNA3-FORK-TEST-2026-11-17.md)).

| Engine | From → to | Routes checked | Result | What the fork changes (researched before install) |
|---|---|---|---|---|
| Strata (Flash-Next) | Strata 0.2.15 `c77572806996` → RDNA3 fork `8b01b0c8512d` (engine 0.1.49.1) | qwen3.8-flash-next-iq3_xxs | **Installed.** Strict tool gate passed, bare marker; first token 5.8 s and 5.0 s (5.1 s and 4.3 s before), load 87 s. Public suite 166 of 216 (167 before). | Gains: two-card tensor-parallel decode and RDNA3 kernels (rocWMMA, fused draft paths), measured here at 2.4–2.6× the decode speed. Losses: it is based on engine 0.1.49, so it lacks upstream's separate prompt-reading kernels from 0.2.14 (prompt reading is 14–49% slower than the tuned 0.2.15 build) and upstream's server fixes since then; it needs a 24 GiB expert RAM budget to read prompts acceptably, and its server thinks by default (turned off in the profile). |

The memory guard gained the tier `64gb-qwen-v1` for this (owner approved). **From now on the update check shows Strata as behind upstream; that is expected and upstream Strata must not be installed over the fork.** Updates for this route come from the fork's repository, checked by hand. Strata DeepSeek is a separate tree and is not affected. No kernel fault, no hold. Evidence: `hardware/generated/daily-update/2026-11-17T-strata-fork/` and `results/strata-rdna3-fork-installed-2026-11-17.json`.

### Later on 2026-11-17: no fixed expert RAM budget for Flash-Next (owner decision)

Not an engine update. The owner asked for the NVIDIA server's RAM policy on this route. `--resident-budget-gib 24` was removed and the memory guard gained the mode `all-off-card`. Strict tool gate passed, bare marker, first token 8.4 s and 3.5 s, load 87 s. Agent turn 8.9 → 7.7 s, long prompt 36.5 → 26.3 s, public suite 169 of 216 (166 before). The first gate attempt was started while the hub still had the model loaded; the guard refused and latched `GPU-LOCK` with no kernel fault. The owner released it and the gate was rerun with the hub idle. Evidence: `hardware/generated/daily-update/2026-11-17T-strata-ramall2/` and `results/strata-flash-next-all-off-card-2026-11-17.json` ([report](STRATA-RDNA3-FORK-TEST-2026-11-17.md)).

## 2026-11-16 (evening) — manual update: llama.cpp, Strata 0.2.15, Maya and ComfyUI 0.45.5 promoted

Upstream check that evening: llama.cpp, Strata and Maya were behind and ComfyUI had a new release; vLLM and SGLang were current; Strata DeepSeek stays frozen. The server had been shut down cleanly from 02:23 to 21:52 (no GPU fault in the previous boot's kernel log, no hold). Changes were researched before install, as the last column records.

| Engine | From → to | Routes checked | Result | What the new version changes (researched before install) |
|---|---|---|---|---|
| llama.cpp | `a946eb541a6d` → `9581154a2250` (32 commits) | empero | **Promoted.** Bare marker. Load 50 s; tool steps 2.7 s (first token 2.2 s) and 0.3 s, unchanged. | Fix for an abort in the mixture-of-experts matrix multiply on AMD cards (odd column counts), the path `empero` uses. Faster KV-cell cleanup when a sequence is removed. The server moved to a new batch API. `--tensor-split` accepts as many entries as there are devices. The rest is other backends, new audio and vision models and the web UI. |
| Strata | `baf16363b440` → `c77572806996` (release 0.2.15, 45 commits) | qwen3.8-flash-next-iq3_xxs | **Promoted.** Bare marker. First token 7.0 s and 6.3 s, unchanged; load 135 s cold. | Almost all app, installer and Terminal fixes; upstream's engine packages stay at the 0.2.14 build. Server: a boolean tool argument written `True`/`False` is treated as a boolean; a stop refuses new requests while the engine closes. |
| Maya | `c81fab6c9d63` → `c89ebef32cdb` (10 commits) | deepseek-v4.1-flash-1017-maya-unsloth-q1, glm-5.3-flash-maya | **Promoted.** Both bare markers. See the timing note below. | DeepSeek: after a stop during prompt reading, the next turn takes its conversation back correctly. An opt-in cap on parallel requests (`MAYA_PAR_MAX`). Setup counts AMD cards in its model recommendation. The rest is docs and tests. |
| ComfyUI | 0.45.4 → 0.45.5 (3 commits) | seven saved workflows | **Promoted.** All seven succeeded through the production launcher. | One partner-node change (partner nodes are disabled on this server) and workflow templates 0.11.109 → 0.11.110. Nothing functional changes here. |

**Maya timing note.** The gate ran minutes after the restart and was slow: DeepSeek first token 148 s and 5.5 s, GLM 87 s and 12.8 s (the day before: 94 s and 5.3 s, 31 s and 4.0 s). A second short check of the same promoted build, run right after, gave DeepSeek 71 s and 5.6 s and GLM 32 s and 4.3 s. The first result was a cold file cache, not a regression.

**ComfyUI 0.45.5** was set up as another side-by-side checkout sharing the Python environment, as on November 15. Re-run on it: H3 Image text-to-image (109 s) and edit (136 s), FLUX text-to-image (94 s) and edit (42 s), Qwen-Image (92 s), default H3 video in two-card mode (137 s) and H3 native-32B video (145 s). Both videos decode fully. The 0.45.4 checkout is kept; the previous selection is saved in `graphics/runtime-versions.json` under `selection_before_0_45_5`. The new outputs are in `graphics/samples/`.

No kernel fault and no hold in any stage. The 216-item suite and the speed table were not rerun. Evidence: `hardware/generated/daily-update/2026-11-16T-evening/` and `2026-11-16T-maya-recheck/`.

## 2026-11-16 — manual update: llama.cpp `a946eb541a6d` promoted

Upstream check after midnight: llama.cpp was 2 commits behind; vLLM, SGLang, Strata and Maya were current, ComfyUI 0.45.4 is the newest release, and Strata DeepSeek stays frozen. Researched before install: one commit fixes a mixture-of-experts regression on HIP in the quantized matrix-multiply code (`mmq.cuh`), which is the path the `empero` route uses; the other makes the server answer a `reasoning_effort` level the chat template rejects with HTTP 400.

| Engine | From → to | Routes checked | Result |
|---|---|---|---|
| llama.cpp | `9fba51d2c9a1` → `a946eb541a6d` (2 commits) | empero | **Promoted.** Strict tool gate passed first time, bare marker. Load 48 s; tool steps 2.7 s (first token 2.2 s) and 0.4 s, unchanged. No kernel fault, no hold. |

Whether the regression that the HIP fix addresses was present in the build installed on November 15 was not checked; the short tool check showed the same timings before and after, and decode speed was not remeasured. Evidence: `hardware/generated/daily-update/2026-11-16T-manual/`.

## 2026-11-15 — manual update: llama.cpp, Strata and Maya 1.1.65 promoted; Strata DeepSeek frozen upstream

Upstream check that evening: llama.cpp, Strata and Maya were behind; vLLM and SGLang were current. From this run on, the owner asked that the newer version's bug fixes and performance changes be researched before any install; the findings are in the last column. Each engine got an isolated build and one guarded stage. The server had been shut down cleanly from 03:07 to 21:07 that day (no GPU fault in the previous boot's kernel log, no hold).

| Engine | From → to | Routes checked | Result | What the new version changes (researched before install) |
|---|---|---|---|---|
| llama.cpp | `ded522f83045` → `9fba51d2c9a1` (56 commits) | empero | **Promoted.** Strict tool gate passed first time, bare marker. Load 49 s; tool steps 2.7 s (first token 2.3 s) and 0.3 s, unchanged. | Server: connection reuse after streamed responses fixed, empty stop strings ignored, slot scheduler refactored with a running prompt hash. Lower chat-template rendering cost. AMD path: the warp-sync primitives shared by CUDA and HIP were refactored and the softmax kernel changed. New model support: Inkling 2, MiniMax-M3.1, DFlash2 for Ripple-65B. |
| Strata | `13eedf552417` → `baf16363b440` (742 commits, release 0.2.14) | qwen3.8-flash-next-iq3_xxs | **Promoted.** Bare marker. First tool step 8.2 s (first token 7.1 s, was 8.4 s); second step 6.6 s (first token 6.3 s, was 7.8 s). Load 110 s against 67 s, the first load after a restart with a cold file cache. | Prompt reading moved from llama.cpp's kernels to Strata's own on AMD and NVIDIA; upstream measured shorter prompts faster on a Radeon R9700 under Linux and says answers can differ in some words. Upstream known problems on Radeon under Linux: driver pauses of 115–810 ms and one stalled start with a card reset on the R9700. Nothing upstream was measured on an RX 7900. |
| Maya | `c5842c5e5be0` (1.1.61) → `c81fab6c9d63` (1.1.65, 124 commits) | deepseek-v4.1-flash-1017-maya-unsloth-q1, glm-5.3-flash-maya | **Promoted.** Both bare markers. DeepSeek: load 137 s, first token 94 s and 5.3 s (was 94 s and 6.0 s). GLM: load 161 s, first token 31 s and 4.0 s, unchanged. | Mostly pairing an AMD APU with an NVIDIA card, which does not apply here. Relevant: an answer stopped by a GPU fault is now reported as an error (HTTP 422 `engine_error`) instead of "length"; GLM on Linux AMD cards no longer finds zero expert slots after the budget check; a DeepSeek multi-GPU decode fix worth 4–5% for its reporters. |
| Strata DeepSeek | stays at `13eedf552417` | none | **Not updated: no newer engine exists.** | Upstream removed the DeepSeek engine from the Strata repository on November 11 (sources, tests and build scripts are absent at `baf16363b440`) and froze its packages. |

No kernel fault and no hold in any stage. The Strata timing change is from one short check, not a benchmark. The 216-item suite was rerun on the new Strata build the same evening: 164 of 216, the same score as on the previous build (157 items right in both, 7 only in each), no request error, no fault, 54.3 tok/s against 53.6 on the same items. The suite was not rerun for llama.cpp or Maya, and the speed table was not remeasured. **Strata DeepSeek is frozen:** by the owner's decision of November 15 the route stays in service on its last build. It runs from its own source tree and binary, so the Strata update did not touch it. The upstream check will keep reporting it as behind, because it compares against the head of a repository that no longer contains the engine; that is expected and is not an available update. Evidence: `hardware/generated/daily-update/2026-11-15T-manual/`.

## 2026-11-13 (afternoon) — manual update: llama.cpp `ded522f83045` promoted

Upstream check that afternoon: llama.cpp was 5 commits behind; vLLM, SGLang, Strata, Maya and Strata DeepSeek were current. Installed by hand at the owner's request with an isolated build and one guarded stage.

| Engine | From → to | Routes checked | Result |
|---|---|---|---|
| llama.cpp | `9daa0aa22b8a` → `ded522f83045` (5 commits) | empero | **Promoted.** Strict tool gate passed on the first stage: bare marker. Load 48 s. First tool step 2.7 s (first token 2.2 s on a 6,431-token prompt), second step 0.3 s. No kernel fault, no hold. |

One of the five commits touches the AMD GPU path (a retune of the quantized matrix-multiply configuration table for older GCN cards); the rest are a Hexagon backend addition, a Python requirements fix, a CI timeout change and a web-UI package setting. The short-check timings match the morning build. Evidence: `hardware/generated/daily-update/2026-11-13T-manual-4/`.

## 2026-11-13 — llama.cpp 1.0.0 promoted at `9daa0aa22b8a` on the third stage, after two strict-gate failures

Upstream released v1.0.0 that morning; the other five engines were current. Two separate builds and guarded stages of upstream head `fe14cad51bbf` (17 commits past `892b40b9101b`, three past the v1.0.0 tag).

| Attempt | Build | Load | Tool step 1 | Tool step 2 | Final answer | Result |
|---|---|---:|---:|---:|---|---|
| 1 | ok | 49 s | 2.7 s (first token 2.3 s, 6,425-token prompt) | 0.5 s | correct marker, wrapped in "The marker is:" and a code block | **Failed gate; rolled back** |
| 2 | ok | — | completed | completed | correct marker, wrapped in "The marker is:" and inline code | **Failed gate; rolled back** |
| 3 (`9daa0aa22b8a`) | ok | 48 s | 2.6 s (first token 2.1 s, 6,431-token prompt) | 0.3 s | bare marker | **Passed the strict gate; promoted** |

The engine itself worked both times: one correct `read` tool call, matching call ids, the right marker, no kernel fault, no hold. The gate failed because it requires the bare marker as the whole answer, which the three earlier builds (November 9, 11, 12) gave. The route samples at temperature 0.6 with no fixed seed, so wording can vary; two wrapped answers out of two on the new build against none out of three before suggests a change in the model's output but does not prove one. Among the 17 commits, the ones that could change this MoE model's output are the MoE-cache refactor in the graph code, the grammar-matching rewrite and the BF16 RMS-norm change. Not bisected.

The owner then chose to promote anyway. The third stage was set up to accept a wrapped but correct marker, with every other part of the gate unchanged. The relaxation was not needed: upstream had moved by one unrelated commit (a Hexagon backend change) to `9daa0aa22b8a`, and on that build the model answered with the bare marker, so the strict gate passed as written. With one bare answer in three on 1.0.0, the two failures look like wording variation at temperature 0.6, not a break; whether 1.0.0 makes the wrapped wording more likely than before is not settled by three samples. llama.cpp is on `9daa0aa22b8a` (18 commits past `892b40b9101b`). Evidence: `hardware/generated/daily-update/2026-11-13T-manual/`, `2026-11-13T-manual-2/` and `2026-11-13T-manual-3/`.

## 2026-11-12 — manual update: llama.cpp, Strata and Strata DeepSeek promoted

Installed by hand at the owner's request after an upstream check the same afternoon; vLLM, SGLang and Maya were current. One engine at a time, each with its own isolated build and guarded stage.

| Engine | From → to | Routes checked | Result |
|---|---|---|---|
| llama.cpp | `cb44fdb1892e` → `892b40b9101b` (46 commits) | empero | **Promoted.** Load 47 s. Both tool steps completed: first token 2.1 s on a 6,425-token prompt, second step 0.3 s. No kernel fault. |
| Strata | `c1ff07f1a181` → `13eedf552417` (8 commits) | Flash Next | **Promoted.** Load 68 s. Both tool steps completed in 9.6 s and 8.1 s. No kernel fault. |
| Strata DeepSeek | `c1ff07f1a181` → `13eedf552417` | Strata DeepSeek | **Promoted**, with the RAM store still off (`--ssd-cache 0`). Parity passed except the same marginal row as before, `IQ3_XXS wmma vs scalar y` 3.14e-3 vs 3e-3. Load 83 s. First tool step 83.2 s (first token 58.9 s on a 6,338-token prompt, 107 tokens), second step 12.3 s. No NaN, no kernel fault. |

The Strata update includes three fixes for a read past the end of a row-id table in kernels borrowed from llama.cpp, one of them in the DeepSeek draft step. Whether that bug was behind the NaN faults seen with the RAM store on is not known; the store stays off. Evidence: `hardware/generated/daily-update/2026-11-12T-manual/`.

## 2026-11-12 — manual update: Maya 1.1.61 promoted

Installed by hand at the owner's request, after the rerun below. Six upstream commits: releases 1.1.60 and 1.1.61, which change the DeepSeek GPU kernels, the GLM fast path and the EXL3 decode.

| Engine | From → to | Routes checked | Result |
|---|---|---|---|
| Maya | `6fba6be98125` (1.1.59) → `c5842c5e5be0` (1.1.61) | Maya DeepSeek, GLM | **Promoted.** Parity 34/36, the same `hip_prefill_fused_parity` failure on both cards. Maya DeepSeek: load 148 s; first tool step 110.5 s (first token 94.3 s on a 6,326-token prompt, 104 tokens), second step 8.3 s (was 33.3 s). GLM: load 120 s; first tool step 35.6 s, second step 5.0 s. No owned swap. No GPU page fault, reset or hold; the guard passed with its cgroups empty. |

Evidence: `hardware/generated/daily-update/2026-11-12T-manual/`.

## 2026-11-12 — Maya `6fba6be98125` rerun: passed and promoted

Rerun of the candidate that faulted on November 11, at the owner's request. Same procedure and same revision: a fresh isolated build, then one guarded stage.

| Engine | From → to | Routes checked | Result |
|---|---|---|---|
| Maya | `00655481ce2b` (1.1.57) → `6fba6be98125` (1.1.59) | Maya DeepSeek, GLM | **Promoted.** Parity 34/36, the same `hip_prefill_fused_parity` failure on both cards as on November 9 and 11. Maya DeepSeek: load 58 s; first tool step 119.7 s (first token 85.6 s on a 6,335-token prompt, 108 tokens), second step 33.3 s. GLM: load 159 s; first tool step 35.9 s (first token 31.6 s), second step 5.4 s. Peak owned swap 148 MiB. No GPU page fault, reset or hold; the guard passed with its cgroups empty. |

The November 11 page fault on the second card did not recur. The code review had found no change that could explain it, so it is treated as a one-off; one clean rerun cannot rule out a rare fault, so a repeat on a Maya route should be recorded and Maya rolled back to `00655481ce2b`. Evidence: `hardware/generated/daily-update/2026-11-12T-maya-rerun/`.

## 2026-11-11 — manual update: llama.cpp, Strata and Strata DeepSeek promoted; Maya faulted and was rolled back

Installed by hand at the owner's request. Each engine: isolated CPU build, then one guarded stage (per-card parity where the engine has it, provisional install, one strict two-step DSH read-tool check per enabled route), then review and promotion.

| Engine | From → to | Routes checked | Result |
|---|---|---|---|
| llama.cpp | `0a94a3f28968` → `cb44fdb1892e` (69 commits) | empero | **Promoted.** Both tool steps completed: first token 2.2 s on a 6,425-token prompt, second step 0.3 s. No swap, no kernel message. |
| Strata | `504b143342a9` → `c1ff07f1a181` | Flash Next | **Promoted.** Both tool steps completed in 9.9 s and 8.3 s. No swap, no kernel message. |
| Maya | `00655481ce2b` → `6fba6be98125` | Maya DeepSeek (GLM not reached) | **Failed; rolled back to `00655481ce2b`.** Parity 34/36, the same `hip_prefill_fused_parity` failure on both cards as November 9. The model loaded in 67 s. The first tool request returned no output after 65 s, and the kernel then logged GPU page faults from the new `maya-ds4` process on the second card (PCI `13:00.0`). The guard stopped the stage and latched a GPU hold. The stage was killed before its own rollback ran, so the profiles were restored by hand from the stage's rollback record. |
| Strata DeepSeek | `504b143342a9` → `c1ff07f1a181` (0.1.59.1) | Strata DeepSeek | **Promoted** (owner cleared the hold and asked for the run). CPU tests 64 pass. Parity passed except the same marginal row as November 9, `IQ3_XXS wmma vs scalar y` 3.14e-3 vs 3e-3, identical on both cards. Both tool steps completed with no NaN, swap or kernel fault; load 65 s (was 68 s). **Warning:** the first, uncached step was slower: first token 69.2 s (was 54.7 s) and 109 tokens in 48.6 s after it, 2.2 tok/s (was 5.5). The cached second step was unchanged: 11.5 s (was 12.5 s). A longer check the same afternoon found no lasting slowdown (below). |

vLLM and SGLang were current. An earlier attempt the same afternoon was refused before any install because the hub still held an idle Strata DeepSeek router whose engine had already exited; the hub's idle unloader could not retire it because it could not reach the engine's status port. It was stopped with the hub's own unload routine. Evidence: `hardware/generated/daily-update/2026-11-11T-manual/`.

The owner cleared the GPU hold after the Maya fault; no GPU reset was logged and the hub serves normally. **Open:** Maya stays on `00655481ce2b` until the `6fba6be98125` page fault is understood,.

**Strata DeepSeek speed after the update** (ten requests through the hub, the November 8 method plus extra uncached samples; [results](results/strata-dsv41-speed-2026-11-11.json)). Only the first answers after a load are slow, as they were before; warm speed matches November 8.

| Measure | November 11, new build | November 8 |
|---|---:|---:|
| Decode, first 400-token answer after load (tok/s) | 4.2 | 7.5 (3.8 in another run) |
| Decode, later 400-token answers (tok/s) | 8.0–10.2 (four samples) | 10.1 |
| Prompt read, 4.8K tokens uncached (tok/s) | 119, 63, 132 | 120 |
| Decode after the long prompt, uncached / cached (tok/s) | 5.6–11.9 / 13.0 | 5.6 / 15.8 |
| Load and first token (s) | 71 | 57–157 |

No error, NaN, swap, kernel GPU fault or hold. One of three uncached prompt reads was half speed (63 tok/s); the cause is not known.

## 2026-11-09 — manual update: llama.cpp, Strata, Maya promoted

Installed by hand with the owner's OK (ComfyUI stopped for the GPU checks, restarted after). Each engine: isolated CPU build, then one guarded stage (per-card parity where the engine has it, provisional install, one strict two-step DSH read-tool check per enabled route, rollback on failure), then review and promotion. No fault, hold or spill.

| Engine | From → to | Routes checked | Result |
|---|---|---|---|
| llama.cpp | `818ac6b078e3` → `0a94a3f28968` | empero, Ornith, Flint | **Promoted.** Tool-call decode 172.6 / 11.3 / 64.9 tok/s (this morning 173.3 / 11.6 / 64.0). |
| Strata | `146df3c46873` → `504b143342a9` (0.1.59.1) | Flash Next | **Promoted.** The tool check showed 27.3 tok/s decode, timed over only 76 tokens. A 400-token A/B through the hub showed no regression: old 52.1 / 51.8, new 49.5 / 51.9 tok/s decode; prompt read 791–841 vs 788–831 tok/s. A read-only review of the 220 commits found no decode-path cause. |
| Maya | `7bf15ac68f9b` → `00655481ce2b` (1.1.57) | GLM, Maya DeepSeek | **Promoted.** Parity 34/36 pass; `hip_prefill_fused_parity` failed on both cards (non-blocking by rule; the GLM profile runs with `MAYA_GLM_PREFILL_FUSED=0`). Tool step: DeepSeek 106 s (was 198 s), GLM 31 s (was 116 s). Load: DeepSeek 72 s, GLM 243 s (was 119 s). `maya/runtime.json` pin reconciled to 1.1.57. |
| Strata DeepSeek | `ffa80d73133e` → `504b143342a9` (0.1.59.1) | Strata DeepSeek | **Promoted** (owner OK, same evening). CPU tests 64 pass. Parity passed except the same marginal row as November 7, `IQ3_XXS wmma vs scalar y` 3.14e-3 vs 3e-3, identical on both cards (warning by the November 7 policy). Tool step: TTFT 54.7 s (was 57.2), decode 5.5 tok/s (was 5.6), answer step 12.5 s (was 12.5); load 68 s (was 140 s). `strata-dsv41/runtime.json` pin (stale at `8183c6b`) reconciled. |

vLLM and SGLang were current. llama.cpp upstream had already moved to `3d94ffe452f4` by the end of the session. Evidence: `hardware/generated/daily-update/2026-11-09T-manual/`.

## 2026-11-09 — scripted updater retired; first manual check

The owner retired the scripted updater; its timer is disabled, and updates are now monitored and installed by hand. Upstream check:

| Engine | Production | Upstream | Assessment |
|---|---|---|---|
| llama.cpp | `818ac6b078e3` | `0a94a3f28968` (40 commits) | Take. Relevant: MoE-cache CPU wait fix, MTP hidden states read from a device buffer, invalid UTF-8 in tool-call arguments sanitized, `json_schema` response-format fix. |
| Strata | `146df3c46873` | `504b143342a9` | Take; low risk. Engine 0.1.59; changes are Intel Arc, Strix Halo, Blackwell, Mac and packaging. The discrete gfx1100 path is unchanged. |
| Strata DeepSeek | pin `8183c6b67162`, registry `ffa80d73133e` | `504b143342a9` | Large gap. The November 7 candidate failed `ds4_iq_test`. Needs a careful build and parity run. |
| Maya | registry `7bf15ac68f9b` (pin `cbaaec5d70fd`) | `00655481ce2b` (v1.1.57) | Take; directly relevant: GLM-5.3 on Maya's GLM engine for AMD, model API fixes. Reconcile the pin. |
| vLLM | `0.33.0rc1.dev229+g3966924d5.rocm72` | same | Current. |
| SGLang | `f84475ccf593` | same | Current. |

Installed the same day; see the entry above.

## 2026-11-07

- **llama.cpp** `9c9074e14e02` → `818ac6b078e3`: **promoted**. Every selected profile passed its strict two-step read-tool check; required per-card parity passed.
- **Strata** `ffa80d73133e` → `146df3c46873`: **promoted**. Every selected profile passed its strict two-step read-tool check; required per-card parity passed.
- **Maya** `c1670044bbc0` → `7bf15ac68f9b`: **promoted**. Every selected profile passed its strict two-step read-tool check; required per-card parity passed.
- **Strata DeepSeek** `ffa80d73133e` → `146df3c46873`: **rejected**. Step: command failed (2): source hardware/rocm-env.sh && export LD_LIBRARY_PATH="$LD_LIBRARY_PATH:$PWD/llm-tools/cuda-build/lib" && "hardware/generated/daily-update/2026-11-07T190550-1c1377/strata-dsv41/src/build-hip/ds4_iq_test" --devices 0,1 --type 19,16,18,21,22

## 2026-10-30

- **llama.cpp** `eb4e244be77a` → `e0f142d5ddc1`: **skipped (production baseline failed)**. nemotron-3.5-super-iq3
- **Maya** `f26d8bab43f9` → `cbaaec5d70fd`: **promoted**. all gates passed

Maya gates (baseline = production the same night):

| Model | Metric | Baseline | Candidate | Change |
|---|---|---:|---:|---:|
| policy | swap_policy | | loading-swap-v4 | |
| policy | worker_swap_limit_bytes | | uncapped | |
| lifecycle | max_worker_swap_bytes | | 0 | |
| lifecycle | max_nonresident_vram_bytes | | 0 | |
| lifecycle | verdict | | | pass |
| glm-5.3-flash-maya | prefill_tps | 360.700 | 368.200 | +2.1% |
| glm-5.3-flash-maya | code_decode_tps | 5.849 | 6.407 | +9.5% |
| glm-5.3-flash-maya | prose_decode_tps | 5.598 | 6.477 | +15.7% |
| glm-5.3-flash-maya | code_ttft_s | 0.277 | 0.216 | -22.0% |
| glm-5.3-flash-maya | prose_ttft_s | 0.426 | 0.352 | -17.4% |
| glm-5.3-flash-maya | markers | 3.000 | 3.000 |  |
| glm-5.3-flash-maya | max_worker_swap_bytes | | 0 | |
| glm-5.3-flash-maya | max_nonresident_vram_bytes | | 0 | |
| glm-5.3-flash-maya | verdict | | | pass |

## 2026-10-29 — SGLang guard and ROCm fix

Qwen27B/SGLang is qualified and enabled on unchanged upstream `f84475ccf593` plus a replayable ROCm multicast dispatch fix. The original graph-enabled 160K DFlash2 profile passed isolated and normal API qualification with zero eviction; actual spill protection remains strict. Four RAM-blocked routes remain paused. [Fix and verification](SGLANG-VRAM-GUARD-FIX-2026-10-29.md).

## 2026-10-29 — owner model pause

Five blocked routes are disabled until the owner reports more RAM is available: Ornith/llama.cpp, DeepSeek XS/Maya, DeepSeek XS/Strata, Qwen Flash Next/Strata and Qwen27B/SGLang. Seven working profiles remain available. Paused engines skip nightly qualification; timer/recovery, guards and runtime pins remain. [Pause and verification](MODEL-RAM-PAUSE-2026-10-29.md).

## 2026-10-29

- **Strata** `7dd5cf18e68c` → `46c152a1310f`: **rejected**. Production baseline passed with zero sampler errors; candidate and rollback load smoke blocked by unchanged 25 GiB RAM admission. Original source and all three build files restored and byte-verified; fresh rollback loading pending. Approved temporary services restored and verified. Candidate performance unqualified. See hardware/STRATA-RETRY-SAMPLER-2026-10-29.md.

## 2026-10-29

- **Strata** `7dd5cf18e68c` → `46c152a1310f`: **rejected**. Step: launcher exited (1) before port 30020 answered; rollback NEEDS ATTENTION

## 2026-10-29

- **Strata** `7dd5cf18e68c` → `46c152a1310f`: **skipped (production baseline failed)**. Isolated build passed; normal 32 GB Strata loader needs 25 GiB available RAM, latest observed 24.849 GiB. Baseline stopped before loading; no candidate installation. Original source remains 7dd5cf18e68c. Performance tolerance unchanged. See hardware/STRATA-RETRY-SAMPLER-2026-10-29.md.

## 2026-10-29

- **llama.cpp** `2280f0fd163b` → `eb4e244be77a`: **promoted**. all gates passed

llama.cpp gates (baseline = production the same night):

| Model | Metric | Baseline | Candidate | Change |
|---|---|---:|---:|---:|
| policy | swap_policy | | loading-swap-v3 | |
| policy | worker_swap_limit_bytes | | uncapped | |
| lifecycle | max_worker_swap_bytes | | 5948850176 | |
| lifecycle | max_nonresident_vram_bytes | | 0 | |
| lifecycle | verdict | | | pass |
| empero-qwen3.8-35b-a3b | prefill_tps | 3421.426 | 3409.690 | -0.3% |
| empero-qwen3.8-35b-a3b | code_decode_tps | 135.455 | 135.640 | +0.1% |
| empero-qwen3.8-35b-a3b | prose_decode_tps | 86.061 | 85.392 | -0.8% |
| empero-qwen3.8-35b-a3b | code_ttft_s | 0.059 | 0.058 | -2.3% |
| empero-qwen3.8-35b-a3b | prose_ttft_s | 0.058 | 0.057 | -2.7% |
| empero-qwen3.8-35b-a3b | markers | 3.000 | 3.000 |  |
| empero-qwen3.8-35b-a3b | max_worker_swap_bytes | | 0 | |
| empero-qwen3.8-35b-a3b | max_nonresident_vram_bytes | | 0 | |
| empero-qwen3.8-35b-a3b | verdict | | | pass |
| nemotron-3.5-super-iq3 | prefill_tps | 428.006 | 425.815 | -0.5% |
| nemotron-3.5-super-iq3 | code_decode_tps | 15.654 | 15.483 | -1.1% |
| nemotron-3.5-super-iq3 | prose_decode_tps | 17.175 | 16.941 | -1.4% |
| nemotron-3.5-super-iq3 | code_ttft_s | 0.951 | 0.962 | +1.1% |
| nemotron-3.5-super-iq3 | prose_ttft_s | 0.632 | 0.636 | +0.7% |
| nemotron-3.5-super-iq3 | markers | 3.000 | 3.000 |  |
| nemotron-3.5-super-iq3 | max_worker_swap_bytes | | 134729728 | |
| nemotron-3.5-super-iq3 | max_nonresident_vram_bytes | | 0 | |
| nemotron-3.5-super-iq3 | verdict | | | pass |
| flint-40b-a2.5b | prefill_tps | 5688.457 | 5726.102 | +0.7% |
| flint-40b-a2.5b | code_decode_tps | 46.966 | 46.915 | -0.1% |
| flint-40b-a2.5b | prose_decode_tps | 46.950 | 46.856 | -0.2% |
| flint-40b-a2.5b | code_ttft_s | 0.081 | 0.082 | +1.2% |
| flint-40b-a2.5b | prose_ttft_s | 0.072 | 0.071 | -1.7% |
| flint-40b-a2.5b | markers | 3.000 | 3.000 |  |
| flint-40b-a2.5b | max_worker_swap_bytes | | 9670656 | |
| flint-40b-a2.5b | max_nonresident_vram_bytes | | 0 | |
| flint-40b-a2.5b | verdict | | | pass |

## 2026-10-29

- **vLLM** `0.32.1rc1.dev602+g5d35ce393.rocm72` → `0.33.0rc1.dev229+g3966924d5.rocm72`: **promoted**. all gates passed

vLLM gates (baseline = production the same night):

| Model | Metric | Baseline | Candidate | Change |
|---|---|---:|---:|---:|
| policy | swap_policy | | loading-swap-v3 | |
| policy | worker_swap_limit_bytes | | uncapped | |
| lifecycle | max_worker_swap_bytes | | 3232501760 | |
| lifecycle | max_nonresident_vram_bytes | | 0 | |
| lifecycle | verdict | | | pass |
| qwen3.8-27b-vllm | prefill_tps | 1457.002 | 1471.737 | +1.0% |
| qwen3.8-27b-vllm | code_decode_tps | 142.751 | 142.510 | -0.2% |
| qwen3.8-27b-vllm | prose_decode_tps | 78.444 | 75.836 | -3.3% |
| qwen3.8-27b-vllm | code_ttft_s | 0.078 | 0.076 | -2.1% |
| qwen3.8-27b-vllm | prose_ttft_s | 0.071 | 0.074 | +4.9% |
| qwen3.8-27b-vllm | markers | 3.000 | 3.000 |  |
| qwen3.8-27b-vllm | max_worker_swap_bytes | | 2326487040 | |
| qwen3.8-27b-vllm | max_nonresident_vram_bytes | | 0 | |
| qwen3.8-27b-vllm | verdict | | | pass |
| sage-a1.5 | prefill_tps | 5276.474 | 5324.545 | +0.9% |
| sage-a1.5 | code_decode_tps | 148.483 | 148.756 | +0.2% |
| sage-a1.5 | prose_decode_tps | 139.600 | 139.700 | +0.1% |
| sage-a1.5 | code_ttft_s | 0.070 | 0.066 | -6.6% |
| sage-a1.5 | prose_ttft_s | 0.066 | 0.071 | +7.8% |
| sage-a1.5 | markers | 3.000 | 3.000 |  |
| sage-a1.5 | max_worker_swap_bytes | | 9879552 | |
| sage-a1.5 | max_nonresident_vram_bytes | | 0 | |
| sage-a1.5 | verdict | | | pass |

## 2026-10-29

- **llama.cpp** `2280f0fd163b` → `0893ec98f5ea`: **skipped (production baseline failed)**. baseline ornith-1.5-122b: prewarm failed
- **vLLM** `0.32.1rc1.dev602+g5d35ce393.rocm72` → `0.33.0rc1.dev229+g3966924d5.rocm72`: **skipped (production baseline failed)**. sage-a1.5
- **Strata** `7dd5cf18e68c` → `46c152a1310f`: **rejected**. missed a promotion gate; rollback verified
- **Maya** `f26d8bab43f9` → `cf6472cc8448`: **skipped (production baseline failed)**. launcher exited (1) before port 30030 answered
- **Strata DeepSeek** `8183c6b67162` → `46c152a1310f`: **skipped (production baseline failed)**. launcher exited (1) before port 30020 answered

Strata gates (baseline = production the same night):

| Model | Metric | Baseline | Candidate | Change |
|---|---|---:|---:|---:|
| policy | swap_policy | | loading-swap-v3 | |
| policy | worker_swap_limit_bytes | | uncapped | |
| lifecycle | max_worker_swap_bytes | | 0 | |
| lifecycle | max_nonresident_vram_bytes | | 0 | |
| lifecycle | verdict | | | FAIL: lifecycle_sampling_errors |
| qwen3.8-flash-next-iq3_xxs | prefill_tps | 1159.500 | 1160.300 | +0.1% |
| qwen3.8-flash-next-iq3_xxs | code_decode_tps | 73.233 | 72.770 | -0.6% |
| qwen3.8-flash-next-iq3_xxs | prose_decode_tps | 54.100 | 53.765 | -0.6% |
| qwen3.8-flash-next-iq3_xxs | code_ttft_s | 0.247 | 0.250 | +1.5% |
| qwen3.8-flash-next-iq3_xxs | prose_ttft_s | 0.231 | 0.227 | -1.6% |
| qwen3.8-flash-next-iq3_xxs | markers | 3.000 | 3.000 |  |
| qwen3.8-flash-next-iq3_xxs | max_worker_swap_bytes | | 0 | |
| qwen3.8-flash-next-iq3_xxs | max_nonresident_vram_bytes | | 0 | |
| qwen3.8-flash-next-iq3_xxs | verdict | | | pass |

## Nightly schedule restored — October 29

The existing 03:00 timer is enabled and active again; a guarded manual run is in progress. Older updater-pause notes below are historical. Manual runtime pins, other holds and all promotion/rollback gates remain. [Restoration, helper/unit repairs and current status](ENGINE-UPDATER-RESTORED-2026-10-29.md).

## Pre-restoration read-only audit — October 29

At that pre-restoration snapshot, the timer was absent/inactive and its service inactive. Five configured components have newer upstreams; SGLang matches its configured gfx1100-support fork. No builds, promotions or schedule changes were made. [Selected/upstream revisions, coverage and exclusions](ENGINE-UPDATE-AUDIT-2026-10-29.md). The updater remains paused.

The configured updater checks candidate engine builds in isolation. Its timer/hold
status is recorded in the canonical runtime handoff; this text does not enable it.
Promotion retains fixed performance/marker/quality gates and valid lifecycle
memory evidence under loading-swap-v3: loading/parked swap is allowed. Swap reads,
rates and pressure alone do not stop work; a swap stop requires an explicit write
budget plus matched measured slowdown. Dedicated-VRAM spill remains guarded. Independent RAM,
GPU headroom, ownership and thermal protections remain. Manually pinned model
runtimes are excluded from global update comparisons and reported separately.
Anything else is rolled back. Newest entries first. Method: [daily-update/README.md](daily-update/README.md).

## Conditional vLLM promotion — October27

Qwen/Sage qualify on dev602; Bolt remains explicitly on dev435 after two near255K
inference-churn stops, despite its earlier successful8K performance gates. The
updater excludes `manual_runtime_pin` profiles and remains paused. Completed speed
samples are reused; new installed functionality/mixed routing, all failures and
188 CPU regressions per checkout are recorded. Guards/contexts remain unchanged.
[Selected results, qualification and recovery](VLLM-DEV602-PROMOTION-2026-10-27.md).

## Loading-swap framework/INT4 retry — October27

Recorded 13 model/kernel attempts on 14.83 GiB RAM with loading swap allowed;
6 completed benchmark/memory checks, including a no-thinking Flint diagnostic.
Qwen/Bolt vLLM and Sage native INT4 text tests completed; the original Qwen
paging stop and its successful unchanged-setting confirmation are both retained.
SGLang hit VRAM/telemetry/kernel blockers; matched reasoning128 Flint remained
partial at the inference swap-write guard. Three earlier systemd-syntax setup
failures are separate. Selected versions/profiles and the paused updater remain;
no models were retired and H3 was not retried.
[All attempts, benchmark fields and thermals](LOADING-SWAP-RETRY-2026-10-27.md).


## Current-RAM retest — October27

After verified inactive compiler temps were retained on disk, both H3 and blocked
vLLM/SGLang/native INT4 profiles were retried with more free RAM and unchanged
guards. H3 advanced to text-encoder loading, then hit its RAM floor; LLM loading
still hit the swapout budget, with an additional Sage auto-Marlin HIP compile
failure. No new model/engine promotion or retirement; no new inference medians.
[All attempts, memory counters and thermals](CURRENT-RAM-RETEST-2026-10-27.md).


## VRAM engine refresh — October27

Qualified llama.cpp19cce691 for Empero/Sage/Flint with profile-specific source
pins; CPU profiles retain2280f0fd. New vLLM dev602 and Sage/Flint native INT4
trials remain held by current-host loading guards; production staysdev435.
Required SGLang f84475cc is already latest. All current guards/settings and the
paused updater remain. [Full fields, paired medians, source pins and failed attempts](VRAM-ENGINE-UPDATE-2026-10-27.md).


## DeepSeek-S retired — October26

At the user's request, S is removed from Maya and Strata; **11 profiles** remain.
XS keeps the shared S Engram shards5/6, matching xs2 drafter and original pack
metadata. S-only shards1–4, old drafter, metadata and routing seeds were removed,
reclaiming **186.18 GB** on Shared NVMe. Config/pack seals and both XS dependency
maps are unchanged. This is storage/CPU/API verification only; no new inference
or speed measurement, and the reduced-RAM holds and paused updater remain.
[Removal, retained dependencies and limits](DEEPSEEK-S-RETIREMENT-2026-10-26.md).

**Current status — October 26:** the timer is disabled; no nightly engine update
is running. Guarded reduced-RAM qualification is authorized only for the two
vLLM profiles and SGLang Qwen DFlash2. It is not update activation. All three
reviewed loading trials were stopped by the 4 GiB cumulative system swapout
budget under the 7 GiB soft / 8 GiB hard worker RAM cap; none qualified. The
early trials used opt-in low-churn. The user subsequently authorized low-churn as
the default policy; this does not activate the updater. [Outcomes and limits](VRAM-QUALIFICATION-2026-10-26.md).

Every night at 03:00 `llm-daily-update.timer` checks llama.cpp, vLLM, SGLang, Strata and
Maya for newer upstream versions. Each one is built in isolation, benchmarked against the
current production build with the shared method, and kept only when every standard
promotion gate passes (prefill and code/prose decode ≥95% of production, short time to
first token within max(1.25×, +0.05 s), no fewer retrieval markers, the default bounded
low-churn swap limits and zero VRAM spill with valid launch-through-shutdown telemetry).
Anything else is rolled back. Newest entries first. Method: [daily-update/README.md](daily-update/README.md).

## 2026-10-25 — fresh tests after the 64 MiB allowance

- **llama.cpp** `6b9ba4f2e8c1` → `2280f0fd163b`: **promoted**. all gates passed
- **Strata DeepSeek** `8183c6b67162` → `4b9e05a2a806`: **rejected before installation**. IQ3_XXS WMMA/scalar parity exceeded tolerance on both GPUs (3.14e-3 > 3e-3); production retained. [Details](FRESH-ENGINE-TESTS-2026-10-25.md#strata-deepseek-parity-rejection).
- **Maya** `f26d8bab43f9` → `6afa525bbabc`: **rejected**. missed a promotion gate; rollback verified

llama.cpp gates (baseline = production in this run):

| Model | Metric | Baseline | Candidate | Change |
|---|---|---:|---:|---:|
| policy | worker_swap_limit_bytes | | 67108864 | |
| lifecycle | max_worker_swap_bytes | | 0 | |
| lifecycle | max_nonresident_vram_bytes | | 0 | |
| lifecycle | verdict | | | pass |
| empero-qwen3.8-35b-a3b | prefill_tps | 2967.140 | 2951.966 | -0.5% |
| empero-qwen3.8-35b-a3b | code_decode_tps | 119.683 | 121.652 | +1.6% |
| empero-qwen3.8-35b-a3b | prose_decode_tps | 72.848 | 77.653 | +6.6% |
| empero-qwen3.8-35b-a3b | code_ttft_s | 0.060 | 0.061 | +2.2% |
| empero-qwen3.8-35b-a3b | prose_ttft_s | 0.059 | 0.061 | +2.8% |
| empero-qwen3.8-35b-a3b | markers | 3.000 | 3.000 |  |
| empero-qwen3.8-35b-a3b | max_worker_swap_bytes | | 0 | |
| empero-qwen3.8-35b-a3b | max_nonresident_vram_bytes | | 0 | |
| empero-qwen3.8-35b-a3b | verdict | | | pass |
| nemotron-3.5-super-iq3 | prefill_tps | 432.503 | 430.413 | -0.5% |
| nemotron-3.5-super-iq3 | code_decode_tps | 15.533 | 15.579 | +0.3% |
| nemotron-3.5-super-iq3 | prose_decode_tps | 17.097 | 17.093 | -0.0% |
| nemotron-3.5-super-iq3 | code_ttft_s | 0.926 | 0.956 | +3.2% |
| nemotron-3.5-super-iq3 | prose_ttft_s | 0.631 | 0.649 | +2.8% |
| nemotron-3.5-super-iq3 | markers | 3.000 | 3.000 |  |
| nemotron-3.5-super-iq3 | max_worker_swap_bytes | | 0 | |
| nemotron-3.5-super-iq3 | max_nonresident_vram_bytes | | 0 | |
| nemotron-3.5-super-iq3 | verdict | | | pass |
| sage-a1.5 | prefill_tps | 2806.686 | 2796.396 | -0.4% |
| sage-a1.5 | code_decode_tps | 79.830 | 81.234 | +1.8% |
| sage-a1.5 | prose_decode_tps | 63.932 | 67.740 | +6.0% |
| sage-a1.5 | code_ttft_s | 0.057 | 0.058 | +2.9% |
| sage-a1.5 | prose_ttft_s | 0.055 | 0.057 | +2.1% |
| sage-a1.5 | markers | 3.000 | 3.000 |  |
| sage-a1.5 | max_worker_swap_bytes | | 0 | |
| sage-a1.5 | max_nonresident_vram_bytes | | 0 | |
| sage-a1.5 | verdict | | | pass |
| ornith-1.5-122b | prefill_tps | 718.383 | 711.202 | -1.0% |
| ornith-1.5-122b | code_decode_tps | 11.423 | 11.265 | -1.4% |
| ornith-1.5-122b | prose_decode_tps | 13.312 | 13.470 | +1.2% |
| ornith-1.5-122b | code_ttft_s | 0.556 | 0.545 | -2.0% |
| ornith-1.5-122b | prose_ttft_s | 0.731 | 0.752 | +2.8% |
| ornith-1.5-122b | markers | 3.000 | 3.000 |  |
| ornith-1.5-122b | max_worker_swap_bytes | | 0 | |
| ornith-1.5-122b | max_nonresident_vram_bytes | | 0 | |
| ornith-1.5-122b | verdict | | | pass |

Maya gates (baseline = production in this run):

| Model | Metric | Baseline | Candidate | Change |
|---|---|---:|---:|---:|
| policy | worker_swap_limit_bytes | | 67108864 | |
| lifecycle | max_worker_swap_bytes | | 35897344 | |
| lifecycle | max_nonresident_vram_bytes | | 0 | |
| lifecycle | verdict | | | pass |
| glm-5.3-flash-maya | prefill_tps | 539.300 | 537.100 | -0.4% |
| glm-5.3-flash-maya | code_decode_tps | 19.043 | 18.853 | -1.0% |
| glm-5.3-flash-maya | prose_decode_tps | 15.520 | 15.746 | +1.5% |
| glm-5.3-flash-maya | code_ttft_s | 0.082 | 0.082 | -0.0% |
| glm-5.3-flash-maya | prose_ttft_s | 0.094 | 0.095 | +1.3% |
| glm-5.3-flash-maya | markers | 3.000 | 3.000 |  |
| glm-5.3-flash-maya | max_worker_swap_bytes | | 33574912 | |
| glm-5.3-flash-maya | max_nonresident_vram_bytes | | 0 | |
| glm-5.3-flash-maya | verdict | | | pass |
| deepseek-v4.1-flash-1017-maya | prefill_tps | 634.100 | 630.600 | -0.6% |
| deepseek-v4.1-flash-1017-maya | code_decode_tps | 22.586 | 18.997 | -15.9% |
| deepseek-v4.1-flash-1017-maya | prose_decode_tps | 13.313 | 12.417 | -6.7% |
| deepseek-v4.1-flash-1017-maya | code_ttft_s | 0.096 | 0.106 | +10.6% |
| deepseek-v4.1-flash-1017-maya | prose_ttft_s | 0.191 | 0.149 | -22.1% |
| deepseek-v4.1-flash-1017-maya | markers | 3.000 | 3.000 |  |
| deepseek-v4.1-flash-1017-maya | max_worker_swap_bytes | | 0 | |
| deepseek-v4.1-flash-1017-maya | max_nonresident_vram_bytes | | 0 | |
| deepseek-v4.1-flash-1017-maya | verdict | | | FAIL: code_decode_tps, prose_decode_tps |
| deepseek-v4.1-flash-1017-maya-s | prefill_tps | 381.700 | 375.900 | -1.5% |
| deepseek-v4.1-flash-1017-maya-s | code_decode_tps | 5.708 | 6.642 | +16.4% |
| deepseek-v4.1-flash-1017-maya-s | prose_decode_tps | 6.665 | 6.271 | -5.9% |
| deepseek-v4.1-flash-1017-maya-s | code_ttft_s | 0.431 | 0.457 | +5.9% |
| deepseek-v4.1-flash-1017-maya-s | prose_ttft_s | 0.601 | 0.564 | -6.1% |
| deepseek-v4.1-flash-1017-maya-s | markers | 3.000 | 3.000 |  |
| deepseek-v4.1-flash-1017-maya-s | max_worker_swap_bytes | | 0 | |
| deepseek-v4.1-flash-1017-maya-s | max_nonresident_vram_bytes | | 0 | |
| deepseek-v4.1-flash-1017-maya-s | verdict | | | FAIL: prose_decode_tps |


## October 25: minor worker swap allowed (policy validation only)

Promotion now allows up to 64 MiB aggregate owned-worker swap per model and
throughout loading/testing/shutdown; larger amounts fail. Zero VRAM spill,
valid telemetry, complete model coverage and performance/quality gates remain.
All 18 CPU memory/promotion/rollback tests pass. Saved October25 llama.cpp,
Maya and Strata DeepSeek baselines pass the new memory gate; vLLM dev466 still
fails major swap and Qwen prose regression. No new GPU test, runtime promotion
or performance measurement. Original nightly results below are unchanged.
[Exact policy and replay limits](BENCHMARK-HISTORY.md#minor-worker-swap-allowance--october25-validation-only).

## 2026-10-25

- **llama.cpp** `6b9ba4f2e8c1` → `b3fa69955ea8`: **skipped (production baseline failed)**. ornith-1.5-122b, worker_swap
- **vLLM** `0.32.1rc1.dev435+gc50aca144.rocm72` → `0.32.1rc1.dev466+ge4a5b5537.rocm72`: **rejected**. missed a promotion gate; rollback verified
- **Strata** `8183c6b67162` → `7dd5cf18e68c`: **promoted**. all gates passed
- **Maya** `f26d8bab43f9` → `4615f346d931`: **skipped (production baseline failed)**. glm-5.3-flash-maya, worker_swap
- **Strata DeepSeek** `8183c6b67162` → `7dd5cf18e68c`: **skipped (production baseline failed)**. deepseek-v4.1-flash-1017-strata-s, worker_swap

vLLM gates (baseline = production the same night):

| Model | Metric | Baseline | Candidate | Change |
|---|---|---:|---:|---:|
| lifecycle | max_worker_swap_bytes | | 4041416704 | |
| lifecycle | max_nonresident_vram_bytes | | 0 | |
| lifecycle | verdict | | | FAIL: worker_swap |
| qwen3.8-27b-vllm | prefill_tps | 1517.341 | 1510.649 | -0.4% |
| qwen3.8-27b-vllm | code_decode_tps | 142.258 | 141.623 | -0.4% |
| qwen3.8-27b-vllm | prose_decode_tps | 77.015 | 71.841 | -6.7% |
| qwen3.8-27b-vllm | code_ttft_s | 0.069 | 0.070 | +2.1% |
| qwen3.8-27b-vllm | prose_ttft_s | 0.064 | 0.066 | +3.9% |
| qwen3.8-27b-vllm | markers | 3.000 | 3.000 |  |
| qwen3.8-27b-vllm | max_worker_swap_bytes | | 2535796736 | |
| qwen3.8-27b-vllm | max_nonresident_vram_bytes | | 0 | |
| qwen3.8-27b-vllm | verdict | | | FAIL: prose_decode_tps, worker_swap |
| nemotron-3.5-bolt-vllm | prefill_tps | 2958.688 | 2940.017 | -0.6% |
| nemotron-3.5-bolt-vllm | code_decode_tps | 37.901 | 38.081 | +0.5% |
| nemotron-3.5-bolt-vllm | prose_decode_tps | 37.976 | 38.182 | +0.5% |
| nemotron-3.5-bolt-vllm | code_ttft_s | 0.078 | 0.079 | +0.3% |
| nemotron-3.5-bolt-vllm | prose_ttft_s | 0.070 | 0.076 | +9.3% |
| nemotron-3.5-bolt-vllm | markers | 3.000 | 3.000 |  |
| nemotron-3.5-bolt-vllm | max_worker_swap_bytes | | 8265728 | |
| nemotron-3.5-bolt-vllm | max_nonresident_vram_bytes | | 0 | |
| nemotron-3.5-bolt-vllm | verdict | | | FAIL: worker_swap |

Strata gates (baseline = production the same night):

| Model | Metric | Baseline | Candidate | Change |
|---|---|---:|---:|---:|
| lifecycle | max_worker_swap_bytes | | 0 | |
| lifecycle | max_nonresident_vram_bytes | | 0 | |
| lifecycle | verdict | | | pass |
| qwen3.8-flash-next-iq3_xxs | prefill_tps | 1210.000 | 1206.200 | -0.3% |
| qwen3.8-flash-next-iq3_xxs | code_decode_tps | 76.669 | 75.515 | -1.5% |
| qwen3.8-flash-next-iq3_xxs | prose_decode_tps | 49.000 | 47.440 | -3.2% |
| qwen3.8-flash-next-iq3_xxs | code_ttft_s | 0.229 | 0.232 | +1.3% |
| qwen3.8-flash-next-iq3_xxs | prose_ttft_s | 0.236 | 0.245 | +3.7% |
| qwen3.8-flash-next-iq3_xxs | markers | 3.000 | 3.000 |  |
| qwen3.8-flash-next-iq3_xxs | max_worker_swap_bytes | | 0 | |
| qwen3.8-flash-next-iq3_xxs | max_nonresident_vram_bytes | | 0 | |
| qwen3.8-flash-next-iq3_xxs | verdict | | | pass |

## October 24: zero-swap promotion gate repaired

The comparator now rejects any observed worker swap, alongside VRAM spill, and
fails closed on missing/invalid memory evidence. The updater also samples the
normal inference lifecycle, including loading, and rejects sampling errors or
absent worker samples. Each PID/shared DRM client is counted once. A bad baseline
skips installation; a bad candidate rolls back and smoke-tests the restored build.
CPU-only rejection/rollback tests and saved-record replay validate this repair;
no new inference benchmark or runtime promotion/rollback was performed.

The October24 vLLM candidate records below were promoted under the older gate;
their nonzero swap fields now fail replay. Historical byte totals may double-count
descendants and are retained as reported, without rewriting old timings/results.
[Policy, coverage and limits](BENCHMARK-HISTORY.md#daily-updater-zero-swap-gate--october24-validation-only).

## 2026-10-24

- **llama.cpp** `edc353842c1b` → `6b9ba4f2e8c1`: **promoted**. all gates passed
- **vLLM** `0.32.1rc1.dev361+g83c078d95.rocm72` → `0.32.1rc1.dev435+gc50aca144.rocm72`: **promoted**. all gates passed
- **Strata** `7ddc17a38fe7` → `8183c6b67162`: **promoted**. all gates passed

llama.cpp gates (baseline = production the same night):

| Model | Metric | Baseline | Candidate | Change |
|---|---|---:|---:|---:|
| empero-qwen3.8-35b-a3b | prefill_tps | 2975.797 | 2977.874 | +0.1% |
| empero-qwen3.8-35b-a3b | code_decode_tps | 119.849 | 120.702 | +0.7% |
| empero-qwen3.8-35b-a3b | prose_decode_tps | 73.520 | 73.471 | -0.1% |
| empero-qwen3.8-35b-a3b | code_ttft_s | 0.059 | 0.058 | -0.5% |
| empero-qwen3.8-35b-a3b | prose_ttft_s | 0.058 | 0.059 | +0.8% |
| empero-qwen3.8-35b-a3b | markers | 3.000 | 3.000 |  |
| empero-qwen3.8-35b-a3b | verdict | | | pass |
| nemotron-3.5-super-iq3 | prefill_tps | 433.020 | 433.601 | +0.1% |
| nemotron-3.5-super-iq3 | code_decode_tps | 15.656 | 15.694 | +0.2% |
| nemotron-3.5-super-iq3 | prose_decode_tps | 17.237 | 17.234 | -0.0% |
| nemotron-3.5-super-iq3 | code_ttft_s | 0.922 | 0.920 | -0.2% |
| nemotron-3.5-super-iq3 | prose_ttft_s | 0.623 | 0.618 | -0.8% |
| nemotron-3.5-super-iq3 | markers | 3.000 | 3.000 |  |
| nemotron-3.5-super-iq3 | verdict | | | pass |
| sage-a1.5 | prefill_tps | 2817.591 | 2816.180 | -0.1% |
| sage-a1.5 | code_decode_tps | 80.897 | 80.740 | -0.2% |
| sage-a1.5 | prose_decode_tps | 64.561 | 65.038 | +0.7% |
| sage-a1.5 | code_ttft_s | 0.056 | 0.056 | -0.6% |
| sage-a1.5 | prose_ttft_s | 0.054 | 0.054 | -0.3% |
| sage-a1.5 | markers | 3.000 | 3.000 |  |
| sage-a1.5 | verdict | | | pass |
| ornith-1.5-122b | prefill_tps | 718.397 | 720.127 | +0.2% |
| ornith-1.5-122b | code_decode_tps | 11.505 | 11.505 | -0.0% |
| ornith-1.5-122b | prose_decode_tps | 13.444 | 13.416 | -0.2% |
| ornith-1.5-122b | code_ttft_s | 0.535 | 0.539 | +0.8% |
| ornith-1.5-122b | prose_ttft_s | 0.724 | 0.732 | +1.1% |
| ornith-1.5-122b | markers | 3.000 | 3.000 |  |
| ornith-1.5-122b | verdict | | | pass |

vLLM gates (baseline = production the same night):

| Model | Metric | Baseline | Candidate | Change |
|---|---|---:|---:|---:|
| qwen3.8-27b-vllm | prefill_tps | 1506.484 | 1510.822 | +0.3% |
| qwen3.8-27b-vllm | code_decode_tps | 142.173 | 142.303 | +0.1% |
| qwen3.8-27b-vllm | prose_decode_tps | 78.315 | 76.769 | -2.0% |
| qwen3.8-27b-vllm | code_ttft_s | 0.070 | 0.071 | +1.0% |
| qwen3.8-27b-vllm | prose_ttft_s | 0.063 | 0.066 | +3.8% |
| qwen3.8-27b-vllm | markers | 3.000 | 3.000 |  |
| qwen3.8-27b-vllm | verdict | | | pass |
| nemotron-3.5-bolt-vllm | prefill_tps | 2941.267 | 2904.223 | -1.3% |
| nemotron-3.5-bolt-vllm | code_decode_tps | 38.060 | 37.964 | -0.3% |
| nemotron-3.5-bolt-vllm | prose_decode_tps | 38.104 | 38.072 | -0.1% |
| nemotron-3.5-bolt-vllm | code_ttft_s | 0.075 | 0.078 | +3.7% |
| nemotron-3.5-bolt-vllm | prose_ttft_s | 0.071 | 0.070 | -0.9% |
| nemotron-3.5-bolt-vllm | markers | 3.000 | 3.000 |  |
| nemotron-3.5-bolt-vllm | verdict | | | pass |

Strata gates (baseline = production the same night):

| Model | Metric | Baseline | Candidate | Change |
|---|---|---:|---:|---:|
| qwen3.8-flash-next-iq3_xxs | prefill_tps | 918.800 | 915.900 | -0.3% |
| qwen3.8-flash-next-iq3_xxs | code_decode_tps | 73.049 | 73.361 | +0.4% |
| qwen3.8-flash-next-iq3_xxs | prose_decode_tps | 46.371 | 50.008 | +7.8% |
| qwen3.8-flash-next-iq3_xxs | code_ttft_s | 0.238 | 0.236 | -0.7% |
| qwen3.8-flash-next-iq3_xxs | prose_ttft_s | 0.235 | 0.233 | -1.0% |
| qwen3.8-flash-next-iq3_xxs | markers | 3.000 | 3.000 |  |
| qwen3.8-flash-next-iq3_xxs | verdict | | | pass |

## 2026-10-23

- **llama.cpp** `4c3c5810f87e` → `edc353842c1b`: **promoted**. all gates passed
- **vLLM** `0.32.1rc1.dev36+ge68efc685.rocm72` → `0.32.1rc1.dev361+g83c078d95.rocm72`: **promoted**. all gates passed
- **Strata** `9ae93f7b1fe9` → `7ddc17a38fe7`: **promoted**. all gates passed
- **Maya** `25deec505b52` → `f26d8bab43f9`: **promoted**. all gates passed; 17/18 kernel parity tests on each GPU (hip_prefill_fused_parity fails as in 1.1.24; that path stays disabled)

llama.cpp gates (baseline = production the same night):

| Model | Metric | Baseline | Candidate | Change |
|---|---|---:|---:|---:|
| empero-qwen3.8-35b-a3b | prefill_tps | 2975.532 | 2981.328 | +0.2% |
| empero-qwen3.8-35b-a3b | code_decode_tps | 120.747 | 120.466 | -0.2% |
| empero-qwen3.8-35b-a3b | prose_decode_tps | 72.898 | 74.477 | +2.2% |
| empero-qwen3.8-35b-a3b | code_ttft_s | 0.059 | 0.060 | +0.8% |
| empero-qwen3.8-35b-a3b | prose_ttft_s | 0.058 | 0.058 | +0.9% |
| empero-qwen3.8-35b-a3b | markers | 3.000 | 3.000 |  |
| empero-qwen3.8-35b-a3b | verdict | | | pass |
| nemotron-3.5-super-iq3 | prefill_tps | 433.208 | 433.513 | +0.1% |
| nemotron-3.5-super-iq3 | code_decode_tps | 15.600 | 15.606 | +0.0% |
| nemotron-3.5-super-iq3 | prose_decode_tps | 17.165 | 17.141 | -0.1% |
| nemotron-3.5-super-iq3 | code_ttft_s | 0.924 | 0.924 | -0.0% |
| nemotron-3.5-super-iq3 | prose_ttft_s | 0.624 | 0.625 | +0.1% |
| nemotron-3.5-super-iq3 | markers | 3.000 | 3.000 |  |
| nemotron-3.5-super-iq3 | verdict | | | pass |
| sage-a1.5 | prefill_tps | 2832.611 | 2820.943 | -0.4% |
| sage-a1.5 | code_decode_tps | 80.813 | 81.109 | +0.4% |
| sage-a1.5 | prose_decode_tps | 65.023 | 64.277 | -1.1% |
| sage-a1.5 | code_ttft_s | 0.056 | 0.056 | +0.0% |
| sage-a1.5 | prose_ttft_s | 0.055 | 0.055 | -0.2% |
| sage-a1.5 | markers | 3.000 | 3.000 |  |
| sage-a1.5 | verdict | | | pass |
| ornith-1.5-122b | prefill_tps | 714.339 | 715.542 | +0.2% |
| ornith-1.5-122b | code_decode_tps | 11.389 | 11.413 | +0.2% |
| ornith-1.5-122b | prose_decode_tps | 13.321 | 13.332 | +0.1% |
| ornith-1.5-122b | code_ttft_s | 0.545 | 0.538 | -1.2% |
| ornith-1.5-122b | prose_ttft_s | 0.737 | 0.731 | -0.9% |
| ornith-1.5-122b | markers | 3.000 | 3.000 |  |
| ornith-1.5-122b | verdict | | | pass |

vLLM gates (baseline = production the same night):

| Model | Metric | Baseline | Candidate | Change |
|---|---|---:|---:|---:|
| qwen3.8-27b-vllm | prefill_tps | 1476.717 | 1504.942 | +1.9% |
| qwen3.8-27b-vllm | code_decode_tps | 134.980 | 141.984 | +5.2% |
| qwen3.8-27b-vllm | prose_decode_tps | 71.917 | 78.274 | +8.8% |
| qwen3.8-27b-vllm | code_ttft_s | 0.068 | 0.069 | +1.7% |
| qwen3.8-27b-vllm | prose_ttft_s | 0.077 | 0.068 | -11.4% |
| qwen3.8-27b-vllm | markers | 3.000 | 3.000 |  |
| qwen3.8-27b-vllm | verdict | | | pass |
| nemotron-3.5-bolt-vllm | prefill_tps | 2905.876 | 2920.631 | +0.5% |
| nemotron-3.5-bolt-vllm | code_decode_tps | 38.075 | 38.141 | +0.2% |
| nemotron-3.5-bolt-vllm | prose_decode_tps | 38.026 | 38.131 | +0.3% |
| nemotron-3.5-bolt-vllm | code_ttft_s | 0.079 | 0.079 | +0.2% |
| nemotron-3.5-bolt-vllm | prose_ttft_s | 0.071 | 0.073 | +3.7% |
| nemotron-3.5-bolt-vllm | markers | 3.000 | 3.000 |  |
| nemotron-3.5-bolt-vllm | verdict | | | pass |

Strata gates (baseline = production the same night):

| Model | Metric | Baseline | Candidate | Change |
|---|---|---:|---:|---:|
| qwen3.8-flash-next-iq3_xxs | prefill_tps | 923.000 | 921.800 | -0.1% |
| qwen3.8-flash-next-iq3_xxs | code_decode_tps | 78.583 | 75.323 | -4.1% |
| qwen3.8-flash-next-iq3_xxs | prose_decode_tps | 54.157 | 54.129 | -0.1% |
| qwen3.8-flash-next-iq3_xxs | code_ttft_s | 0.230 | 0.235 | +2.1% |
| qwen3.8-flash-next-iq3_xxs | prose_ttft_s | 0.226 | 0.227 | +0.4% |
| qwen3.8-flash-next-iq3_xxs | markers | 3.000 | 3.000 |  |
| qwen3.8-flash-next-iq3_xxs | verdict | | | pass |

Maya gates (baseline = production the same night):

| Model | Metric | Baseline | Candidate | Change |
|---|---|---:|---:|---:|
| glm-5.3-flash-maya | prefill_tps | 533.700 | 535.800 | +0.4% |
| glm-5.3-flash-maya | code_decode_tps | 19.029 | 19.169 | +0.7% |
| glm-5.3-flash-maya | prose_decode_tps | 15.782 | 16.358 | +3.7% |
| glm-5.3-flash-maya | code_ttft_s | 0.080 | 0.082 | +2.0% |
| glm-5.3-flash-maya | prose_ttft_s | 0.094 | 0.085 | -8.6% |
| glm-5.3-flash-maya | markers | 3.000 | 3.000 |  |
| glm-5.3-flash-maya | verdict | | | pass |
| deepseek-v4.1-flash-1017-maya | prefill_tps | 448.500 | 640.900 | +42.9% |
| deepseek-v4.1-flash-1017-maya | code_decode_tps | 22.254 | 21.739 | -2.3% |
| deepseek-v4.1-flash-1017-maya | prose_decode_tps | 12.918 | 13.628 | +5.5% |
| deepseek-v4.1-flash-1017-maya | code_ttft_s | 0.112 | 0.117 | +4.4% |
| deepseek-v4.1-flash-1017-maya | prose_ttft_s | 0.157 | 0.124 | -20.5% |
| deepseek-v4.1-flash-1017-maya | markers | 3.000 | 3.000 |  |
| deepseek-v4.1-flash-1017-maya | verdict | | | pass |
| deepseek-v4.1-flash-1017-maya-s | prefill_tps | 293.400 | 376.000 | +28.2% |
| deepseek-v4.1-flash-1017-maya-s | code_decode_tps | 6.085 | 6.579 | +8.1% |
| deepseek-v4.1-flash-1017-maya-s | prose_decode_tps | 6.535 | 6.580 | +0.7% |
| deepseek-v4.1-flash-1017-maya-s | code_ttft_s | 0.468 | 0.420 | -10.1% |
| deepseek-v4.1-flash-1017-maya-s | prose_ttft_s | 0.537 | 0.612 | +14.1% |
| deepseek-v4.1-flash-1017-maya-s | markers | 3.000 | 3.000 |  |
| deepseek-v4.1-flash-1017-maya-s | verdict | | | pass |
