# Current AMD runtime handoff — December 19, 2026

This is the current operational summary for Linux, Windows and phone API clients. Read the root [rules](../../REFERENCE.md) first. Dated history is in the [changelog](../hardware/CHANGELOG.md) and [engine update ledger](../hardware/DAILY-UPDATES.md); they are not startup reading.

## State in one paragraph

**ComfyUI 0.49.0** now uses the [H3 rotation fix](../graphics/H3-768P-2026-12-18.md#production-promotion) on both TP2 ranks. The 4 GiB reserve and CPU offload apply only during projected H3 video jobs. Keep the original vendor core for rollback. All seven workflows and the 362-frame regression passed. Twelve qualified routes are enabled behind one OpenAI-compatible gateway on TCP 10000 (eight shared API names and four AMD-only routes: two Radiance, Mistral 5 Nano and Muse Glimmer 1.5). [Mistral 5 Nano and Muse Glimmer 1.5](../hardware/GLIMMER-NANO-PRODUCTION-2026-12-19.md) became routes on December 19 and passed strict hub validation. Nano runs its own pinned Maya 1.2.31 `maya-nemochonk` build while GLM and DeepSeek stay on 1.2.30. Glimmer runs on llama.cpp as the owner's stopgap, with layers split across both cards, the DFlash drafter and the vision projector. Its first request after a start includes the model load. One backend is held at a time and unloaded after 600 s idle. [December 18 validation](../hardware/RADIANCE-GLM-FIXES-2026-12-18.md) passed on both Radiance routes and GLM. The hub cleared both latches. Retain the gather and 2.9.0 builds for rollback. GLM uses GPU prefill, the gfx1100 hipBLASLt 100202 table, sequential warm-up and four SSD read chunks. DeepSeek splits layers across GPUs despite the TP2 request. Keep its existing 28 GB file-cache warm-up. Qwen4 Strata passed the strict hub check with both GPUs on the main model and one GPU on the DFlash2 draft head. Both [Radiance TP2 routes](../hardware/RADIANCE-RAM-2026-12-14.md) passed strict hub validation and scored 30/45 (IQ4R-V4) and 32/45 (IQ8R) on December 17. The patched loader must pack shards on the CPU. Keep peer access off for IQ8R. Both passed [isolated 130,579-token retrieval](../hardware/RADIANCE-LONG-CONTEXT-2026-12-12.md). All large streaming weights sit on `/mnt/shared-nvme/LLM-Models` (GLM, DeepSeek, Flash-Next, Inkling, Hy4-Flash, Radiance) and `/mnt/shared` (Qwen3.8-27B, Qwen4 Strata, ComfyUI graphics), with symlinks under `models/streaming/` and relaxed exFAT seal identity checks (`filesystem_uuid + size + mtime`). The [December 13 audit](../hardware/REPO-AUDIT-2026-12-13.md) removed 13.1 GB of obsolete Maya build products and preserved all runtime and rollback copies. Maya DeepSeek leaves ~1 GiB free on the display card and refuses to start while desktop GPU apps hold VRAM there. Daily agent maintenance runs at 03:00 Toronto time for Maya, llama.cpp, Strata including Qwen4, vLLM, SGLang, Radiance and ComfyUI. Validate eligible updates individually and roll back failed changes. The retired systemd updater stays disabled.

[Maya 1214 production](../hardware/MAYA-1214-128K-2026-12-14.md) keeps `deepseek-v4.1-flash-maya`. The AMD DeepSeek Strata alias is retired. Shared NVMe fell to 65.82% used. The 1017 GGUF set was removed. Restoring either disabled route requires reacquiring the weights.

## First five minutes

```bash
cd /opt/local-llm && git status --short && git -C ../local-llm-public status --short
ls hardware/generated/GPU-LOCK 2>/dev/null || echo "no lock or hold"
systemctl --user list-timers 'llm-*' --no-pager
systemctl --user is-active local-llm-hub.service local-llm-api.service
pgrep -af 'router|strata|maya|vllm|sglang|llama-server|comfy' | cut -c1-160
sed -n 1,40p hardware/generated/WEIGHTS-TRACKER.md   # drives, use %, idle weights
uname -r   # expect 7.0.14-42-vmpt1
```

Eight shared API names cover seven model families. AMD and NVIDIA DeepSeek revisions differ. Validation now uses the same strict two-step DSH task and client timing definitions. Both servers rank the first 45 frozen items and report core and coverage separately.

## Enabled routes

| API model ID | Engine | Weights | Mode | Context | Key settings |
|---|---|---|---|---:|---|
| `qwen3.8-27b-vllm` | vLLM TP2 (`0.33.0rc1.dev229`) | Qwen3.8-27B AutoRound W4A16 | VRAM (both cards) | 163,840 | compiled MTP3, BF16 KV |
| `qwen3.8-27b-sglang-dflash2` | SGLang TP2 (`f84475ccf593`) | same Qwen3.8-27B weights + DFlash2 drafter | VRAM (both cards) | 163,840 | BF16 KV, prefix cache |
| `qwen3.8-flash-next-iq3_xxs` | Strata `v0.2.34` (upstream) | Qwen3.8-Flash-Next GSQ-RCO IQ3_XXS (`/mnt/shared-nvme`) | SSD streaming (both cards) | 262,144 | sealed package in `runtimes/strata-0234-20261219/`, config `dsh/strata-iq3-upstream-profile.json`, `"sampling": {"temperature": 0}`, layer split 26, `STRATA_HC_Q8=0` |
| `inkling-2-mini-sq-20-strata-2gpu` | Strata `v0.2.34` `strata-inkling` | Inkling 2 Mini SQ-20 `.strata` + Vision (`/mnt/shared-nvme`) | VRAM (both cards, EP; ~9.6 GB on display card) | 262,144 | sealed package in `runtimes/strata-0234-20261219/`, `--gpus 1,0 --ep-split 0.6`, `--kv fp16`, DFlash 2 drafter (`dflash2.safetensors` beside model), thinking always off |
| `hy4-flash-sq-64-strata` | Strata `v0.2.34` `strata-hy4` | Tencent Hy4-Flash SQ-64 `.strata` + Engram Q8 + Vision (`/mnt/shared-nvme`) | VRAM + RAM (both cards: ~34 GB VRAM, 22 GB RAM, ~36 GiB RAM free) | 32,768 | sealed package in `runtimes/strata-0234-20261219/`, config `dsh/strata-hy4-flash-sq64-2gpu-profile.json`, `--vram-experts-gb 32.0 --ram-experts-gb 24.5`, `HY4_DEC_PCIE_SHARE=0`, `HY4_HIP_PEERS=1`, vision on |
| `qwen4-35b-radiance-iq4r` | Radiance 2.10.1 host-fence | Qwen4-35B-A3B IQ4R-V4 | TP2, P2P on | 131,072 | DFlash2, BF16 KV, RAM n-grams |
| `qwen4-35b-radiance-iq8r` | Radiance 2.10.1 host-fence | Qwen4-35B-A3B IQ8R | TP2, P2P off | 131,072 | DFlash2, BF16 KV, RAM n-grams |
| `qwen4-35b-strata` | Strata-rdna3 `ec46280` + Q4_K down and tool patches plus automatic tool guidance | UD-IQ4_XS on shared SATA | TP2, PLE locked in RAM | 131,072 | DFlash2 with single-GPU draft head, INT8 KV, 5,120 experts per GPU |
| `deepseek-v4.1-flash-1214-maya-atomic-iq1_m` | Maya 1.2.30 (`7faecada4bf6`) | DeepSeek 1214 AtomicChat IQ1_M (`/mnt/shared-nvme`) | SSD streaming (both cards) | 131,072 | expert profile, `64gb-q1-v1` tier, reserve 2048 MiB, 20 threads |
| `glm-5.3-flash-maya` | Maya 1.2.30 (`7faecada4bf6`) | GLM-5.3-Flash Maya-S v2 IQ2_XXS (`/mnt/shared-nvme`) | SSD streaming (both cards) | 32,768 | `MAYA_GLM_RAM_GB=40`, `MAYA_GLM_PREFILL_CPU=0`, expert profile, reserves 2048/2048 MiB |
| `mistral-5-nano-maya` | Maya 1.2.31 (`3c63a56cafd8`) `maya-nemochonk` | Mistral 5 Nano Maya-M IQ3_S (`/mnt/shared-nvme`) | VRAM (both cards, layer split; 121 experts in RAM) | 32,768 | `--gpus 0,1 --reserve-gb 2.0 --kv auto --drafting auto` (built-in MTP and prompt lookup), reasoning effort high, 1.3–1.5 GiB free per card |
| `muse-glimmer-1.5-llamacpp` | llama.cpp HIP `76559a2ae2a0` | Muse Glimmer 1.5 30B Meta INT4 Q4_K + DFlash drafter + vision projector (`/mnt/shared`) | VRAM (both cards, layer split 1:1) | 131,072 | `spec-type draft-dflash`, draft max 15, FP16 KV, `reasoning_effort` low (no off switch), image input on, model loads on the first request |

- **API names (owner, November 26):** clients see the shared names in [`benchmarks/shared/models.json`](../benchmarks/shared/README.md#api-names) through the gateway (`/v1/models`, requests and responses), matching the NVIDIA server. The two AMD-only Radiance routes use their exact IDs. Internal route IDs remain accepted; loopback hub (`127.0.0.1:30100`) and DSH use internal IDs.
- **Registries & seals:** `dsh/models.json` and `dsh/models-hip.ini` (llama; `muse-glimmer-1.5-llamacpp` since Dec 19, with its VRAM-only plan in `dsh/moe-offload.json`), `dsh/vllm-profiles.json`, `dsh/sglang-profiles.json`, `dsh/strata-profiles.json`, `dsh/maya-profiles.json`, `dsh/radiance-profiles.json`, `dsh/qualified-native-profiles.json` (5 seals including GLM, Maya 1214, Mistral 5 Nano and both disabled 1017 profiles), and `dsh/qualified-strata-qwen-profiles.json` (5 seals: Flash-Next, 2-GPU Inkling, retired 1-GPU Inkling, Hy4-Flash, Qwen4-35B). `dsh/model_catalog.py` combines them.
- **Testing policy (owner, Dec 4):** Engine/route/weight updates run only the strict validation test (one DSH read-tool round trip + owned unload per touched route). Quality tests (gBench `run_golden.py --engine-check`, quick quality test, broad rank tier, short tool-use test, 216-item suite) run only on request. Main quality ranking: broad [rank tier](../hardware/quant-eval/rank/README.md) (shared in `benchmarks/shared/rank/`). Tool-calling ranking: [short tool-use test](../hardware/quant-eval/tooluse/README.md) (shared 55-item list in `benchmarks/shared/`).
- **Retired routes & weights:** Earlier retired weights (Bolt, Inkling Q8, Empero, Hy4 Maya-M, Kolibri, Ripple) were deleted on December 5; the retired 1017 set was removed December 17. Disabled reference rows stay disabled (`inkling-2-mini-sq-20-strata`, `nemotron-3.5-super-iq3`, `deepseek-v4.1-flash-1017-strata-xs`, `deepseek-v4.1-flash-1017-maya`). Never delete Inkling SQ-20 `.strata` or Hy4-Flash `.strata` files (`inkling-2-mini-sq-20-strata-2gpu` and `hy4-flash-sq-64-strata` use them). Standing rule (Nov 23): when a new model needs space, retired weights may be deleted without asking; active weights always require owner approval.

## Hardware and kernel

- Intel i5-13600KF, ASUS TX GAMING B760M WIFI, 64 GB DDR5 (61.5 GiB visible).
- Two RX 7900 XTX 24 GB behind a PEX880xx switch: Gen4 x16 uplink, x8 per card. PowerColor `0b:00.0` is ROCm 0 (display) and Sapphire `13:00.0` is ROCm 1 (`ROCR_VISIBLE_DEVICES=0,1`, `HIP_VISIBLE_DEVICES=0,1` in `hardware/rocm-env.sh`).
- Kernel `7.0.14-42-vmpt1` is the owner-selected default (stock installed as fallback; build tree `<private kernel build tree>`). Crash-recovery runbook: [working setup](../hardware/AMD-WORKING-SETUP-2026-11-07.md).

## Guards (do not weaken)

- [GPU reservations](../hardware/GUARD-AUDIT-2026-12-17.md) apply to same-backend switches and Desktop startup. Verify the Radiance kernel bundle and RDNA3 plugin alongside the executable.

- 100 °C stop for CPU, GPU edge/junction/memory and SSD; SMART health checks.
- One 1 GiB available-RAM floor for every model load; 128 MiB free VRAM per card while live; dedicated-VRAM spill check; supervisor heartbeat (6 s, 30 s for Maya); phase budgets of 1800 s; owned cleanup within 15 s.
- Native VRAM reserve: ≥ 2048 MiB per card (`MIN_RESERVE_MIB`); Maya and Strata DeepSeek poll up to 15 s for 16 GiB free per card after a switch.
- Fault holds (`hardware/daily-update/fault_hold_policy.py`): a failed guarded stage keeps `GPU-LOCK` as a hold only with real fault evidence (kernel GPU/bus/OOM fault, non-deadline watchdog fault, leftover KFD client, cleanup/thaw error, live worker, or real resource trip); pre-start refusals and guard false alarms release the lock cleanly.
- Resource policy `loading-swap-v5`: device-speed swap allowed with storage/thermal protection. Never disable global swap or touch unrelated apps.
- Hub unloads idle owned LLM backends after 600 s; ComfyUI (`graphics/guarded_comfy.py`) unloads idle hub backends before start, claims a `comfyui` `GPU-LOCK` while running so hub loads cannot collide in VRAM, and auto-unloads after 600 s idle.

## Timers

| Timer | When | Notes |
|---|---|---|
| `llm-daily-update.timer` | **Removed November 9** (owner) | Scripted nightly updates retired. `llm-daily-update-recover.service` remains enabled to roll back interrupted provisional installs. Run manual updates with `hardware/daily-update/manual_update.py` ([ledger](../hardware/DAILY-UPDATES.md)). |
| `llm-weights-tracker.timer` | 04:30 and 10 min after boot | Read-only. Writes `hardware/generated/WEIGHTS-TRACKER.md`/`.json`; alerts on newly unused weights and any drive ≥ 90%. |

## Runtime and source identities

<!-- daily-update:begin -->
**[Engine versions in production](../hardware/ENGINE-UPDATE-2026-12-19.md)** (last update December 19: Maya 1.2.30; Strata 0.2.34 and llama.cpp 76559a2ae2a0; details in `hardware/DAILY-UPDATES.md`):

| Engine | Production |
|---|---|
| llama.cpp | `76559a2ae2a0` (Dec 19; `muse-glimmer-1.5-llamacpp` since Dec 19) |
| Maya Nano | `3c63a56cafd8` (v1.2.31) `maya-nemochonk` in `runtimes/maya-1231-nano-20261219/source` (`mistral-5-nano-maya`) |
| vLLM | `0.33.0rc1.dev229+g3966924d5.rocm72` (`qwen3.8-27b-vllm`) |
| SGLang | `f84475ccf593` (`qwen3.8-27b-sglang-dflash2`) |
| Strata (Flash-Next, Inkling, Hy4-Flash) | upstream `v0.2.34` (`eb6613fa60b2`; `strata` 0.1.84, `strata-inkling` 0.1.83, `strata-hy4` 0.1.83) in `runtimes/strata-0234-20261219/` (rollback in `runtimes/strata-0233-20261217/`) |
| Radiance (pinned) | 2.10.1 `fb0b4a3cfdf4` with [host fences](../hardware/RADIANCE-GLM-FIXES-2026-12-18.md), [gather fix](../hardware/RADIANCE-GATHER-2026-12-17.md) and [CPU shard packing](../hardware/RADIANCE-PRODUCTION-2026-12-12.md), `runtimes/radiance-2.10.1-host-fence/`, `RADIANCE_PACK_SHARDS=1`. Verify both routes before replacing this manual pin. |
| Strata Qwen4 | `ec46280` + Q4_K down and tool patches plus automatic tool guidance in `runtimes/strata-rdna3-ec46280-20261219/` with `dsh/strata-qwen4-35b-a3b-tp2-profile.json` |
| Maya | `7faecada4bf6` (v1.2.30, Dec 19) in `runtimes/daily-update/2026-12-19T-maya-b/` (rollback: `2026-12-17T-maya/`, v1.2.22) |
| Strata DeepSeek (retired) | `13eedf552417` (frozen: upstream removed this engine) in `runtimes/daily-update/2026-11-12T-manual/strata-dsv41/src` |
| Graphics | Isolated [Dual GPU comparison](../graphics/TELA-TP2-2026-12-18.md) passed with pull_bf16 and graphs off after automatic TP2 stalled. [Tela ROCm for MiniMax H3](../graphics/TELA-ROCM-2026-12-18.md) is standalone on GPU 1. See [sources](../hardware/FORUM-OPTIMIZATION-SOURCES.md). Default ComfyUI 0.49.0; see `graphics/runtime-versions.json` |
<!-- daily-update:end -->

Strata and Maya source/binary/profile/backing identities are sealed per profile in `dsh/qualified-native-profiles.json` and `dsh/qualified-strata-qwen-profiles.json`. Retired legacy pins remain separate; they are not the selected native sources.

Public native exports use `/opt/local-llm/qualified-sources` and **`requires-local-validation`** status. Admission rejects them before launch until independently qualified and sealed locally. Machine-specific inode/device/mtime seals are omitted; content hashes remain source-host evidence. Never manufacture a seal or mark passed merely to bypass admission.

ROCm SDK 7.2.3 and isolated runtime libraries are retained (`llm-tools/rocm-sdk`, `llm-tools/rccl-nohostcall`, `llm-tools/rocwmma`). `hardware/rocm-env.sh` selects qualified RCCL peer transport.

**Pinned runtimes and rollback locations**

Keep all of `runtimes/`. The paths below in `hardware/generated/` are rollback material. Production engines run from `runtimes/`.

- Strata DeepSeek: `runtimes/daily-update/2026-11-12T-manual/strata-dsv41/src` (`build-hip/strata-dsv41`).
- Maya 1.2.30 (live) & 1.2.22 (rollback): `runtimes/daily-update/2026-12-19T-maya-b/maya/source` and `runtimes/daily-update/2026-12-17T-maya/maya/source` (pinned copies of the stage folders of the same names under `hardware/generated/daily-update/`)
- Strata 0.2.34 (live) & 0.2.33 (rollback): `runtimes/strata-0234-20261219/` and `runtimes/strata-0233-20261217/` (plus `runtimes/strata-0220-2026-11-23/` for disabled 1-card Inkling seal).
- Strata Qwen4 live and rollback builds are `runtimes/strata-rdna3-ec46280-20261219/` and `runtimes/strata-rdna3-29ab4f2-20261217/`.
- llama.cpp `runtimes/llama-20261219-76559a2/llama.cpp/` with rollback in `runtimes/llama-20261217-0c93da0/llama.cpp/`.
- Maya 1.2.31 Nano build: `runtimes/maya-1231-nano-20261219/source` (`build-hip/maya-nemochonk`). No earlier Nano build exists; rollback is disabling the route.
- ComfyUI source: `/opt/local-llm/qualified-sources/comfyui` (`.venv` links to `runtime/comfyui/.venv`).

## Client access and managed lifecycle

Radiance uses the guarded native router in `--radiance` mode on loopback 30040 and its worker on 30041. The hub supplies the 12 GiB memlock limit. [RAM placement](../hardware/RADIANCE-RAM-2026-12-14.md) copies the 19.07 GiB table on load. It can swap under pressure. See the [source log](../hardware/FORUM-OPTIMIZATION-SOURCES.md#qwen4-radiance-n-grams-december-14-2026). Keep the binary, kernel bundle and both NVMe containers pinned. Never fall back to the original IQ8R loader after a failed verification.

LAN `http://<lan-ip>:10000/v1`; Tailscale `http://<tailscale-ip>:10000/v1`; MagicDNS `http://<tailnet-host>:10000/v1`.

Use the existing private bearer key and access policy. Keep credentials out of handoffs and exports. No new public exposure or tailnet-policy grant is authorized.

- OpenAI-compatible Chat Completions and native Responses `POST /v1/responses` are supported (with OpenCat mixed tools and self-hosted SearXNG/RSS search; see [network details](README.md)). Stream with a 600 s client timeout for cold loading.
- Gateway on TCP 10000 forwards to `local-llm-hub.service` on `127.0.0.1:30100`. Catalog/health GETs never load models or reset idle time.
- Production ComfyUI (`graphics/start-comfyui`) runs projected-8B H3 as 2-card TP over RCCL P2P; FLUX, Qwen-Image, native-32B H3 and MiniMax H3 Image use staged placement (`COMFY_MODE=staged` rolls back). Both `start-comfyui` and `start-comfy-desktop` now coordinate with the hub and hold `GPU-LOCK` while running.

## Open items

**[Qwen4 timing, December 19](../hardware/QWEN4-TIMING-2026-12-19.md)** · The Qwen4 hub reading of 49.6 tok/s was a validation-harness artifact: per-chunk progress fsyncs were timed as decode. The engine generated at 146.2 tok/s in that run. Published figures now use the December 17 hub check (216.4 tok/s), and the harness writes progress off the timed loop. The hub reaches Strata routes through `dsh/strata-router.py` on port 30020, which relays to the control server on 30021.

**[New routes, December 19](../hardware/GLIMMER-NANO-PRODUCTION-2026-12-19.md)** · `mistral-5-nano-maya` and `muse-glimmer-1.5-llamacpp` passed strict hub validation. Follow-ups: (1) the owner prefers another engine for Glimmer once one runs 1.5 on gfx1100 ([engine review](../hardware/FORUM-OPTIMIZATION-SOURCES.md#muse-glimmer-15-engines-december-19-2026)); (2) with the drafter Glimmer generates about 19% slower on two cards than on one and reads long prompts about 50% faster, and the two-card `tensor` split aborts with the drafter; (3) Nano leaves 1.3–1.5 GiB free per card, so larger contexts and its vision projector need their own check; (4) neither model fully switches thinking off; (5) the [quality scores](../hardware/NEW-MODEL-QUALITY-2026-12-19.md) (Glimmer 38/45 and 55.4, Nano 34/45 and 54.9) come from isolated runs, Glimmer on one card.

**Qwen4 production.** [Strata TP2 and both Radiance variants](../hardware/QWEN4-TP2-PRODUCTION-2026-12-12.md) passed strict hub validation. Review Qwen4 with routine Strata updates and retain the Radiance CPU packing fix. See [quality and generation](../hardware/QWEN4-TP2-QUALITY-2026-12-12.md) and the [source log](../hardware/FORUM-OPTIMIZATION-SOURCES.md#custom-engines-december-12-2026).

1. **Daily engine updates.** Daily agent maintenance runs at 03:00 Toronto time for Maya, llama.cpp, Strata including Qwen4, vLLM, SGLang, Radiance and ComfyUI. Validate eligible updates individually and roll back failed changes. The retired systemd updater stays disabled. DeepSeek Strata remains frozen. llama.cpp serves `muse-glimmer-1.5-llamacpp`: validate it after each llama.cpp update. The Maya build now includes `maya-nemochonk`, so the next Maya update moves Nano with GLM and DeepSeek.
2. **DeepSeek 1214.** [Isolated context tests](../hardware/MAYA-1214-LONG-CONTEXT-2026-12-14.md) · Maya 1214 retrieved all three codes in order and generated 512 tokens at 32K, 64K, 128K and 256K. [Production and ranking](../hardware/MAYA-1214-128K-2026-12-14.md) · Maya 1214 now serves 131,072 tokens. It tied for fourth at 32/45 in the broad ranking and scored 64.0/100 in tool use (rank 7 of 10). Keep the disabled Strata 1017 reference profile at `--ssd-cache 0`.
3. **Sustained performance.** [Strata and Maya endurance](../hardware/STRATA-MAYA-SUSTAINED-2026-12-17.md) · Qwen4 Strata completed 84 streams. At the 128K tier its median client decode was 254.3 tok/s for prose and 422.0 for Python. All six Strata and Maya routes finished. Both Radiance routes passed on December 18. Monitor IQ8R for recurrence. Qwen4 Strata scored 67.2/100 through the hub, up from 54.9. It passed 36/40 single turns and 4/9 core episodes. The isolated 72.8 run passed one more episode. Review multi-step actions. [Optimization sources](../hardware/FORUM-OPTIMIZATION-SOURCES.md) cover the next Flash-Next and DeepSeek trials.
4. **LAN verification.** The Mac received the expected unauthenticated 401 directly over Wi-Fi. The server passed authenticated checks with ten routes. Monitor DHCP lease changes.
5. **Stale metadata inside sealed profiles** (e.g. `"8GiB requested reserve"` notes): leave untouched until next re-seal.
6. **Offline checks.** Run `python3 -B -m unittest discover -s hardware` and `python3 -B -m unittest discover -s dsh` in the operational checkout. See the [repository audit](../hardware/REPO-AUDIT-2026-12-13.md) for scope and results.

## Keep this handoff small

After authorized work, replace the state above, add one changelog line, sanitize and publish both repos, run `hardware/website_summary.py`, and copy this file byte-identical to `<private shared drive>/LINUX-LLM-RUNTIME-HANDOFF.md`. Keep the `## Runtime and source identities` heading, `<!-- daily-update:begin/end -->` markers, and `Public native exports` paragraph intact.
