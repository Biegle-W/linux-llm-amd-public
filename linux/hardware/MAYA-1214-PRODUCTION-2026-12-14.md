# DeepSeek V4.1 Flash 1214 on Maya · December 14, 2026

Maya now serves DeepSeek 1214 AtomicChat IQ1_M at 32K. Both AMD 1017 routes retired. The ten enabled routes include eight shared API names and two Radiance routes.

Use `deepseek-v4.1-flash-maya` for the OpenAI-compatible API. It resolves to `deepseek-v4.1-flash-1214-maya-atomic-iq1_m`. Clients using `deepseek-v4.1-flash-strata` or the retired internal IDs `deepseek-v4.1-flash-1017-maya-unsloth-q1` and `deepseek-v4.1-flash-1017-strata-unsloth-q1` need to select the Maya API name. No NVIDIA changes were made.

## Qualification and hub check

The [verified seven-shard download and 8K trials](DEEPSEEK-1214-IQ1M-2026-12-14.md) used the same 231.47 GB on shared NVMe. Maya 1.2.16 (58ad9406b093) passed a fresh isolated check at the production setting before admission. The two RX 7900 XTX cards split layers automatically. The 64 GB RAM profile uses 20 CPU threads, a 2,048 MiB reserve per GPU and no DSpark. Pack metadata, tokenizer and the expert profile stay on the system disk.

The hub loaded the model in 52.07 s. The strict DSH check completed a single read and returned the exact marker on the second step. The owned backend unloaded. The first uncached step had 5,721 prompt tokens, 54 answer tokens, 34.63 s to first token, 165.20 prompt tok/s and 24.14 decode tok/s. Client timing excludes load.

The configured limit is 32,768 tokens. Full-window retrieval, sustained generation and quality rankings were not run. Scores for 1017 remain historical. Frozen Strata 1214 and llama.cpp remain trials.

## Rollback

Both 1017 profiles are disabled. Their seals, engines and weights remain available. To roll back, restore the previous AMD profile registries, DSH selection and API mappings together, then validate each restored route through the hub. Do not delete the retained weights without owner authorization.
