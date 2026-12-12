# Current AMD runtime handoff — December 12, 2026

This is the current operational summary for Linux, Windows and phone API clients. Read the root [rules](../../README.md) first. Dated history is in the [changelog](../hardware/CHANGELOG.md) and [engine update ledger](../hardware/DAILY-UPDATES.md); they are not startup reading.

## State in one paragraph

Eleven qualified routes are enabled behind one OpenAI-compatible gateway on TCP 10000 (nine shared API names and two AMD-only Radiance routes). One backend is held at a time and unloaded after 600 s idle. No GPU hold. Both [Radiance TP2 routes](../hardware/RADIANCE-PRODUCTION-2026-12-12.md) passed strict hub validation and tied for sixth at 32/45 in the main ranking. The patched loader must pack shards on the CPU. Keep peer access off for IQ8R. Both passed [isolated 130,579-token retrieval](../hardware/RADIANCE-LONG-CONTEXT-2026-12-12.md). All large streaming weights sit on `/mnt/shared-nvme/LLM-Models` (GLM, DeepSeek, Flash-Next, Inkling, Hy4-Flash, Radiance) and `/mnt/shared` (Qwen3.8-27B, Qwen4 Strata, ComfyUI graphics), with symlinks under `models/streaming/` and relaxed exFAT seal identity checks (`filesystem_uuid + size + mtime`). All retired weights and builds were deleted on December 5; superseded build stages were pruned on December 9 (keeping live + 1 rollback per engine). Maya DeepSeek leaves ~1 GiB free on the display card and refuses to start while desktop GPU apps hold VRAM there. Engine updates are manual since November 9 and verified with the strict validation test only (quality tests run only when requested).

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

Seven underlying models and nine shared API names match the NVIDIA server. Validation now uses the same strict two-step DSH task and client timing definitions. Both servers rank the first 45 frozen items and report core and coverage separately.

## Enabled routes

