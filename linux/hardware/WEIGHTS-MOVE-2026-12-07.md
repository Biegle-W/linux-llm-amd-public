# Streaming weights moved off the system SSD — December 7, 2026

Owner: "move GLM and DeepSeek to second nvme, move qwen4 to sata ssd", then "move Flash-Next to the second nvme too".

## Why

The system drive (Crucial P3 Plus 1 TB, QLC, ext4) was 82% full and takes every engine build, log and swap write. Measured the same morning with direct reads: files written on October 20 read at 329 MB/s (GLM) and 422 MB/s (Flash-Next), a 103 GB DeepSeek shard at 325 MB/s, and files written in November and December at 1.1-1.2 GB/s. GLM streams about 11 expert reads per token, and its wait on the SSD had gone from 86 ms per token (December 4) to 145 (December 6) and 283 on a check that started a minute after an engine build ([ledger](DAILY-UPDATES.md)).

## What moved

| Weights | Size | From | To | Routes |
|---|---:|---|---|---|
| GLM-5.3-Flash Maya-S v2 IQ2_XXS, 3 GGUF shards | 96.5 GB | `models/streaming/Maya/Maya-S-v2-IQ2_XXS` | `shared NVMe/LLM-Models/GLM-5.3-Flash-Maya-S-v2-IQ2_XXS` | `glm-5.3-flash-maya` |
| DeepSeek-V4.1-Flash-1017 UD-IQ1_S, shards 2-5 | 217 GB | `models/streaming/DeepSeek-Unsloth-Q1-20261103/UD-IQ1_S` | `shared NVMe/LLM-Models/DeepSeek-V4.1-Flash-1017-UD-IQ1_S/UD-IQ1_S` | `deepseek-v4.1-flash-1017-maya-unsloth-q1`, `deepseek-v4.1-flash-1017-strata-unsloth-q1` |
| Qwen3.8-Flash-Next IQ3_XXS: 2 GGUF shards, pack `dense.bin`, MTP `dense.bin` and `experts.bin` | 78 GB | `models/streaming/Strata/{models,packs,mtp}` | `shared NVMe/LLM-Models/Qwen3.8-Flash-Next-Strata` | `qwen3.8-flash-next-iq3_xxs` |
| Qwen4-35B-A3B: both UD-IQ4_XS shards, the trunk GGUF, pack `dense.bin`, MTP files, DFlash2 pack | 52 GB | `models/streaming/Strata/qwen4-35b-a3b` | `shared SATA/GGUF-Models/Qwen4-35B-A3B-Strata` | `qwen4-35b-strata` |

## How

- Every file of 64 MiB or more was copied with `rsync`, then hashed with sha256 on both sides; all 19 files are identical (the Qwen4 and DFlash2 hashes also equal the ones already in the seal).
- The old path of each moved file is now a symlink to its copy. Packs, tokenizers, the small first DeepSeek shard and every profile stay under `models/streaming/` on the system drive, so no profile path, pack metadata or config hash changed (the runtime checks require the packs there). The GLM pack (1 GB, written at run time) stays on the system drive too.
- The sealed backing identities of the five routes were refreshed for the moved files only (`dsh/qualified-native-profiles.json`, `dsh/qualified-strata-qwen-profiles.json`): size and sha256 had to match, then mtime, inode, device and the new drive's filesystem UUID were recorded, with the sha256 added where the record had none.
- One route at a time: switch, admission check, then the validation test (one strict DSH read-tool round trip, follow-up, owned unload). The old files were kept in a hold folder until every route had passed, then deleted.
- All three drives are mounted from `/etc/fstab` by UUID.

Tools and logs: `<private tune folder>/move1207/` (`copy.sh`, `hash.sh`, `switch.py` with `undo`, the `.sha` lists, the seal backups `*-before/`); validation stages `hardware/generated/daily-update/2026-12-07T-move-*`.

## Validation and speed

Decode is the harness figure (answer tokens ÷ (elapsed − first token), first request) for GLM, DeepSeek and Flash-Next, as in the ledger. For Qwen4 it is the engine's own count, as in its [DFlash2 report](QWEN4-STRATA-DFLASH2-2026-12-07.md): its answer takes under half a second, so the harness figure swings between 117 and 174 on identical runs. "Before" is the last check from the system drive.

| Route | Load s (before → after) | First token s | Decode tok/s | Notes |
|---|---|---|---|---|
| `glm-5.3-flash-maya` | 141 → 88 | 37.7 → 35.8 | 11.3 → 13.5 | SSD wait 94 → 73 ms per token (same 10.8-11.4 reads per token, 66% cache hits); tier warm-up 564-659 → 764-830 MB/s |
| `deepseek-v4.1-flash-1017-maya-unsloth-q1` | 131 → 59 | 93.1 → 58.9 | 7.7 → 8.1 | |
| `deepseek-v4.1-flash-1017-strata-unsloth-q1` | not timed today → 63 | 58.9 (Nov 12) → 49.1 | 4.4 (Nov 12) → 5.7 | checked while a 71 GB hash was reading the same drive |
| `qwen3.8-flash-next-iq3_xxs` | 167 → 112 | 4.9 → 4.3 | 168.0 → 172.7 | |
| `qwen4-35b-strata` (SATA) | 35 → 79-84 | 4.4 → 4.3-4.5 | 165.9 → 180.1 and 192.9 | slower load is the SATA drive; nothing is read from disk while it generates |

All five routes called the read tool, followed up and unloaded; no GPU-LOCK, no swap. The first check of each route ran while other copies and hash checks were still loading the drives and is slower (GLM 12.5 tok/s, load 177 s; DeepSeek on Maya 2.9 tok/s; Flash-Next 101 tok/s); the table gives the second round on the quiet machine.

Free space afterwards: system SSD 586 GB (31% used, was 82%), second NVMe 412 GB (56% used), SATA SSD 700 GB (25% used).

## Notes

- The second NVMe is the same QLC model: after about 350 GB of writes its fast cache was full and it wrote at 70 MB/s. Leave large copies to idle time, and time a streaming route only after the drive has been quiet for a few minutes.
- exFAT hands out inode numbers per mount. If one changes (after a reboot or a remount), the seal falls back to hashing the file on the next load of that route, which takes minutes for DeepSeek (217 GB), until the identities are refreshed with the pattern of `<private tune folder>/reseal-device-20261205.py`. Hy4-Flash and Inkling on the same drive already work this way.
- Rollback: copy the files back and run `switch.py <name> undo` is no longer possible (the hold folder is deleted); to return a model, copy it from its new folder to the old path in place of the symlinks and refresh the seal the same way.
