# LLM model storage — current inventory (December 17, 2026)

All drives must stay below **90% used** (checked daily by `hardware/weights_tracker.py` and before downloads by `dsh/shared_storage.py --place static|streaming --size-gb N`).

## Current drives and active model weights

The December 17 tracker classified the weights. Filesystem counters on the same day give the utilization and available space below, in decimal GB.

| Drive | Mount | FS | Used | Available | Active weights |
|---|---|---|---:|---:|---|
| System NVMe | `/` | ext4 | 34.51% | 588.6 GB | Streaming packs, tokenizers and profiles |
| Shared NVMe | `/mnt/shared-nvme` | exFAT | 70.41% | 296.0 GB | GLM, DeepSeek 1214 IQ1_M (231.5 GB), Flash-Next, Inkling, Hy4-Flash and Radiance (101.0 GB), Mistral 5 Nano (45.9 GB) |
| Shared SATA | `/mnt/shared` | exFAT | 29.79% | 702.3 GB | Qwen3.8-27B, Qwen4 Strata and ComfyUI, Muse Glimmer 1.5 (19.2 GB) |

The shared NVMe has about 241.9 GB of headroom before the 90% limit. Always run the placement check first. [Removing the retired 1017 set](AMD-PRODUCTION-2026-12-17.md) freed 233 GB. Rollback requires reacquiring those weights.

## Recent storage changes

- **December 19.** Mistral 5 Nano Maya-M IQ3_S (45.93 GB, shared NVMe) and Muse Glimmer 1.5 INT4 Q4_K with its drafter and projector (19.23 GB, shared SATA) became active route weights. The shared drive rows above were measured that day.

- **Dec 9:** Pruned superseded `hardware/generated/` engine build trees (Maya Dec 1–8 stages, old llama/Strata builds; live builds + 1 rollback per engine and all daily-update logs retained), reclaiming ~21 GB on `/` (31% → 29%). Fixed `hardware/weights_tracker.py` to follow multi-hop symlinks and track `.strata` files (`0 missing refs`, `0.0 GB` unused on `shared NVMe (`/mnt/shared-nvme`)`).
- **Dec 7:** Large weight files of GLM (96.5 GB), DeepSeek UD-IQ1_S (217/233 GB) and Flash-Next (78 GB) moved to `shared NVMe (`/mnt/shared-nvme`)/LLM-Models`, and Qwen4-35B (52 GB) to `shared SATA (`/mnt/shared`)/GGUF-Models`; old paths under `models/streaming/` are symlinks. System SSD 82% → 31% ([report](WEIGHTS-MOVE-2026-12-07.md)).
- **Dec 5:** Deleted all retired weights and builds at owner request: Nemotron-3.5-Bolt (41 GB), Inkling 2 Mini Q8 (22 GB), Empero (19 GB), Hy4-Flash Maya-M trial (132 GB), Kolibri 1.1 GGUF (38 GB) + llama.cpp PR build (534 MB), Ripple-65B GPTQ (33 GB) + vLLM 0.34 venv (20 GB), and old trial installs (~36 GB). No retired weights remain on disk.
- **Nov 11:** Deleted `Ornith-1.5-122B-GGUF` (72 GB), `Flint-40B-A2.5B` (24 GB), `Sage-A1.5-W4A16-AutoRound` (19 GB) (114 GB freed).
- **Nov 8:** Deleted DeepSeek Coder IQ2_XXS (171 GB) and Flash-Next UD-IQ1_M (65 GB) ([report](QUANT-QUALITY-COMPARISON-2026-11-08.md)).
- **Nov 7:** Deleted old `Ripple-65B-Preview-GGUF` (38 GB) and superseded H3 trial shards (38 GB).

Live per-file breakdown is regenerated daily at `hardware/generated/WEIGHTS-TRACKER.md` (private; never published). Older November 3 / October 27 snapshots remain in git history and [SYSTEM-STORAGE-CLEANUP-2026-11-03.md](SYSTEM-STORAGE-CLEANUP-2026-11-03.md).
