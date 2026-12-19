# Mistral 5 Nano on two RX 7900 XTX cards

December 19, 2026 · Isolated validation only. The ten enabled routes and the production Maya 1.2.30 build are unchanged.

[Mistral 5 Nano](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview) (`NemoChonk-Nano-95B-A7B-Preview`, 95 B parameters, 7 B active) ran on its dedicated Maya engine with the [Maya-M IQ3_S weights](https://huggingface.co/peasantsmith/NemoChonk-Nano-95B-A7B-Preview-Maya-GGUF/tree/89cb2ae0efe74029f0112f2d41bcd91a1a1f5025/Maya-M). It made one read call, consumed the result, returned the exact marker and unloaded.

## Validation result

| Engine | Context | Load (s) | Input | First token (s) | Input tok/s | Output | Decode tok/s | Strict DSH |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Maya 1.2.31 `maya-nemochonk` (3c63a56cafd8) | 32,768 | 48.53 | 5,631 | 2.80 | 2,012.8 | 81 | 66.4 | Pass |

Client timing covers the first uncached step with a 128-token output cap. Input rate is prompt tokens divided by time to first token, excluding load. The engine log reported 2,070.5 tok/s prompt and 64.7 tok/s decode for the same step, and 81.1 tok/s over the 45-token second step. This is one short validation sample. Sustained speed, long context, quality and vision remain untested.

## Setup

- **Engine:** [Maya v1.2.31](https://github.com/mw00/project-maya/releases/tag/v1.2.31), commit `3c63a56cafd8`, target `maya-nemochonk` built for gfx1100 against the pinned ROCm 7.2.3 SDK in an isolated stage. Binary SHA-256 `d8343520413f…cd26fe`. Production GLM and DeepSeek stay on 1.2.30.
- **Weights:** two shards, 45,926,150,688 bytes. Both SHA-256 values matched the published `SHA256SUMS`. They sit on shared NVMe (71% used afterwards), linked from `models/streaming/Maya/NemoChonk-Nano-Maya-M` with the extracted tokenizer and chat template.
- **Arguments:** `--backend hip --gpus 0,1 --max-context 32768 --kv auto --reserve-gb 2.0 --drafting auto`, upstream default sampling (temperature 1.0, top-p 1.0, min-p 0.005). No vision projector.

## Placement and guards

The engine split layers across the cards, 19 layers and 19.8 GiB on GPU 0, 21 layers plus the MTP block and 21.2 GiB on GPU 1. Of the routed experts, 14,215 stayed in VRAM, 121 ran from RAM on the CPU and none streamed from SSD. The KV cache needs 0.35 GiB at the full 32K context.

| Guard | Reading |
|---|---|
| Lowest free VRAM | 1.53 GiB and 1.34 GiB |
| Lowest available RAM | 53.97 GiB |
| Owned swap and VRAM spill | 0 |
| Peak junction temperature | 46 °C and 44 °C |
| Kernel faults, leftover compute clients | None |

Built-in MTP and prompt-lookup drafting kept 42 of 72 drafted tokens on the first step. The expert cache hit rate was 99.3%.

## Observations

- The harness asked for thinking off. The engine still reported a short thinking span on the first step (47 tokens), and the tool call fitted within the 128-token cap. A route would need the thinking level pinned and checked.
- After the test the server sent SIGTERM and the engine did not exit within 50 s, so the serving layer stopped it. Both cards returned to idle and the guard found no leftover client.
- Free VRAM is close to the 2 GiB engine reserve on both cards. Larger contexts or the 3.34 GB vision projector need their own check.

## Sources

[Maya's v1.2.31 notes](https://github.com/mw00/project-maya/releases/tag/v1.2.31) report 106.2 tok/s decode and 2,520 tok/s on a 2K prompt for Maya-M on one RX 7900 XTX plus host RAM. That is the maintainer's benchmark on another system, not a measurement here. See the [community source log](FORUM-OPTIMIZATION-SOURCES.md#mistral-5-nano-december-19-2026).
