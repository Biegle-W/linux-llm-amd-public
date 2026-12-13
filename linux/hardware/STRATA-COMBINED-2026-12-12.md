# Qwen4 Strata combined tool deployment · December 12, 2026

Qwen4 Strata with automatic tool guidance and the single-GPU draft head scored 72.8/100 in isolation, with 36/40 single turns and 5/9 core episodes. The combined configuration is live and passed strict hub validation.

## Conditions

The [guidance patch](patches/strata-qwen4-auto.patch) was reapplied to a copy of the previous production frontend and matched the trial frontend byte for byte. The engine binary matched production. Guidance applies to automatic tool selection in Qwen4 Strata Chat Completions when the conversation starts with a user and no client system or developer message is present.

The live [DFlash2 setting](STRATA-DF2-2026-12-12.md) kept the draft vocabulary on one GPU. Both RX 7900 XTX cards ran the main model with TP2, UD-IQ4_XS, INT8 KV, DFlash2 spec 6 and a 131,072-token limit. The two isolated launches passed the strict read and follow-up first, then the separate full tool test. Both engine processes exposed both cards and `STRATA_DF2_HEAD_SPLIT=0`. Both logs confirmed the main tensor-parallel head and DFlash2.

## Shared 55-item comparison

The three isolated runs used identical item IDs and [manifest](../benchmarks/shared/tooluse-short-manifest.json). The [runner](quant-eval/tooluse/fast_amd/run.py) used temperature 0.6, top-p 0.95, a fixed seed and a 2,048-token cap. The shared score gives equal weight to single-turn accuracy and the nine core episodes. The expanded score uses all 15 episodes. See [guidance alone](STRATA-AUTO-2026-12-12.md), [workaround alone](STRATA-DF2-2026-12-12.md) and [combined results](results/strata-combined-2026-12-12.json).

| Isolated run | Single /40 | Core /9 | Score /100 | All episodes /15 | Expanded /100 | Timeouts |
|---|---:|---:|---:|---:|---:|---:|
| Workaround alone | 34 | 2 | 53.6 | 5 | 59.2 | 0 |
| Guidance alone | 36 | 5 | 72.8 | 7 | 68.3 | 0 |
| Combined | 36 | 5 | 72.8 | 8 | 71.7 | 0 |

Compared with the workaround alone, two more single turns and three more core episodes passed. Every previously passing item still passed. Compared with guidance alone, base 184 failed while missing function 5 and supplemental base 68 passed. The core score matched the earlier guidance trial despite those changes. Four core failures remain, including base 138, base 184, missing parameter 68 and missing function 85.

### Items with different outcomes across runs

| Item | Group | Workaround alone | Guidance alone | Combined |
|---|---|---|---|---|
| `irrelevance_227` | Single | Fail | Pass | Pass |
| `simple_python_249` | Single | Fail | Pass | Pass |
| `multi_turn_miss_param_84` | Core | Fail | Pass | Pass |
| `multi_turn_base_184` | Core | Fail | Pass | Fail |
| `multi_turn_miss_param_27` | Core | Fail | Pass | Pass |
| `multi_turn_miss_func_5` | Core | Fail | Fail | Pass |
| `multi_turn_base_68` | Extra | Pass | Fail | Pass |

## Guard results

The combined ranking took 202.1 seconds excluding warm-up. Peak GPU sensor readings were 84.0 and 77.0 °C. The guard recorded 0 bytes of swap and 0 bytes of spill. Neither stage recorded a GPU fault or draft-head timeout. Both released their locks and left no KFD clients.

One run cannot establish long-term stability or attribute every changed response to the settings. The last hub quality score of 54.9 predates the draft-head workaround and automatic guidance.

## Production validation

After owner approval, only Qwen4 Strata switched to the tested guidance adapter. The previous runtime remains available. Both AMD repositories retain rollback copies of the profile, qualification record, runtime metadata and route catalog, verified against the prior revisions. The public reference still requires local qualification.

The hub loaded the combined package in 24.8 s. The process exposed both GPUs with `STRATA_DF2_HEAD_SPLIT=0`. The log confirmed the main output head was split and DFlash2 was active. The strict read-tool call and matching follow-up passed. The client recorded 5,729 prompt tokens, 40 output tokens, zero cached tokens, 1.30 s to first token, 4,408.2 prompt tokens/s and 229.5 decode tokens/s. The backend unloaded cleanly with no new GPU fault or draft-head timeout.

The production check validates the tool round trip. The 72.8 score comes from the isolated run above. No new production quality ranking or sustained throughput test was run.
