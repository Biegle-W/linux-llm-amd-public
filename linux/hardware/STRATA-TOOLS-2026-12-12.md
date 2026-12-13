# Qwen4 Strata tool handling on dual RX 7900 XTX, December 12, 2026

The live Qwen4 Strata route now preserves parallel call IDs and decodes booleans according to the tool schema. **The rerun passed 2 of 9 core episodes and 5 of all 15 episodes.** Multi-step work still needs oversight. [Radiance IQ8R](CURRENT-AMD-BENCHMARKS.md#short-tool-use-ranking) remains the strongest of these three Qwen4 routes on this test.

## What failed

Offline replay of the [original production run](AMD-RUN-2026-12-12.md) reproduced the recorded episode scores. The model sometimes emitted capitalized boolean values in XML. The [pinned frontend](https://github.com/nicejunjie/Strata-rdna3/blob/1789baa73c1d6b7ed44a33dec9100a8548fd95cb/serve/frontend.py) fell back to strings after JSON decoding failed. In the [simulator](quant-eval/tooluse/fast_amd/bfcl/environments/vehicle_control.py), a nonempty string containing False is truthy. In five core and three additional episodes this affected calls intended to change a simulated lock. Repeated attempts accounted for 29 mistyped arguments.

The [patch](patches/strata-rdna3-1789baa-tools.patch) recognizes true and false case-insensitively for explicitly boolean fields in complete and streamed XML and JSON tool calls. String fields keep their text. Unknown words do not become booleans. OpenAI history now carries call IDs and result IDs to the Qwen4 template so reversed parallel results can be restored to call order. This second issue was reproduced offline. The benchmark returns results in order, so no score gain is attributed to it.

## Verification

The [offline regressions](patches/check_strata_tools.py) reproduced 20 failing subcases on the old adapter. The new copy passed all three regression tests and 81 upstream frontend tests. Applying the patch in a clean copy of the original control tree reproduced the deployed frontend byte for byte. Run the check with the Strata Python environment, passing the control directory and the installed Qwen4 chat template path.

Both isolated and production hub validations passed the strict DSH read and follow-up. The hub loaded in 17.02 seconds. The uncached 5,726-token first request produced 39 tokens, with 1.28 seconds to first token and 231.6 client decode tokens/s. This short buffered response gives no new sustained speed estimate. Both production sessions unloaded cleanly.

| Shared BFCL v4 measure | Original TP2 | Patched TP2 |
|---|---:|---:|
| Single turns | 35/40 | 35/40 |
| Core episodes | 0/9 | 2/9 |
| All episodes | 1/15 | 5/15 |
| Main score | 43.8 | 54.9 |
| Supplemental score | 47.1 | 60.4 |
| Incorrectly typed boolean arguments | 29 | 0 |
| Correctly typed boolean arguments | 0 | 8 |

Both runs completed the [same 55 items](../benchmarks/shared/tooluse-short-manifest.json) without timeouts. Temperature 0.6, top-p 0.95, 2,048 output cap and thinking as served were unchanged. The model took fewer retry steps in the affected cases. There was one sampled rerun, so individual score differences can also reflect sampling. The four newly passing episodes all previously contained mistyped booleans. See [aggregate results and episode replay](results/strata-tools-2026-12-12.json).

## Seven remaining core failures

| Episode | First failed check |
|---|---|
| base 138 | The model questioned an incomplete order and withheld the requested notification. |
| miss param 84 | It acted before clarification and made no call on the clarification turn. |
| base 184 | The outgoing message omitted a final period required by the exact state check. |
| miss param 27 | It created a ticket early and answered the follow-up without another tool call. |
| miss func 5 | A sorting action did not produce the expected file-read result. |
| miss param 68 | It released the simulated brake after starting, changing the final state. |
| miss func 85 | It started before refueling, so the required combined engine and fuel result was missing. |

No further argument conversion failure was evident in these traces. The patch leaves user text, tool selection, action order, benchmark prompts and grading unchanged. No model-specific answers or automatic retries were added.

## Deployment

Only the Qwen4 Strata control code changed. The binary SHA-256 starts with `cdd4993f7003`. The new frontend hash starts with `0cef41c85abd`. Weights, sampling, TP2, KV settings, DFlash2 and context are unchanged. The [runtime handoff](../network/LINUX-LLM-RUNTIME-HANDOFF.md) identifies the prior TP2 package for rollback. Restore its matching profile and seals together before validation. The earlier broad ranking and sustained generation measurements predate this adapter change.
