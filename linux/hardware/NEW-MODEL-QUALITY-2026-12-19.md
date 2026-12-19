# Quality tests for Muse Glimmer 1.5 and Mistral 5 Nano

December 19, 2026 · Owner-requested quality tests on isolated side servers, plus a two-card Glimmer validation. No route was added and the ten enabled routes are unchanged.

Setups are those of the validation reports: [Mistral 5 Nano](MISTRAL-5-NANO-MAYA-2026-12-19.md) on Maya 1.2.31 with Maya-M IQ3_S across both cards, and [Muse Glimmer 1.5](MUSE-GLIMMER-1.5-LLAMA-2026-12-19.md) on llama.cpp HIP 76559a2 with Meta's INT4 Q4_K GGUF and DFlash drafter on one card. Both served 32,768 tokens.

## Scores

| Model | Broad /45 | Core /30 | All 144 | Tools /100 | Single-turn /40 | Episodes /9 | gBench six cases |
|---|---:|---:|---:|---:|---:|---:|---|
| Muse Glimmer 1.5 INT4 Q4_K · llama.cpp + DFlash | **38** | 26 | 117 | 55.4 | 31 | 3 | 6 of 6 |
| Mistral 5 Nano Maya-M IQ3_S · Maya | 34 | 24 | 111 | 54.9 | 35 | 2 | 2 passed, 4 harness errors |

Broad is the [rank tier](../benchmarks/shared/rank/README.md): strict correct answers on the first 45 frozen items at temperature 0. Tools is the short tool-use test: 50 × single-turn / 40 + 50 × episodes / 9. Each test ran once.

For orientation, the enabled routes score 22 to 37 on Broad and 53.6 to 77.1 on Tools in the [current results](CURRENT-AMD-BENCHMARKS.md). Those were measured on earlier dates and builds, and nothing was rerun, so treat differences of a few items as ties. On that basis Glimmer sits at the top of the broad ranking and Nano near the middle; both sit in the lower half for tool use, mainly because few multi-turn episodes passed.

## Details

| | Muse Glimmer 1.5 | Mistral 5 Nano |
|---|---|---|
| Rank class and budget | small, 15 min | large, 30 min |
| Rank items answered / capped | 144 / 1 | 144 / 2 |
| Core by category (code, instruction, knowledge, math, reasoning, tools) | 3/4, 4/4, 8/8, 5/5, 2/4, 4/5 | 2/4, 4/4, 8/8, 5/5, 2/4, 3/5 |
| Tool-use group, item time | small, 338 s | large, 1,069 s |
| Tool-use timeouts | 0 | 0 |
| Whole stage including load | 18 min | 36 min |
| Lowest free VRAM | 5.89 GiB (one card) | 1.53 and 1.33 GiB |
| Peak junction | 84 °C | 60 °C and 60 °C |
| Swap, VRAM spill, kernel faults | none | none |

## Caveats

- **Thinking.** The rank tier asks for thinking off. Glimmer has no off switch and ran at `reasoning_effort` low. Nano accepted the switch but its engine log still showed thinking spans. The tool-use test runs thinking as served: low for Glimmer, the engine default for Nano.
- **Nano gBench.** The four chat-template cases need a Hugging Face tokenizer for their leak check. Nano ships only a Tekken tokenizer, so the harness could not run them. These are harness errors, not model failures. Both tool-call cases passed.
- **Glimmer teardown.** All three Glimmer tests completed and the results were saved. The stage guard then reported an error at shutdown because the runner's final status was not one it recognises. The worker had exited, the lock was released and no compute client or fault remained.
- **Drafter.** Glimmer ran with the DFlash drafter; drafts are verified by the model, so scores should match a run without it, but that was not tested.

## Two-card Glimmer validation

The same build split the model's layers across both cards with 131,072 context, the DFlash drafter and the vision projector loaded. The strict DSH read-tool round trip passed and the server unloaded.

| Load (s) | Input | First token (s) | Input tok/s | Output | Engine decode tok/s | Lowest free VRAM | Peak junction | Strict DSH |
|---:|---:|---:|---:|---:|---:|---|---|---|
| 10.96 | 6,070 | 4.75 | 1,276.8 | 73 | 124.2 | 10.54 and 13.05 GiB | 71 °C and 63 °C | Pass |

The drafter kept 66 of 90 drafted tokens on the first step. One short sample cannot show whether two cards are faster or slower than one. It does show that 131K context, the drafter and the projector fit together with more than 10 GiB free on each card. Images were not sent; the projector was only loaded. The build also offers an experimental `tensor` split mode, which was not tested.
