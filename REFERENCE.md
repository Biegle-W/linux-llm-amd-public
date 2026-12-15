# AMD repository reference

[Benchmarks](README.md) · [Setup guide](docs/SETUP.md) · [Current engine versions and storage](docs/WEBSITE-SUMMARY.md) · [Change history](linux/hardware/CHANGELOG.md)

The operating rules below apply to the original installation. Paths in this public copy are examples.

## Rules

**Scope and publishing**
- This server maintains only two AMD repos: the private operational repository and this public reference. Other Linux NVIDIA and Windows repos, and old snapshots, are references unless the owner assigns them.
- After authorized changes, keep both repos, the results and the handoff in step. Submit changes through a pull request and require the parse check before merging. Verify the remote refs afterwards, preserve unrelated changes, and report exact blockers.
- The operational handoff has a byte-identical private copy on the shared SATA drive (`/mnt/shared/LINUX-LLM-RUNTIME-HANDOFF.md`). That copy is the private text, not this public one.
- Public edits are targeted and hand-sanitized: no home or mount paths, LAN or tailnet addresses, or identity names. Public profiles use `/opt/local-llm` paths. The `PRIVATE` regex of the retired publisher in `linux/hardware/daily-update/publish.py` is the check.
- Never publish credentials, personal or client settings, chat state, raw private logs, model weights, environments or runtime binaries. Private agent workflow, checkpoints and context tools stay out of public exports and the shared handoff.

**Runtime safety**
- Preserve installed paths, exact source and weight pins, manual runtime pins, every guard, the owner-selected kernel default (`7.0.14-42-vmpt1`, with the stock kernel installed as fallback), unrelated applications and paused schedules. Documentation upkeep never authorizes a trial, engine upgrade, restart, hold release or schedule change.
- GPU work is serialized behind an owned `hardware/generated/GPU-LOCK`. A lock you do not own, or unknown KFD ownership, blocks you. After a GPU fault the lock is a fault hold: no GPU work, retries or reboots until the owner releases it. Since December 8 (owner) a hold needs fault evidence (kernel fault, watchdog fault, GPU client left behind, failed cleanup, or a real memory, temperature, VRAM-spill or storage trip); a failed run without it releases the lock.
- Qualified native profiles are sealed (`config_sha256`) in `dsh/qualified-native-profiles.json` (4 seals including two disabled 1017 profiles) and `dsh/qualified-strata-qwen-profiles.json` (5 seals: `qwen3.8-flash-next-iq3_xxs`, `inkling-2-mini-sq-20-strata-2gpu`, retired `inkling-2-mini-sq-20-strata`, `hy4-flash-sq-64-strata`, and `qwen4-35b-strata`). Editing a sealed profile breaks admission until it is requalified and resealed; never fake a seal.

**Engines and models**
- Engine update policy (owner, November 7): always take the latest engine version unless it breaks something. A minor slowdown is never a reason to reject.
- Which version (owner, November 22): the target is the latest version best supported on these RDNA3 cards, not simply the newest release. Check RX 7900-specific forks and branches and what their authors run in production, and prefer a version tested on gfx1100 over an untested newer head. Include Qwen4 in routine Strata review. See the [current builds](docs/WEBSITE-SUMMARY.md).
- Engine update steps run one at a time (November 22): never start a guarded GPU stage while a build is running or the CPU is hot, and never reuse a stage folder after a failed stage. Both mistakes latched a hold that day. Strata updates are built in a fresh stage folder, measured, resealed and given the strict tool check; never in `strata/`.
- Daily agent maintenance runs at 03:00 Toronto time for Maya, llama.cpp, Strata including Qwen4, vLLM, SGLang, Radiance and ComfyUI. Validate eligible updates individually and roll back failed changes. The retired systemd updater stays disabled.
- Quality checks, including new weights, run only when requested. Use the shared short validation after a change.
- New engines or models need isolated qualification before promotion. For a new model, check a gfx1100 vLLM or SGLang INT4 route before keeping it on GGUF.
- Deleting weights or data is the owner's call, with one standing exception (owner, November 23). When a new model does not fit, the retired weights listed in the handoff may be deleted without asking again. Delete only as much as the new model needs, and report the deletion. Never delete the Inkling SQ-20 `.strata` files, which `inkling-2-mini-sq-20-strata-2gpu` uses. Weights of enabled routes still need the owner's OK. After a deletion, drop the route's entries.

**Storage (90% limit)**
- Keep each drive below 90% used. Before downloading or copying weights, run `python3 dsh/shared_storage.py --place static --size-gb N` or replace `static` with `streaming`. The check refuses projected usage of 90% or higher. For `streaming` it creates the target folder; for `static` the folder must already exist.
  - `static` goes to the shared SATA drive's `vLLM-Models`.
  - `streaming` goes to the shared NVMe drive's `LLM-Models`.
