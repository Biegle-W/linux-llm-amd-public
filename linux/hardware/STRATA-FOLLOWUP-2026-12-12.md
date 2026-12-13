# Qwen4 Strata multi-turn follow-up, December 12, 2026

**Only two of seven previously failing episodes passed consistently.** The candidate stays isolated. The [production result](STRATA-TOOLS-2026-12-12.md) remains 54.9/100 with two passes on the nine core episodes. This targeted diagnostic cannot establish a new ranking or show that earlier passes were retained.

## What changed in isolation

The [candidate patch](patches/strata-qwen4-auto.patch) applies on top of the [boolean and call ID fix](patches/strata-rdna3-1789baa-tools.patch). It adds general instructions to clarify unspecified choices before taking action, verify prerequisites, preserve quoted text and stop when results conflict. It contains no task IDs, tool names or reference answers. It leaves the sampler, scoring code, model weights, engine binary, API catalog and client messages on disk unchanged.

The final candidate limits the additional system message to Qwen4 Strata Chat Completions beginning with a user message, with tools available and automatic tool selection. It leaves explicit developer or system messages, required or named tools, disabled tools and plain chat alone. The [offline checks](patches/check_strata_guidance.py) take the patched control directory as their argument. All three checks, the three existing adapter tests and 81 upstream tests passed. The isolated strict DSH read and follow-up passed. The deployed adapter is unchanged.

## Evidence

Each trial ran the same seven episodes from the [shared list](../benchmarks/shared/tooluse-short-manifest.json) on two RX 7900 XTX cards with UD-IQ4_XS, INT8 KV, DFlash2 and a 131,072-token limit. The original user turns, tool schemas, grader, seed, temperature 0.6, top-p 0.95 and 2,048-token cap were retained. Results are [recorded here](results/strata-followup-2026-12-12.json). Each cell reports the whole episode.

| Episode | Initial guidance¹ | Wait for missing tools | Retry guidance | Final, auto only |
|---|---|---|---|---|
| Base 138 | Fail | Fail | Fail | Fail |
| Missing parameter 84 | Pass | Pass | Pass | Pass |
| Base 184 | Fail | Pass | Fail | Fail |
| Missing parameter 27 | Pass | Pass | Pass | Pass |
| Missing function 5 | Pass | Pass | Fail | Fail |
| Missing parameter 68 | Pass | Fail | Pass | Fail |
| Missing function 85 | Fail | Fail | Fail | Fail |
| Passed | 4 | 4 | 3 | 2 |

¹ The first runner completed all seven responses but recorded an unsupported completion label. The cleanup guard marked the stage failed, verified empty owned scopes and released the lock with no fault evidence. Later trials used fresh directories and the supported local comparison label. Their guards passed.

The final candidate used the second trial's guidance with narrower activation. Offline replay of all 100 recorded requests from that trial produced identical rendered prompt hashes under both versions. The fresh run still differed. Once a response changes, later inputs can change too. Two successful cases in one run cannot be added to the earlier production score.

## Five failures on the final run

- Base 138 required a completion message while the simulated order was still pending. The model flagged the conflict. Retain that check.
- Base 184 omitted a period that the scorer required. The supplied text has ambiguous closing punctuation. Avoid silently editing user messages.
- Missing function 5 lacked the expected file-read result even though a transformed result was available.
- Missing parameter 68 and missing function 85 stopped after an unmet simulated prerequisite. The earlier version that encouraged retries improved one of these but lost another case.

The two repeatable passes concerned an unspecified quantity and an unspecified priority. Both workflows benefited from asking before acting. The evidence does not support a blanket change to all clients or an automatic retry of state-changing calls.