| API model ID | Engine | Weights | Mode | Context | Key settings |
|---|---|---|---|---:|---|
| `qwen3.8-27b-vllm` | vLLM TP2 (`0.33.0rc1.dev229`) | Qwen3.8-27B AutoRound W4A16 | VRAM (both cards) | 163,840 | compiled MTP3, BF16 KV |
| `qwen3.8-27b-sglang-dflash2` | SGLang TP2 (`f84475ccf593`) | same Qwen3.8-27B weights + DFlash2 drafter | VRAM (both cards) | 163,840 | BF16 KV, prefix cache |
| `qwen3.8-flash-next-iq3_xxs` | Strata `v0.2.29` (upstream) | Qwen3.8-Flash-Next GSQ-RCO IQ3_XXS (`/mnt/shared-nvme`) | SSD streaming (both cards) | 262,144 | sealed package in `runtimes/strata-0229-2026-12-08/`, config `dsh/strata-iq3-upstream-profile.json`, `"sampling": {"temperature": 0}`, layer split 26, `STRATA_HC_Q8=0` |
| `inkling-2-mini-sq-20-strata-2gpu` | Strata `v0.2.29` `strata-inkling` | Inkling 2 Mini SQ-20 `.strata` + Vision (`/mnt/shared-nvme`) | VRAM (both cards, EP; ~9.6 GB on display card) | 262,144 | sealed package in `runtimes/strata-0229-2026-12-08/`, `--gpus 1,0 --ep-split 0.6`, `--kv fp16`, DFlash 2 drafter (`dflash2.safetensors` beside model), thinking always off |
| `hy4-flash-sq-64-strata` | Strata `v0.2.29` `strata-hy4` | Tencent Hy4-Flash SQ-64 `.strata` + Engram Q8 + Vision (`/mnt/shared-nvme`) | VRAM + RAM (both cards: ~34 GB VRAM, 22 GB RAM, ~36 GiB RAM free) | 32,768 | sealed package in `runtimes/strata-0229-2026-12-08/`, config `dsh/strata-hy4-flash-sq64-2gpu-profile.json`, `--vram-experts-gb 32.0 --ram-experts-gb 24.5`, `HY4_DEC_PCIE_SHARE=0`, `HY4_HIP_PEERS=1`, vision on |
| `qwen4-35b-radiance-iq4r` | Radiance 2.9.0 patched | Qwen4-35B-A3B IQ4R-V4 | TP2, P2P on | 131,072 | DFlash2, BF16 KV, disk n-grams |
| `qwen4-35b-radiance-iq8r` | Radiance 2.9.0 patched | Qwen4-35B-A3B IQ8R | TP2, P2P off | 131,072 | DFlash2, BF16 KV, disk n-grams |
| `qwen4-35b-strata` | Strata source build (`f60fcb314` + PR #7797 `9ebb780e2`, FP8 K/V off, pinned) | Qwen4-35B-A3B UD-IQ4_XS (`/mnt/shared`, trunk-40 pack) | VRAM (card 0 only: 24.3/25.8 GB; 10.7 GiB PLE table mlocked in RAM) | 131,072 | sealed package in `runtimes/strata-0228-qwen4-dflash2-2026-12-07/Strata/` (Dec 5 build kept for rollback), config `dsh/strata-qwen4-35b-a3b-1card-profile.json`, DFlash2 Q8 pack + `block-input` tap, `--kv int8`, `--ple-io ram` (`LimitMEMLOCK=12G`) ([report](../hardware/QWEN4-STRATA-DFLASH2-2026-12-07.md)) |
| `deepseek-v4.1-flash-1017-strata-unsloth-q1` | Strata DeepSeek (`13eedf552417`, frozen) | DeepSeek-V4.1-Flash-1017 Unsloth UD-IQ1_S (`/mnt/shared-nvme`) | SSD streaming (both cards) | 32,768 | expert profile, RAM store off (`--ssd-cache 0`), reserve 2048 MiB, 14 threads |
| `deepseek-v4.1-flash-1017-maya-unsloth-q1` | Maya 1.2.14 (`7feea0abca26`) | same DeepSeek UD-IQ1_S (`/mnt/shared-nvme`) | SSD streaming (both cards) | 32,768 | expert profile, `64gb-q1-v1` tier, reserve 2048 MiB, 20 threads |
| `glm-5.3-flash-maya` | Maya 1.2.14 (`7feea0abca26`) | GLM-5.3-Flash Maya-S v2 IQ2_XXS (`/mnt/shared-nvme`) | SSD streaming (both cards) | 32,768 | `MAYA_GLM_RAM_GB=40`, expert profile, reserves 2048/2048 MiB |

- **API names (owner, November 26):** clients see the shared names in [`benchmarks/shared/models.json`](../benchmarks/shared/README.md#api-names) through the gateway (`/v1/models`, requests and responses), matching the NVIDIA server. The two AMD-only Radiance routes use their exact IDs. Internal route IDs remain accepted; loopback hub (`127.0.0.1:30100`) and DSH use internal IDs.
- **Registries & seals:** `dsh/models.json` and `dsh/models-hip.ini` (llama; no active route since Dec 5), `dsh/vllm-profiles.json`, `dsh/sglang-profiles.json`, `dsh/strata-profiles.json`, `dsh/maya-profiles.json`, `dsh/radiance-profiles.json`, `dsh/qualified-native-profiles.json` (3 seals: GLM, DeepSeek Maya, DeepSeek Strata), and `dsh/qualified-strata-qwen-profiles.json` (5 seals: Flash-Next, 2-GPU Inkling, retired 1-GPU Inkling, Hy4-Flash, Qwen4-35B). `dsh/model_catalog.py` combines them.
- **Testing policy (owner, Dec 4):** Engine/route/weight updates run only the strict validation test (one DSH read-tool round trip + owned unload per touched route). Quality tests (gBench `run_golden.py --engine-check`, quick quality test, broad rank tier, short tool-use test, 216-item suite) run only on request. Main quality ranking: broad [rank tier](../hardware/quant-eval/rank/README.md) (shared in `benchmarks/shared/rank/`). Tool-calling ranking: [short tool-use test](../hardware/quant-eval/tooluse/README.md) (shared 55-item list in `benchmarks/shared/`).
- **Retired routes & weights:** All retired weights (Bolt, Inkling Q8, Empero, Hy4 Maya-M, Kolibri, Ripple) were deleted on December 5; no retired weights remain on disk. Disabled reference rows stay disabled (`inkling-2-mini-sq-20-strata`, `nemotron-3.5-super-iq3`, `deepseek-v4.1-flash-1017-strata-xs`, `deepseek-v4.1-flash-1017-maya`). Never delete Inkling SQ-20 `.strata` or Hy4-Flash `.strata` files (`inkling-2-mini-sq-20-strata-2gpu` and `hy4-flash-sq-64-strata` use them). Standing rule (Nov 23): when a new model needs space, retired weights may be deleted without asking; active weights always require owner approval.

## Hardware and kernel

- Intel i5-13600KF, ASUS TX GAMING B760M WIFI, 64 GB DDR5 (61.5 GiB visible).
- Two RX 7900 XTX 24 GB behind a PEX880xx switch: Gen4 x16 uplink, x8 per card. PowerColor `0b:00.0` is ROCm 0 (display) and Sapphire `13:00.0` is ROCm 1 (`ROCR_VISIBLE_DEVICES=0,1`, `HIP_VISIBLE_DEVICES=0,1` in `hardware/rocm-env.sh`).
- Kernel `7.0.14-42-vmpt1` is the owner-selected default (stock installed as fallback; build tree `<private kernel build tree>`). Crash-recovery runbook: [working setup](../hardware/AMD-WORKING-SETUP-2026-11-07.md).

## Guards (do not weaken)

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
**Engine versions in production** (last update December 12, by hand: Maya 1.2.14; December 8: Strata 0.2.29; December 1: llama.cpp b12910; details in `hardware/DAILY-UPDATES.md`):

| Engine | Production |
|---|---|
| llama.cpp | `6d0716cff496` (b12910, Dec 1; unused — no enabled llama route since Dec 5) |
| vLLM | `0.33.0rc1.dev229+g3966924d5.rocm72` (`qwen3.8-27b-vllm`) |
| SGLang | `f84475ccf593` (`qwen3.8-27b-sglang-dflash2`) |
| Strata (Flash-Next, Inkling, Hy4-Flash) | upstream `v0.2.29` (`3f72fa282604`; `strata` 0.1.77, `strata-inkling` 0.1.74, `strata-hy4` 0.1.67) in `runtimes/strata-0229-2026-12-08/` (rollback: `strata-0228-2026-12-05/` + `<private tune folder>/promote-0229-before`) |
| Radiance (pinned) | 2.9.0 `acd90986892f` with [CPU shard packing](../hardware/RADIANCE-PRODUCTION-2026-12-12.md), `runtimes/radiance-2.9.0-pack/`, `RADIANCE_PACK_SHARDS=1`. Verify both routes before replacing this manual pin. |
| Strata Qwen4 (pinned) | `f60fcb314` + PR #7797 `9ebb780e2` (FP8 K/V off, DFlash2) in `runtimes/strata-0228-qwen4-dflash2-2026-12-07/Strata/` (rollback: `strata-qwen4-ac85058-rdnagr-2026-12-05/`) |
| Maya | `7feea0abca26` (v1.2.14, Dec 12) in `runtimes/daily-update/2026-12-12T-maya-b/` (rollback: `2026-12-12T-maya/`, v1.2.13) |
| Strata DeepSeek | `13eedf552417` (frozen: upstream removed this engine) in `runtimes/daily-update/2026-11-12T-manual/strata-dsv41/src` |
| Graphics | ComfyUI 0.45.5; see `graphics/runtime-versions.json` |
<!-- daily-update:end -->

Strata and Maya source/binary/profile/backing identities are sealed per profile in `dsh/qualified-native-profiles.json` and `dsh/qualified-strata-qwen-profiles.json`. Retired legacy pins remain separate; they are not the selected native sources.

Public native exports use `/opt/local-llm/qualified-sources` and **`requires-local-validation`** status. Admission rejects them before launch until independently qualified and sealed locally. Machine-specific inode/device/mtime seals are omitted; content hashes remain source-host evidence. Never manufacture a seal or mark passed merely to bypass admission.

ROCm SDK 7.2.3 and isolated runtime libraries are retained (`llm-tools/rocm-sdk`, `llm-tools/rccl-nohostcall`, `llm-tools/rocwmma`). `hardware/rocm-env.sh` selects qualified RCCL peer transport.

**Pinned runtimes and rollback locations**

Keep all of `runtimes/`. The paths below in `hardware/generated/` are rollback material. Production engines run from `runtimes/`.

- Strata DeepSeek: `runtimes/daily-update/2026-11-12T-manual/strata-dsv41/src` (`build-hip/strata-dsv41`).
- Maya 1.2.14 (live) & 1.2.13 (rollback): `runtimes/daily-update/2026-12-12T-maya-b/maya/source` and `runtimes/daily-update/2026-12-12T-maya/maya/source` (pinned copies of the stage folders of the same names under `hardware/generated/daily-update/`)
- Strata 0.2.29 (live) & 0.2.28 (rollback): `runtimes/strata-0229-2026-12-08/` and `hardware/generated/strata-0228-2026-12-05/` (plus `runtimes/strata-0220-2026-11-23/` for disabled 1-card Inkling seal).
- Strata Qwen4 (live & rollback): `runtimes/strata-0228-qwen4-dflash2-2026-12-07/` and `hardware/generated/strata-qwen4-ac85058-rdnagr-2026-12-05/`.
- llama.cpp b12910 (installed) & b12858 (rollback): `runtimes/daily-update/2026-12-01T-llama-b12910/llama/llama.cpp/` and `hardware/generated/daily-update/2026-11-30T-llama-b12858/`.
- ComfyUI source: `/opt/local-llm/qualified-sources/comfyui` (`.venv` links to `runtime/comfyui/.venv`).

## Client access and managed lifecycle

Radiance uses the guarded native router in `--radiance` mode on loopback 30040 and its worker on 30041. The hub supplies the 12 GiB memlock limit. Keep the binary, kernel bundle and both NVMe containers pinned. Never fall back to the original IQ8R loader after a failed verification.

LAN `http://<lan-ip>:10000/v1`; Tailscale `http://<tailscale-ip>:10000/v1`; MagicDNS `http://<tailnet-host>:10000/v1`.

Use the existing private bearer key and access policy. Keep credentials out of handoffs and exports. No new public exposure or tailnet-policy grant is authorized.

- OpenAI-compatible Chat Completions and native Responses `POST /v1/responses` are supported (with OpenCat mixed tools and self-hosted SearXNG/RSS search; see [network details](README.md)). Stream with a 600 s client timeout for cold loading.
- Gateway on TCP 10000 forwards to `local-llm-hub.service` on `127.0.0.1:30100`. Catalog/health GETs never load models or reset idle time.
- Production ComfyUI (`graphics/start-comfyui`) runs projected-8B H3 as 2-card TP over RCCL P2P; FLUX, Qwen-Image, native-32B H3 and MiniMax H3 Image use staged placement (`COMFY_MODE=staged` rolls back). Both `start-comfyui` and `start-comfy-desktop` now coordinate with the hub and hold `GPU-LOCK` while running.

## Open items

**Qwen4 side trial.** [Strata-rdna3 TP2](../hardware/STRATA-RDNA3-TP2-2026-12-12.md) passed one strict DSH read using existing IQ4_XS files after adding Q4_K down support. Production Strata stays on GPU 0. The [matched retrieval test](../hardware/QWEN4-FOUR-2026-12-12.md) passed at 32K, 64K and 128K in 4.55, 8.73 and 19.56 s. [Quality and sustained generation](../hardware/QWEN4-TP2-QUALITY-2026-12-12.md) scored 31/45 and 95/144, with all six 4,096-token streams completed. Keep current pins and the Radiance packing fix. See the [source log](../hardware/FORUM-OPTIMIZATION-SOURCES.md#custom-engines-december-12-2026).

1. **Daily engine updates (manual).** Run `python3 hardware/daily-update/manual_update.py check` each session; build and validate updated engines with strict tool checks only (`qwen4-35b-strata` stays pinned; `Strata DeepSeek` is frozen; `llama.cpp` has no active route).
2. **DeepSeek NaN on Strata:** resolved with `--ssd-cache 0` since November 12; keep RAM store off unless re-tested on a full long run.
3. **Sustained performance:** [long-context retrieval](../hardware/ALL-ROUTES-LONG-CONTEXT-2026-12-12.md) covered the nine original routes and both Radiance configurations with short answers. Sustained generation on production routes remains open.
4. **LAN client verification:** The gateway matches the Wi-Fi lease and passes authenticated checks on the server. The Mac reported “No route to host” over Wi-Fi. Check client LAN access before relying on this path. The address is still assigned by DHCP.
5. **Stale metadata inside sealed profiles** (e.g. `"8GiB requested reserve"` notes): leave untouched until next re-seal.
6. **Offline checks.** Run `python3 -B -m unittest discover -s hardware` and `python3 -B -m unittest discover -s dsh` in the operational checkout. See the [repository audit](../hardware/REPO-AUDIT-2026-12-12.md) for scope and results.

## Keep this handoff small

After authorized work, replace the state above, add one changelog line, sanitize and publish both repos, run `hardware/website_summary.py`, and copy this file byte-identical to `<private shared drive>/LINUX-LLM-RUNTIME-HANDOFF.md`. Keep the `## Runtime and source identities` heading, `<!-- daily-update:begin/end -->` markers, and `Public native exports` paragraph intact.