- Streaming packs, tokenizers and profiles stay in `models/streaming/` on the system drive; since December 7 (owner) the large weight files of GLM, DeepSeek and Flash-Next are linked from there to `/mnt/shared-nvme/LLM-Models`. Both Radiance containers live on the shared NVMe, and Qwen4 Strata weights link to `/mnt/shared/GGUF-Models` ([report](linux/hardware/WEIGHTS-MOVE-2026-12-07.md)). Never move validated assets as housekeeping.
- The check is advisory: downloaders do not call it themselves.

**Writing**
- Use English for all communication and GitHub content.
- Keep current docs short and current. Replace superseded state instead of adding to it. Each change gets one line in the [changelog](linux/hardware/CHANGELOG.md) and a dated report for its evidence.

## Layout

Paths below are inside `linux/`.

| Path | What it holds |
|---|---|
| `dsh/` | Hub (`model_hub.py`), routers, runtimes, route registries and profiles, DSH frontend |
| `network/` | API gateway, systemd units, the runtime handoff |
| `hardware/` | Operational scripts (`rocm-env.sh`, guards), unit tests `test_*.py`, dated reports `*-2026-*.md`, `results/` JSON |
| `hardware/quant-eval/quick/` | Quick quality test: block G (`run_golden.py`), block A (`run_quick.py`), graders and stand-ins |
| `hardware/daily-update/` | Retired nightly updater, publisher and systemd unit sources (kept for version checks and reference) |
| `hardware/generated/` | Ignored locks, scratch builds and weight reports. Promoted builds live under `runtimes/`. |
| `vllm/`, `sglang/`, `maya/`, `strata-dsv41/`, `graphics/` | Engine launchers and pins; ignored venvs and sources sit beside them |
| `strata/` | Only `.venv`, the Python environment the Strata launchers use (the RDNA3 fork tree was deleted on November 23); keep it |
| `bin/`, `launchers/` | `llm-*` CLI wrappers and desktop launchers |
| `models/streaming/` | Ignored streaming weights for Strata and Maya |
| `llm-tools/` | Ignored toolchains: Python, ROCm SDK, RCCL, caches |

Dated reports stay flat in `hardware/` because many links and a few code strings point at them; find them through the [changelog](linux/hardware/CHANGELOG.md).

## Doc map

| Need | Read |
|---|---|
| Current state, routes, guards, pins, open items | [Runtime handoff](linux/network/LINUX-LLM-RUNTIME-HANDOFF.md) |
| Current measurements | [Current results](linux/hardware/CURRENT-AMD-BENCHMARKS.md) |
| Flash-Next and Inkling on upstream Strata | [Strata 0.2.19/0.2.20 report](linux/hardware/STRATA-0219-RESEARCH-2026-11-22.md) |
| What changed and when | [Changelog](linux/hardware/CHANGELOG.md) |
| Broad quality ranking, time-boxed | [Results, November 26](linux/hardware/RANK-TEST-2026-11-26.md), [rank tier](linux/hardware/quant-eval/rank/README.md), [design](linux/hardware/quant-eval/rank/DESIGN.md) |
| Quality test for a new model | [Quick quality test](linux/hardware/quant-eval/quick/README.md), [plan](linux/hardware/QUICK-QUALITY-PLAN-2026-11-22.md) |
| Daily engine updates | [Ledger](linux/hardware/DAILY-UPDATES.md), [method](linux/hardware/daily-update/README.md) |
| Drives and weight files | [Storage inventory](linux/hardware/MODEL-STORAGE-INVENTORY.md) |
| Card layout and crash runbook | [AMD working setup](linux/hardware/AMD-WORKING-SETUP-2026-11-07.md) (November 7 state) |
| Website summary (what biegle.ca reads) | [docs/WEBSITE-SUMMARY.md](docs/WEBSITE-SUMMARY.md) |
| Model trials | [Kolibri 1.1](linux/hardware/KOLIBRI-1.1-TRIAL-2026-11-24.md), [Hy4-Flash on Strata](linux/hardware/HY4-FLASH-SQ64-2026-11-22.md), [Hy4-Flash on Maya](linux/hardware/HY4-FLASH-MAYA-M-2026-11-22.md) |
| Clients and gateway | [Network](linux/network/README.md), [DSH](linux/dsh/README.md) |
| Image and video | [Graphics](linux/graphics/README.md) |
| Validation scope | [Validation](VALIDATION.md) |
| Agent startup reading | [AGENTS](AGENTS.md) |
| Older measurements | [Benchmark history](linux/hardware/BENCHMARK-HISTORY.md) |
| Retired setups | [Archives](archives/README.md) |
