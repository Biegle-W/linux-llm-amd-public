# Qwen4 Strata automatic tool guidance · December 12, 2026

The isolated candidate scored 72.8 with 5/9 core episodes. The hub rerun stopped on a GPU page fault. The previous adapter was restored and its 54.9 score stands.

## Hub incident and rollback

The isolated candidate recovered missing parameter 84 and 27 and base 184. It retained both earlier core passes, gained one single turn and lost supplemental base 68. Four of the seven original core failures remained. Only Qwen4 Strata switched to the candidate.

The strict DSH read and follow-up passed through the hub with a clean unload. The cold load took 18.8 s. The client recorded 5,725 prompt tokens, 38 output tokens, zero cached tokens, 1.30 s to first token and 264.5 tokens/s decode. The separate 55-item hub rerun loaded in 17.0 s and stopped before the runner wrote results. No partial score was assigned.

At about 20:38 Toronto time, Strata logged a DFlash2 draft-head split timeout followed by a GPU memory access fault. Both GPUs reported gfxhub page faults for the same process at the same page. The last sample showed 76 and 72 °C GPU maxima and 24,327 MiB of available system memory. The evidence does not establish why the fault occurred or whether the guidance contributed.

The guard stopped the test and kept the AMD GPU fault hold. The hold blocked managed unload. The owned launcher shut down on SIGTERM, leaving no Strata process or KFD client. The hub still reported the old active model under reservation. Both sets of route files matched their pretrial versions after rollback and runtime pin checks passed. No GPU retry or reboot was performed. Owner release is required before GPU work. Reconcile hub state and check kernel logs and device health before a guarded validation of the restored adapter. Keep the candidate isolated pending investigation of the split timeout.

The [seven-case trial](STRATA-FOLLOWUP-2026-12-12.md) informed the [candidate](patches/strata-qwen4-auto.patch). It supplies guidance for Qwen4 Strata Chat Completions when tools are available, tool choice is automatic, the conversation starts with a user and no client system or developer message is present. It asks for missing decisions and checks prerequisites before dependent actions. Forced or disabled tools, ordinary chat and Responses keep their previous behavior.

## Full comparison

Both RX 7900 XTX cards ran Strata-rdna3 1789baa TP2, UD-IQ4_XS, INT8 KV, DFlash2 and a 131,072-token limit. The engine binary and weights stayed fixed. All runs used the same [55 IDs](../benchmarks/shared/tooluse-short-manifest.json), grading code and sampling settings. The shared score weights 40 single turns and nine core episodes equally as groups. The expanded score uses all 15 episodes instead of nine. [Item outcomes and aggregates](results/strata-auto-2026-12-12.json) omit prompts and replies. Load times in that file measure the runner warm-up.

| Run | Single /40 | Core /9 | Score /100 | All episodes /15 | Expanded /100 | Timeouts | Item time (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Previous hub | 35 | 2 | 54.9 | 5 | 60.4 | 0 | 194.8 |
| Isolated | 36 | 5 | 72.8 | 7 | 68.3 | 0 | 197.3 |

## Episode detail

| Episode | Group | Previous hub | Isolated |
|---|---|---|---|
| base 138 | Core | Fail | Fail |
| miss param 84 | Core | Fail | Pass |
| miss func 87 | Core | Pass | Pass |
| base 184 | Core | Fail | Pass |
| miss param 27 | Core | Fail | Pass |
| miss func 5 | Core | Fail | Fail |
| base 71 | Core | Pass | Pass |
| miss param 68 | Core | Fail | Fail |
| miss func 85 | Core | Fail | Fail |
| base 27 | Extra | Pass | Pass |
| miss param 184 | Extra | Fail | Fail |
| miss func 184 | Extra | Fail | Fail |
| base 68 | Extra | Pass | Fail |
| miss param 86 | Extra | Pass | Pass |
| miss func 72 | Extra | Fail | Fail |

The isolated guard passed and released its resources. The six offline adapter checks passed. Sampling can change later turns, so treat these as individual runs. Review multi-step actions before relying on them.
