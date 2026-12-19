# Mistral 5 Nano and Muse Glimmer 1.5 in production

December 19, 2026 · Owner decision: "Add muse and mistral to production and test muse for both card." The hub now serves twelve routes. The ten existing routes and their engines are unchanged.

| API model ID | Engine | Weights | Placement | Context |
|---|---|---|---|---:|
| `mistral-5-nano-maya` | Maya 1.2.31 (`3c63a56cafd8`) `maya-nemochonk` | Mistral 5 Nano Maya-M IQ3_S, 45.93 GB | Both cards, layer split, 121 of 14,336 routed experts in RAM | 32,768 |
| `muse-glimmer-1.5-llamacpp` | llama.cpp HIP `76559a2ae2a0` | Meta INT4 Q4_K GGUF, DFlash drafter and vision projector, 19.23 GB | Both cards, layer split 1:1 | 131,072 |

Both are AMD-only API names. The settings are those of the isolated trials: [Mistral 5 Nano](MISTRAL-5-NANO-MAYA-2026-12-19.md), [Muse Glimmer 1.5](MUSE-GLIMMER-1.5-LLAMA-2026-12-19.md) and its [two-card validation](NEW-MODEL-QUALITY-2026-12-19.md#two-card-glimmer-validation). llama.cpp remains the owner's stopgap for Glimmer until another engine runs 1.5 on gfx1100 ([engine review](FORUM-OPTIMIZATION-SOURCES.md#muse-glimmer-15-engines-december-19-2026)).

## Hub validation

Each route made one strict DSH read-tool round trip through the hub, returned the exact marker and unloaded.

| Route | Ready (s) | Input | First token (s) | Input tok/s | Output | Client decode tok/s | Engine decode tok/s | Peak junction | Strict DSH |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| `mistral-5-nano-maya` | 107.1 | 5,629 | 2.84 | 1,981.9 | 38 | 92.5 | 84.8 | 40 °C and 39 °C | Pass |
| `muse-glimmer-1.5-llamacpp`, first run | 2.0 | 6,072 | 30.55 | — | 70 | — | 113.6 | 65 °C and 54 °C | Pass |
| `muse-glimmer-1.5-llamacpp`, preloaded repeat | 8.3 | 6,072 | 4.17 | 1,455.2 | 76 | 228.4 | 126.7 | 68 °C and 63 °C | Pass |

- **Glimmer loads on the first request.** The llama.cpp backend reports ready once its router is up and loads the model when the first request arrives. The first run's 30.55 s to first token therefore includes the model load, so it gives no input rate. The engine log for that step shows 1,583.3 tok/s prompt and 113.6 tok/s decode. The repeat loaded the model first and supplies the client timing. Clients should expect the first reply after a start to take about 30 s longer.
- **Drafter.** The Glimmer drafter kept 64 of 75 drafted tokens on the first run and 69 of 90 on the repeat. Client decode on these short answers is bursty; treat the engine figure as the steadier one.
- **Nano.** The engine log shows 2,058.5 tok/s prompt and 84.8 tok/s decode for the first step, with 27 of 36 drafted tokens kept. Ready time covers the backend start and the weight load.
- No swap, VRAM spill, kernel fault, leftover compute client or hold in any run.

## Glimmer on one and two cards

Each isolated stage first passed the strict DSH check, then answered the same fixed requests at temperature 0: a 1,024-token prose answer, a 1,024-token Python answer and a 25,323-token ledger with one lookup. The three configurations produced the same answers.

| Configuration | Context | Prose decode tok/s | Code decode tok/s | 25K prompt read tok/s | Lowest free VRAM |
|---|---:|---:|---:|---:|---|
| One card, drafter | 32,768 | 64.8 | 126.1 | 993.9 | 6.36 GiB |
| Two cards, layer split, drafter and vision projector | 131,072 | 52.8 | 102.8 | 1,487.4 | 10.37 and 13.05 GiB |
| Two cards, `tensor` split, no drafter or projector | 131,072 | 57.2 | 57.0 | 1,242.6 | 15.23 and 15.23 GiB |
| Two cards, `tensor` split, drafter and projector | 131,072 | Aborted on load | | | |

- **Two cards with the layer split** generate about 19% slower than one card and read a long prompt about 50% faster. They leave room for 131K context, the drafter and the projector together.
- **Image input works on two cards.** One request with a red and blue test image returned "red blue".
- **The experimental `tensor` split** runs both cards in parallel. It works without the drafter, at about 57 tok/s. With the drafter it aborts at the first decode on an assertion in `ggml-backend-meta.cpp`. The cards returned clean and no fault was logged. Without the drafter it is slower than either drafted configuration on code.
- All three lookups returned the exact value. These are single runs of each request.

The route uses the two-card layer split because it carries the 131K context and image input. One card with the drafter remains the faster choice for generation at 32K. No upstream report on the `tensor` split abort was checked: web search was unavailable during this run.

## What changed

- **Nano engine.** The Maya 1.2.31 `maya-nemochonk` build is pinned in `runtimes/maya-1231-nano-20261219/source` and sealed in the native registry with its tokenizer files and both weight shards. GLM and DeepSeek stay on Maya 1.2.30.
- **Admission.** The native admission check accepts the Nano engine only with its tested placement: both cards named, a 2 GiB reserve per card and its GGUF read in place. The Maya router derives its startup floor from that reserve.
- **Daily updates.** The Maya build now includes `maya-nemochonk`, so the next Maya update moves all three Maya routes together. llama.cpp has an enabled route again, so each llama.cpp update validates Glimmer.
- **Weights.** Nano's 45.93 GB stay on shared NVMe and Glimmer's 19.23 GB on shared SATA. Both are now active route weights.
- **Rankings.** The [December 19 quality scores](NEW-MODEL-QUALITY-2026-12-19.md) enter the route tables: Glimmer 38/45 broad and 55.4/100 tools, Nano 34/45 and 54.9/100. They were measured on isolated servers before the routes existed, Glimmer on one card.

## Limits

- **Nano VRAM is tight.** The isolated runs left 1.33 to 1.53 GiB free per card. A larger context or its vision projector needs its own check.
- **Thinking.** Glimmer has no thinking-off switch and runs at `reasoning_effort` low. Nano accepts the switch but still thinks briefly.
- **Nano shutdown.** In the isolated trial the engine did not exit within 50 s of the stop signal. The hub unload completed normally in this validation.
- Sustained generation, full-context retrieval and multi-image input were not tested on either route.

## Rollback

Disable `mistral-5-nano-maya` in `dsh/maya-profiles.json`, and remove `muse-glimmer-1.5-llamacpp` from `dsh/llama-runtime.json` and set it disabled in `dsh/models.json`. The other routes do not depend on either. Deleting the weights needs owner approval.
