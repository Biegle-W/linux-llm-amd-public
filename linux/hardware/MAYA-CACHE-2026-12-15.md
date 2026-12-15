# Maya expert loading on two RX 7900 XTX cards · December 15, 2026

Maya 1.2.19, 64 GB host RAM, shared NVMe. Each row is one isolated DSH read-tool validation with a fresh worker. The first turn had no prompt cache hits. File cache state and generated text varied. Startup plus time to first token approximates the wait when switching models and excludes harness setup. The engine rate describes only the short first response.

| Setting | Input / output | Load s | First token after load s | Sum s | Engine tok/s | Peak worker group swap MiB | Strict tool |
|---|---:|---:|---:|---:|---:|---:|---|
| 16 GB store | 5,724 / 65 | 48.96 | 40.11 | 89.07 | 6.40 | 23.1 | Pass |
| DeepSeek default | 5,721 / 66 | 51.71 | 31.03 | 82.74 | 11.12 | 0.0 | Pass |
| Selective read-ahead | 5,715 / 52 | 50.21 | 38.06 | 88.27 | 16.35 | 0.0 | Pass |
| 32 GB store | 5,724 / 61 | 69.76 | 35.73 | 105.48 | 7.79 | 1792.0 | Pass |
| No initial read-ahead | 5,721 / 30 | 36.92 | 45.47 | 82.39 | 12.37 | 0.0 | Fail |
| 32 prestage slots | 5,444 / 25 | 99.33 | 25.09 | 124.42 | 10.35 | 206.8 | Pass |
| GLM default | 5,441 / 24 | 80.00 | 54.83 | 134.83 | 11.05 | 0.0 | Pass |
| Sequential warm-up | 5,447 / 26 | 95.52 | 23.33 | 118.85 | 11.36 | 0.0 | Pass |
| Correct tuning file | 5,447 / 26 | 62.72 | 20.40 | 83.12 | 4.54 | 0.0 | Pass |
| Tuning + sequential warm-up | 5,444 / 25 | 88.76 | 19.55 | 108.31 | 11.04 | 0.0 | Pass |
| Tuning + sequential warm-up + 4 read chunks | 5,444 / 25 | 85.76 | 18.49 | 104.25 | 11.38 | 0.0 | Pass |

[Sanitized results](results/maya-cache-2026-12-15.json) include the client rates, which can vary with buffering. All isolated workers released both GPUs without a fault or spill. No quality ranking was run.

## DeepSeek V4.1 Flash 1214 · AtomicChat IQ1_M · 128K

The engine requested two-way tensor parallelism. Maya [splits the layers](https://github.com/mw00/project-maya/blob/f8cbd3e0ba75bd661664dc146ea64ec5ea1017fb/src/ds4/ds4_model.cu#L4390) because 2,304 values make nine 256-value blocks. GPU 0 ran layers 0–19 and GPU 1 ran 20–39. The production setting warms up to 28 GB through the file cache.

The [explicit store](https://github.com/mw00/project-maya/blob/f8cbd3e0ba75bd661664dc146ea64ec5ea1017fb/docs/SETTINGS.md#L1348) preloaded 2,140 experts at 16 GB and 4,280 at 32 GB. Both used LRU. Both lost time overall. The 32 GB test used 1.75 GiB of swap. Avoid copying the larger host’s cache budget here. A [direct read fell back to buffered I/O](https://github.com/mw00/project-maya/blob/f8cbd3e0ba75bd661664dc146ea64ec5ea1017fb/src/ds4/ds4_os.hpp#L171) even with the smaller store. [Selective read-ahead](https://github.com/mw00/project-maya/blob/f8cbd3e0ba75bd661664dc146ea64ec5ea1017fb/docs/SETTINGS.md#L1108) improved short generation but delayed the first token. Removing warm-up entirely produced no structured read call in its trial.

## GLM 5.3 Flash · Maya-S v2 IQ2_XXS · 32K

The default 40 GB RAM tier was retained. [32 prestage slots](https://github.com/mw00/project-maya/blob/f8cbd3e0ba75bd661664dc146ea64ec5ea1017fb/src/core/glm_prefill.cu#L1487) consumed 231 MB per card. The control’s main prompt chunk saw only 1.6 and 0.8 GB/s on the copy paths. The earlier [hub check](MAYA-1-2-19-2026-12-15.md) reached the first token in 23.24 s after startup. A single slower control cannot establish a reliable gain. [Sequential warming](https://github.com/mw00/project-maya/blob/f8cbd3e0ba75bd661664dc146ea64ec5ea1017fb/src/core/glm_fast_path.cu#L5197) lets each GPU take its turn reading from the SSD.

## Production decision

GLM had inherited two tuning files with Strata headers. [Maya's parser](https://github.com/mw00/project-maya/blob/f8cbd3e0ba75bd661664dc146ea64ec5ea1017fb/src/prefill/hipblaslt_tuning.hpp#L47) rejected both and fell back to hipBLASEx. On this ROCm 7.2.3 installation, set `MAYA_HIPBLASLT_TUNING` to [the gfx1100 table](https://github.com/mw00/project-maya/blob/f8cbd3e0ba75bd661664dc146ea64ec5ea1017fb/tools/hip/gfx1100-glm-hipblaslt-100202.txt) in the qualified Maya source and `MAYA_GLM_WARM_SEQ=1`. Check for two log entries enabling 60 rows for version 100202. Different library releases require matching solution IDs. Always requalify locally. The updater now rebinds the table before sealing a new candidate.

The first two isolated runs with corrected tuning processed the 5,280-token chunk at 406 and 410 tokens/s. Sequential warm-up retained 11.04 tokens/s on the first answer versus 4.54 in the table-only trial. Storage performance varied between runs.

The first hub check with those two changes took 92.12 s to load and 19.56 s to first token. Client decode dropped to 6.58 tokens/s while the engine reported 197 ms of disk waits per token. We then set [`MAYA_GLM_READ_CHUNKS=4`](https://github.com/mw00/project-maya/blob/f8cbd3e0ba75bd661664dc146ea64ec5ea1017fb/docs/SETTINGS.md#L107) instead of the default eight. The isolated main prompt chunk reached 422 tokens/s. The original pre-tuning hub check measured 106.13 s to load, 23.24 s to first token and 13.1 client tokens/s.

With all three changes, the production hub loaded GLM in 92.07 s. With 5,441 uncached input tokens and 24 output tokens it reached the first token after loading in 18.32 s (297.0 prompt tokens/s), with 13.9 client tokens/s. Both GPUs enabled the tuning table, the tool returned the exact marker and the worker unloaded. DeepSeek retained the previous settings. No sustained throughput or quality claim follows from these checks.

[Community source review](FORUM-OPTIMIZATION-SOURCES.md). The implementation references were checked in the installed upstream source tree.
