# LLM model storage — current inventory (December 9, 2026)

All drives must stay below **90% used** (checked daily by `hardware/weights_tracker.py` and before downloads by `dsh/shared_storage.py --place static|streaming --size-gb N`).

## Current drives and active model weights

| Drive | Mount | FS | Use (Dec 9) | Active weights |
|---|---|---|---:|---|
| System NVMe (Crucial P3 Plus 1 TB) | `/` | ext4 | 29% (595 GB free) | Streaming packs, tokenizers, profiles (`models/streaming/`); large weight files are symlinks to `shared NVMe (`/mnt/shared-nvme`)` / `shared SATA (`/mnt/shared`)` (moved Dec 7) |
| Shared NVMe (Crucial P3 Plus 1 TB, exFAT) | `shared NVMe (`/mnt/shared-nvme`)` | exfat | 56% (441 GB free) | `LLM-Models/DeepSeek-V4.1-Flash-1017-UD-IQ1_S/UD-IQ1_S` (233 GB), `LLM-Models/Hy4-Flash-Strata` (130.5 GB), `LLM-Models/GLM-5.3-Flash-Maya-S-v2-IQ2_XXS` (96.5 GB), `LLM-Models/Qwen3.8-Flash-Next-Strata` (77.3 GB), `LLM-Models/Inkling-2-Mini-Strata` (20.5 GB incl. `dflash2.safetensors`) |
| Shared SATA (Samsung 870 QVO 1 TB, exFAT) | `shared SATA (`/mnt/shared`)` | exfat | 25% (751 GB free) | `vLLM-Models/Qwen3.8-27B-W4A16-AutoRound-GPTQ` + `drafts/Qwen3.8-27B-DFlash2-W4A16` (20.0 GB), `GGUF-Models/Qwen4-35B-A3B-Strata` (51.9 GB + 2.0 GB rollback `mtp/rt`), `Graphics-Models/` (159.5 GB ComfyUI Qwen-Image/FLUX/H3) |

## Recent storage changes

- **Dec 9:** Pruned superseded `hardware/generated/` engine build trees (Maya Dec 1–8 stages, old llama/Strata builds; live builds + 1 rollback per engine and all daily-update logs retained), reclaiming ~21 GB on `/` (31% → 29%). Fixed `hardware/weights_tracker.py` to follow multi-hop symlinks and track `.strata` files (`0 missing refs`, `0.0 GB` unused on `shared NVMe (`/mnt/shared-nvme`)`).
- **Dec 7:** Large weight files of GLM (96.5 GB), DeepSeek UD-IQ1_S (217/233 GB) and Flash-Next (78 GB) moved to `shared NVMe (`/mnt/shared-nvme`)/LLM-Models`, and Qwen4-35B (52 GB) to `shared SATA (`/mnt/shared`)/GGUF-Models`; old paths under `models/streaming/` are symlinks. System SSD 82% → 31% ([report](WEIGHTS-MOVE-2026-12-07.md)).
- **Dec 5:** Deleted all retired weights and builds at owner request: Nemotron-3.5-Bolt (41 GB), Inkling 2 Mini Q8 (22 GB), Empero (19 GB), Hy4-Flash Maya-M trial (132 GB), Kolibri 1.1 GGUF (38 GB) + llama.cpp PR build (534 MB), Ripple-65B GPTQ (33 GB) + vLLM 0.34 venv (20 GB), and old trial installs (~36 GB). No retired weights remain on disk.
- **Nov 11:** Deleted `Ornith-1.5-122B-GGUF` (72 GB), `Flint-40B-A2.5B` (24 GB), `Sage-A1.5-W4A16-AutoRound` (19 GB) (114 GB freed).
- **Nov 8:** Deleted DeepSeek Coder IQ2_XXS (171 GB) and Flash-Next UD-IQ1_M (65 GB) ([report](QUANT-QUALITY-COMPARISON-2026-11-08.md)).
- **Nov 7:** Deleted old `Ripple-65B-Preview-GGUF` (38 GB) and superseded H3 trial shards (38 GB).

Live per-file breakdown is regenerated daily at `hardware/generated/WEIGHTS-TRACKER.md` (private; never published). Older November 3 / October 27 snapshots remain in git history and [SYSTEM-STORAGE-CLEANUP-2026-11-03.md](SYSTEM-STORAGE-CLEANUP-2026-11-03.md).
