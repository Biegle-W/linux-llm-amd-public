#!/usr/bin/env python3
"""Write docs/WEBSITE-SUMMARY.md in the public repo (owner, November 24: biegle.ca reads it every 6 hours).

Run after every change to the routes or the results, and commit its output in the same public commit:

    python3 hardware/website_summary.py            # writes docs/WEBSITE-SUMMARY.md in the public checkout
    python3 hardware/website_summary.py --check    # exits 1 if the file is out of date or a route is missing

The data below is kept by hand from the dated reports. The script refuses to write if the enabled routes
here differ from the live registry (dsh/model_catalog.py) or a context differs, so the page cannot
silently miss a route.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# The public checkout contains this script under linux/hardware/.
PUBLIC = ROOT.parent if ROOT.name == 'linux' and (ROOT.parent / 'VALIDATION.md').is_file() else ROOT.parent / 'local-llm-public'
OUT = PUBLIC / 'docs' / 'WEBSITE-SUMMARY.md'
UPDATED = '2026-12-19'
GH = 'https://github.com/Biegle-W/linux-llm-amd-public/blob/main/linux/'

# 1. Enabled routes ---------------------------------------------------------------------------------------
ROUTES = [  # id, model and quant, engine and version, context, weights (size, drive), placement
    ('qwen3.8-27b-sglang-dflash2', 'Qwen3.8-27B AutoRound W4A16 (GPTQ) + DFlash2 W4A16 drafter',
     'SGLang TP2, gfx1100 build `f84475ccf593`', 163840, '19 GB + 1.2 GB drafter, shared SATA SSD', 'VRAM only (both cards)'),
    ('qwen3.8-27b-vllm', 'Qwen3.8-27B AutoRound W4A16 (GPTQ)',
     'vLLM TP2 `0.33.0rc1.dev229+g3966924d5.rocm72`', 163840, '19 GB, shared SATA SSD (same files as SGLang)', 'VRAM only (both cards)'),
    ('inkling-2-mini-sq-20-strata-2gpu', 'Inkling 2 Mini SQ-20 `.strata` + vision',
     'Strata `v0.2.34` (`eb6613fa60b2`) `strata-inkling`', 262144, '19 GB, shared NVMe SSD', 'VRAM only (both cards, expert parallel)'),
    ('hy4-flash-sq-64-strata', 'Tencent Hy4-Flash SQ-64 `.strata` + Engram Q8 + vision',
     'Strata `v0.2.34` (`eb6613fa60b2`) `strata-hy4`', 32768, '130 GB, shared NVMe SSD', 'Partly in system memory (experts split between both cards and RAM, nothing streamed from SSD)'),
    ('qwen3.8-flash-next-iq3_xxs', 'Qwen3.8-Flash-Next GSQ-RCO IQ3_XXS GGUF',
     'Strata `v0.2.34` (`eb6613fa60b2`)', 262144, '78 GB (weights, pack and MTP head), second NVMe SSD', 'Partly in system memory (experts in RAM, streamed from SSD)'),
    ('deepseek-v4.1-flash-1214-maya-atomic-iq1_m', 'DeepSeek-V4.1-Flash-1214 AtomicChat IQ1_M GGUF',
     'Maya 1.2.30 (`7faecada4bf6`)', 131072, '231.47 GB, shared NVMe SSD', 'Partly in system memory (RAM expert tier, streamed from SSD)'),
    ('glm-5.3-flash-maya', 'GLM-5.3-Flash Maya-S v2 IQ2_XXS GGUF',
     'Maya 1.2.30 (`7faecada4bf6`, `MAYA_GLM_PREFILL_CPU=0`)', 32768, '96.5 GB, second NVMe SSD', 'Partly in system memory (40 GB RAM tier, streamed from SSD)'),
    ('mistral-5-nano-maya', 'Mistral 5 Nano (NemoChonk-Nano-95B-A7B-Preview) Maya-M IQ3_S GGUF',
     'Maya 1.2.31 (`3c63a56cafd8`) `maya-nemochonk`', 32768, '45.93 GB, shared NVMe SSD', 'VRAM (both cards, layer split; 121 of 14,336 routed experts in RAM)'),
    ('muse-glimmer-1.5-llamacpp', 'Muse Glimmer 1.5 30B Meta INT4 Q4_K GGUF + DFlash drafter + vision projector',
     'llama.cpp HIP `76559a2ae2a0`', 131072, '19.23 GB, shared SATA SSD', 'VRAM only (both cards, layer split)'),
    ('qwen4-35b-radiance-iq4r', 'Qwen4-35B-A3B IQ4R-V4 DFlash2', 'Radiance 2.10.1 fb0b4a3cfdf4 + CPU packing, gather fix and host fences', 131072, '42.8 GB, second NVMe SSD', 'TP2, BF16 KV, RAM n-grams, P2P on'),
    ('qwen4-35b-radiance-iq8r', 'Qwen4-35B-A3B IQ8R DFlash2', 'Radiance 2.10.1 fb0b4a3cfdf4 + CPU packing, gather fix and host fences', 131072, '58.2 GB, second NVMe SSD', 'TP2, BF16 KV, RAM n-grams, P2P off'),
    ('qwen4-35b-strata', 'Qwen4-35B-A3B Unsloth UD-IQ4_XS GGUF (packed for Strata)',
     'Strata-rdna3 ec46280 with Q4_K down and tool patches, automatic tool guidance, single-GPU DFlash2 draft head', 131072, '52 GB, SATA SSD', 'TP2, 5,120 experts per GPU, INT8 KV and locked RAM n-grams'),
]

# 2. Speed rows: the standard short tool-call check (one DSH read-tool round trip, about 6.2-7.6K prompt tokens,
# 25 tool definitions, cold start). For each route: the run with the fastest decode since its current engine
# was installed. Decode = (answer tokens - 1) / (time after the first token); prefill = prompt / time to first token.
SPEED = {  # id: (prefill t/s, TTFT s, decode t/s or None, prompt tokens, answer tokens, date, evidence)
    'qwen3.8-27b-sglang-dflash2': (1736, 3.86, 208.5, 6705, 80, '2026-11-09', 'hardware/results/AMD-ALL-MODELS-TOOL-AND-QUALITY-2026-11-09.json'),
}
CLIENT_ONLY = {'mistral-5-nano-maya', 'muse-glimmer-1.5-llamacpp', 'qwen3.8-27b-vllm', 'glm-5.3-flash-maya', 'deepseek-v4.1-flash-1214-maya-atomic-iq1_m', 'hy4-flash-sq-64-strata', 'inkling-2-mini-sq-20-strata-2gpu', 'qwen3.8-flash-next-iq3_xxs', 'qwen4-35b-radiance-iq4r', 'qwen4-35b-radiance-iq8r', 'qwen4-35b-strata'}
SPEED_NOTES = [
    'Qwen4 Strata TP2 passed on December 19 and both Radiance routes and GLM passed on December 18.',
    'Flash-Next, Inkling and Hy4-Flash passed strict DSH checks on Strata 0.2.34 on December 19.',
    'Maya 1.2.30 passed with GLM and DeepSeek 1214 on December 19.',
    'Mistral 5 Nano and Muse Glimmer 1.5 passed strict hub checks on December 19, when they became routes. The Glimmer entry is its preloaded repeat: llama.cpp loads the model on the first request, so the first run included the load in its first-token time.',
    'The historical Qwen3.8-27B SGLang measurement uses the November 9 method.',
    'Decode here is a short burst (23–121 answer tokens), not a sustained rate.',
    'Each evidence link is the page that records the check or the engine update it followed; the raw per-request timings stay in the private stage folders.',
]

# 3. Retired or removed routes -----------------------------------------------------------------------------
RETIRED = [
    ('deepseek-v4.1-flash-1017-maya-unsloth-q1, deepseek-v4.1-flash-1017-strata-unsloth-q1', '2026-12-14', 'Replaced by Maya 1214. Both 1017 routes disabled, 1017 GGUF set removed December 17.'),
    ('kolibri-1.1-iq4_xs', '2026-12-05', 'retired (owner); entries removed; weights and llama.cpp build deleted 2026-12-05'),
    ('ripple-65b-vllm', '2026-12-05', 'retired (owner); entries and launchers removed; weights deleted 2026-12-05'),
    ('inkling-2-mini-sq-20-strata', '2026-11-23', 'retired; replaced by the two-card entry (same weights)'),
    ('inkling-2-mini-q8', '2026-11-23', 'retired; weights and entries deleted 2026-12-05'),
    ('empero-qwen3.8-35b-a3b', '2026-11-23', 'retired; weights and entries deleted 2026-12-05'),
    ('nemotron-3.5-bolt-vllm', '2026-11-23', 'retired; weights and entries deleted 2026-12-05'),
    ('qwen3.8-flash-next-iq3_xxs-upstream', '2026-11-23', 'merged into `qwen3.8-flash-next-iq3_xxs`'),
    ('ornith-1.5-122b', '2026-11-11', 'removed; weights deleted'),
    ('sage-a1.5', '2026-11-11', 'removed; weights deleted'),
    ('flint-40b-a2.5b', '2026-11-11', 'removed; weights deleted'),
    ('Flash-Next UD-IQ1_M, both DeepSeek Coder IQ2_XXS routes', '2026-11-08', 'removed; weights deleted'),
    ('nemotron-3.5-super-iq3, deepseek-v4.1-flash-1017-strata-xs, deepseek-v4.1-flash-1017-maya', '2026-11-02', 'removed; weights deleted'),
]

# 4. Quality ranking --------------------------------------------------------------------------------------
# Owner, November 26 ("Yes, make it main"): the broad rank tier (BROAD) is the main quality ranking.
# November 24-26 the short tool-use test (the NVIDIA server's test) was the ranking; it stays as the tool-calling ranking.
# First AMD run: November 24 (hardware/TOOLUSE-SHORT-TEST-2026-11-24.md). The old 216-item results stay below as reference.
TOOLUSE = [  # route, model and quant, engine at the run, score, single/40, episodes/9, 15-episode score or None, coverage note (shared 55-item list, Dec 2-17)
    ('deepseek-v4.1-flash-1214-maya-atomic-iq1_m', 'DeepSeek V4.1 Flash 1214 AtomicChat IQ1_M', 'Maya 1.2.16 (Dec 14)', 64.0, 29, 5, 59.6, 'single 40/40, episodes 9/9, episodes15 15/15'),
    ('qwen3.8-27b-sglang-dflash2', 'Qwen3.8-27B AutoRound W4A16 + DFlash2', 'SGLang TP2 `f84475ccf593` (Dec 2)', 77.1, 35, 6, None, 'complete'),

    ('qwen3.8-27b-vllm', 'Qwen3.8-27B AutoRound W4A16', 'vLLM TP2 0.33.0rc1 (Dec 2)', 66.5, 31, 5, None, 'complete'),
    ('qwen3.8-flash-next-iq3_xxs', 'Qwen3.8-Flash-Next IQ3_XXS', 'Strata 0.2.29 (Dec 9)', 66.5, 31, 5, 62.1, 'complete (15/15 episodes)'),
    ('inkling-2-mini-sq-20-strata-2gpu', 'Inkling 2 Mini SQ-20', 'Strata 0.2.23 `strata-inkling` DFlash 2 (Dec 4)', 64.7, 34, 4, None, 'complete'),

    ('qwen4-35b-strata', 'Qwen4-35B-A3B UD-IQ4_XS', 'Strata-rdna3 TP2 29ab4f2 (Dec 17)', 67.2, 36, 4, 65.0, 'complete (15/15 episodes)'),
    ('qwen4-35b-radiance-iq4r', 'Qwen4-35B-A3B IQ4R-V4', 'Radiance 2.10.1 TP2 (Dec 17)', 59.2, 34, 3, 59.2, 'complete (15/15 episodes)'),
    ('qwen4-35b-radiance-iq8r', 'Qwen4-35B-A3B IQ8R', 'Radiance 2.10.1 TP2 (Dec 17)', 66.0, 35, 4, 63.8, 'complete (15/15 episodes)'),
    ('hy4-flash-sq-64-strata', 'Hy4-Flash SQ-64', 'Strata 0.2.29 `strata-hy4` (Dec 9)', 54.2, 30, 3, 54.2, 'core complete; 1 of 6 extra episodes cut by the 56-min budget'),
    ('glm-5.3-flash-maya', 'GLM-5.3-Flash Maya-S v2 IQ2_XXS', 'Maya 1.2.9 (Dec 9)', 53.6, 34, 2, 52.5, 'complete (15/15 episodes)'),
    ('muse-glimmer-1.5-llamacpp', 'Muse Glimmer 1.5 INT4 Q4_K + DFlash', 'llama.cpp HIP 76559a2, isolated one-card run (Dec 19)', 55.4, 31, 3, None, 'complete'),
    ('mistral-5-nano-maya', 'Mistral 5 Nano Maya-M IQ3_S', 'Maya 1.2.31, isolated run (Dec 19)', 54.9, 35, 2, 53.8, 'complete (15/15 episodes)'),
]
BROAD = [  # rank, route, correct/45, core/30, coverage through December 19
    (1, 'muse-glimmer-1.5-llamacpp', 38, 26, 144),
    (2, 'qwen3.8-flash-next-iq3_xxs', 37, 24, 137),
    (3, 'qwen3.8-27b-sglang-dflash2', 36, 26, 134),
    (4, 'qwen3.8-27b-vllm', 34, 25, 123),
    (4, 'mistral-5-nano-maya', 34, 24, 144),
    (6, 'deepseek-v4.1-flash-1214-maya-atomic-iq1_m', 32, 24, 45),
    (6, 'qwen4-35b-radiance-iq8r', 32, 21, 144),
    (8, 'qwen4-35b-strata', 31, 21, 144),
    (9, 'qwen4-35b-radiance-iq4r', 30, 19, 144),
    (10, 'hy4-flash-sq-64-strata', 28, 18, 144),
    (11, 'inkling-2-mini-sq-20-strata-2gpu', 23, 16, 144),
    (12, 'glm-5.3-flash-maya', 22, 16, 111),
]
RANKING_216 = [  # model, best route, correct/216, score, 95% interval, code/20, instr/32, knowledge/60, math/40, reasoning/32, tools/32, other engines
    ('Qwen3.8-Flash-Next IQ3_XXS', 'qwen3.8-flash-next-iq3_xxs', 169, '78.2%', '72.3-83.2%', 12, 30, 48, 33, 23, 23,
     'scored November 18 on the Strata RDNA3 fork (replaced by Strata 0.2.20 on November 23, same weights, not rerun)'),
    ('DeepSeek-V4.1-Flash-1017 UD-IQ1_S', 'deepseek-v4.1-flash-1017-maya-unsloth-q1', 168, '77.8%', '71.8-82.8%', 12, 28, 51, 29, 22, 26,
     'Strata DeepSeek 166 (76.9%, November 13)'),
    ('Qwen3.8-27B AutoRound W4A16', 'qwen3.8-27b-sglang-dflash2', 163, '75.5%', '69.3-80.7%', 8, 31, 47, 32, 18, 27,
     'vLLM 157 (72.7%)'),
    ('GLM-5.3-Flash Maya-S v2 IQ2_XXS', 'glm-5.3-flash-maya', 136, '63.0%', '56.3-69.1%', 10, 25, 43, 11, 21, 26, ''),
    ('Ripple-65B-Preview GPTQ W4A16', 'ripple-65b-vllm', 134, '62.0%', '55.4-68.2%', 5, 17, 42, 32, 14, 24,
     'lower bound: 65 answers cut off while still reasoning; route retired 2026-12-05'),
]

# 5. Short quality test run here so far (AMD quick quality test; not a ranking test) -----------------
QUICK = [  # model, route, agent core/12, agent extra/8, tool calls/16, general/10, date, note
    ('Hy4-Flash SQ-64', 'hy4-flash-sq-64-strata', 12, 8, 9, 5, '2026-11-22', 'tested on the one-card Strata 0.2.18 trial with the same weights'),
    ('Inkling 2 Mini SQ-20', 'inkling-2-mini-sq-20-strata-2gpu', 12, 8, 11, 4, '2026-11-23',
     'tested on the retired one-card entry (Strata 0.2.19) with the same weights'),
]

# 6. Trials (not router entries) ---------------------------------------------------------------------------
TRIALS = [
    ('Muse Glimmer 1.5 INT4 Q4_K', 'llama.cpp HIP 76559a2, one RX 7900 XTX card, 32,768 context', '2026-12-19',
     'became the route `muse-glimmer-1.5-llamacpp` on December 19 (two cards, 131,072 context); passed the strict tool check with and without the DFlash drafter; quality tests: 38/45 broad, 55.4/100 tools; two-card 131K validation passed; engine decode 41.7 and 103.9 t/s in one short sample each; a 6,073-token prompt read at about 990 t/s',
     'hardware/MUSE-GLIMMER-1.5-LLAMA-2026-12-19.md'),
    ('Mistral 5 Nano Maya-M IQ3_S', 'Maya 1.2.31 isolated build, both RX 7900 XTX cards, 32,768 context', '2026-12-19',
     'became the route `mistral-5-nano-maya` on December 19; passed the strict tool check; quality tests: 34/45 broad, 54.9/100 tools; one short sample read a 5,631-token prompt at 2,012.8 t/s and decoded at 66.4 t/s; load 48.5 s',
     'hardware/MISTRAL-5-NANO-MAYA-2026-12-19.md'),
    ('DeepSeek V4.1 Flash 1214 IQ1_M', 'two RX 7900 XTX cards, 8K context', '2026-12-14',
     'Maya 1.2.16 passed at 17.60 tok/s and frozen Strata passed at 7.71 tok/s. llama.cpp HIP timed out before the first token',
     'hardware/DEEPSEEK-1214-IQ1M-2026-12-14.md'),
    ('Qwen4-35B-A3B on llama.cpp b12981', 'staged llama.cpp build (not installed), one card, built-in MTP depth 2', '2026-12-04',
     'matches Strata on the same cases (code 133 against 130 t/s; faster on a 7K prompt, slower on 42.6K); SGLang needs other weights and a gfx1100 port', 'hardware/QWEN4-OTHER-ENGINES-2026-12-04.md'),
    ('vLLM 0.34.0 + ROCm 10.0', 'isolated environment (ROCm 10.0 SDK as pip wheels), both cards, Qwen3.8-27B and Ripple', '2026-11-30',
     'both pass the strict check; Ripple read a 30K prompt at 845 against 616 t/s and moved to 0.34 (route retired December 5); Qwen decoded 30K answers about 10% slower and stays on dev229', 'hardware/VLLM-034-RIPPLE-2026-11-30.md'),
    ('Hy4-Flash Maya-M, tensor parallel', 'Maya 1.1.78 side copy, both cards, `--tp 2` with experts partly in RAM, 32,768 context', '2026-11-25',
     'decode 7-22 t/s and a 10.9K prompt in 37-65 s, no faster than the layer split; the Strata route is far ahead (41-45 t/s)', 'hardware/HY4-FLASH-RETRY-2026-11-24.md'),
    ('Hy4-Flash SQ-64 (retry)', 'Strata 0.2.21.1 side server, both cards (expert parallel), 32,768 context', '2026-11-24',
     'short tool-use test 72.1 (single-turn 31/40, episodes 6/9); became the route `hy4-flash-sq-64-strata` on November 25; decode 41-45 t/s; about 36 GiB of RAM left; Maya-M on Maya 1.1.78 was slower (16-22 t/s)', 'hardware/HY4-FLASH-RETRY-2026-11-24.md'),
    ('Hy4-Flash SQ-64', 'Strata 0.2.18 side install, one card, 32,768 context', '2026-11-22',
     'quick test: agent 12/12 and 8/8, tool calls 9/16, general 5/10; decode 26-30 t/s', 'hardware/HY4-FLASH-SQ64-2026-11-22.md'),
    ('Hy4-Flash Maya-M', 'Maya 1.1.73 side copy, both cards', '2026-11-22',
     'quick test: agent 11/12 and 8/8, tool calls 9/16, general 6/10; decode 13-32 t/s', 'hardware/HY4-FLASH-MAYA-M-2026-11-22.md'),
]

# 7. Hardware -----------------------------------------------------------------------------------------------
HARDWARE = [
    'Measured on: Intel Core i5-13600KF, 64 GB DDR5 (61.5 GiB visible), two Radeon RX 7900 XTX 24 GB (gfx1100) behind a Broadcom PEX88096 PCIe Gen4 switch (x16 uplink, x8 per card), Ubuntu with kernel `7.0.14-42-vmpt1`, ROCm 7.2.3.',
    'Last hardware change: the November 7 working layout (both cards behind the switch on its own power supply). Nothing changed since; every result above was measured on this layout.',
]


def live_routes():
    sys.path.insert(0, str(ROOT / 'dsh'))
    from model_catalog import catalog
    return {k: v.get('context_length') for k, v in catalog(ROOT).items()}


def fmt(n):
    return f'{n:,}'


def render():
    L = [f'# AMD server: website summary', '',
         f'Machine-readable summary for biegle.ca (read every 6 hours). AMD server only (two RX 7900 XTX); the NVIDIA server has its own repository. '
         f'Updated {UPDATED}, in the same commit as any change to the routes or the results. Generated by `linux/hardware/website_summary.py` from the dated reports; '
         f'links point at the evidence.', '']
    L += [f'[New routes]({GH}hardware/GLIMMER-NANO-PRODUCTION-2026-12-19.md) · Mistral 5 Nano and Muse Glimmer 1.5 are now hub routes, making twelve. `mistral-5-nano-maya` runs Maya 1.2.31 with Maya-M IQ3_S on both cards at 32K. `muse-glimmer-1.5-llamacpp` runs llama.cpp HIP 76559a2 on both cards at 131K with the DFlash drafter and image input. Both passed strict hub validation. With the drafter, Glimmer generated about 19% slower on two cards than on one and read a 25K prompt about 50% faster.', '']
    L += [f'[H3 at 768p]({GH}graphics/H3-768P-2026-12-18.md) · ComfyUI now limits activation memory for two-GPU H3 video. All seven saved workflows passed. The 15 s production candidate took 50 min 01 s from submission. Earlier cold launches took 49 min 29 s for isolated ComfyUI and 52 min 44 s for Tela.', '']
    L += [f'[Dual GPU H3 test]({GH}graphics/TELA-TP2-2026-12-18.md) · Tela took 139.3 s and ComfyUI 142.4 s from launch to file for one 39-frame H3 clip. Tela needed BF16 transfers with graphs disabled. ComfyUI remains the default.', '']
    L += [f'[Tela ROCm for H3]({GH}graphics/TELA-ROCM-2026-12-18.md) · Standalone single-card graphics install. ComfyUI remains the default.', '']
    L += [f'[December 18 Radiance and GLM fixes]({GH}hardware/RADIANCE-GLM-FIXES-2026-12-18.md) · IQ8R completed 36 replay streams. GLM peak CPU temperature fell from 97 °C to 88 °C.', '']
    L += [f'[December 19 engine checks]({GH}hardware/ENGINE-UPDATE-2026-12-19.md) updated llama.cpp 76559a2 (inactive), Maya 1.2.30, Qwen4 Strata-rdna3 ec46280, Strata 0.2.34.', '']
    L += [f'[December 17 engine checks]({GH}hardware/ENGINE-UPDATE-2026-12-17.md) updated llama.cpp 0c93da0d76cb (inactive), Maya 1.2.22, Qwen4 Strata-rdna3 29ab4f2, Strata 0.2.33.', '']
    L += [f'[December 16 engine checks]({GH}hardware/ENGINE-UPDATE-2026-12-16.md) updated llama.cpp 3be4d10d9b05 and Qwen4 Strata-rdna3 b69cf81.', '']
    L += [f'[GLM tuning and DeepSeek cache trials]({GH}hardware/MAYA-CACHE-2026-12-15.md) · GLM uses the matching gfx1100 table and sequential warm-up.', '']
    L += [f'[Maya 1.2.19]({GH}hardware/MAYA-1-2-19-2026-12-15.md) passed GLM and DeepSeek 1214 on December 15.', '']
    L += [f'[December 15 engine maintenance]({GH}hardware/ENGINE-UPDATE-2026-12-15.md) updated llama.cpp 1a7536af0de9, Qwen4 Strata-rdna3 30f2e5f, Strata 0.2.32 and ComfyUI 0.49.0. Maya 1.2.18 failed the DeepSeek tool check and rolled back to 1.2.16.', '']
    L += [f'[Radiance 2.10.1]({GH}hardware/RADIANCE-GATHER-2026-12-17.md) passed both strict checks after correcting the two-GPU gather offset.', '']
    L += [f'[Radiance RAM placement]({GH}hardware/RADIANCE-RAM-2026-12-14.md) · Both Radiance routes use 19.07 GiB of host RAM for n-grams. Matched DSH calls were faster after loading, with longer startup.', '']
    L += [f'[Maya 1214 production and rankings]({GH}hardware/MAYA-1214-128K-2026-12-14.md) · Maya 1214 now serves 131,072 tokens. It tied for fourth at 32/45 in the broad ranking and scored 64.0/100 in tool use (then rank 6 of 10).', '']
    L += [f'[December 14 engine maintenance]({GH}hardware/ENGINE-UPDATE-2026-12-14.md) updated Strata 0.2.31, Qwen4 Strata-rdna3 0ffc979 and llama.cpp 0980447e53de plus ComfyUI 0.48.0.', '']
    L += [f'[December 13 engine update]({GH}hardware/ENGINE-UPDATE-2026-12-13.md) installed Maya 1.2.16 and inactive llama.cpp 261cd49cda06.', '']
    L += [f'[December 13 audit]({GH}hardware/REPO-AUDIT-2026-12-13.md) verified all 11 routes and removed 13.1 GB of superseded build products.', '']
    L += ['## 1. Enabled routes', '', '| Route | Model and quant | Engine and version | Context | Weights and disk | Placement |', '|---|---|---|---:|---|---|']
    for r in ROUTES:
        L.append(f'| `{r[0]}` | {r[1]} | {r[2]} | {fmt(r[3])} | {r[4]} | {r[5]} |')
    L += ['', 'One model is loaded at a time through one OpenAI-compatible API; an idle model unloads after 600 s.', '']
    from model_catalog import api_names
    public = {v:k for k,v in api_names(ROOT).items()}
    L += ['## 2. Speed (standard short tool-call check)', '',
          '### Shared client validation (dsh-client-v1)', '',
          '| API ID | Prompt / answer | Prompt / TTFT (tok/s) | First token (s) | Client decode (tok/s) | Cached tokens | Date |',
          '|---|---:|---:|---:|---:|---|---|',
          '| deepseek-v4.1-flash-maya | 5,718 / 53 | 116.0 | 49.28 | 21.0 | 0 | 2026-12-19 |',
          '| glm-5.3-flash-maya | 5,444 / 25 | 340.4 | 16.00 | 14.9 | 0 | 2026-12-19 |',
          '| hy4-flash-strata | 5,527 / 26 | 561.9 | 9.84 | 91.5 | 0 | 2026-12-19 |',
          '| inkling-2-mini-strata | 6,976 / 93 | 2,210.6 | 3.16 | 157.9 | 0 | 2026-12-19 |',
          '| qwen3.8-flash-next-strata | 5,604 / 40 | 1,408.9 | 3.98 | 197.2 | 0 | 2026-12-19 |',
          '| qwen4-35b-strata | 5,726 / 39 | 4,214.6 | 1.36 | 216.4 | 0 | 2026-12-17 |',
          '| qwen4-35b-radiance-iq4r | 5,734 / 56 | 6,418.5 | 0.89 | 353.5 | 0 | 2026-12-18 |',
          '| qwen4-35b-radiance-iq8r | 5,737 / 41 | 3,833.0 | 1.50 | 180.2 | 0 | 2026-12-18 |',
          '| qwen3.8-27b-vllm | 5,825 / 38 | 1,721.1 | 3.38 | 193.1 | Unknown | 2026-12-12 |',
          '| mistral-5-nano-maya | 5,629 / 38 | 1,981.9 | 2.84 | 92.5 | 0 | 2026-12-19 |',
          '| muse-glimmer-1.5-llamacpp | 6,072 / 76 | 1,455.2 | 4.17 | 228.4 | 0 | 2026-12-19 |', '',
          'One strict DSH run per entry, load excluded. Ten entries reported zero cached tokens. Cache reuse for Qwen3.8-27B vLLM is unknown. Gross prompt rate includes any cache reuse. Client decode uses the first and last meaningful streamed deltas and can be distorted by buffering.', '',
          '### Historical speed records', '',
          'One DSH read-tool round trip through the hub from a cold start: about 6.2-7.6K prompt tokens and 25 tool definitions. '
          'Historical rows use earlier client timing estimates. For new comparisons use dsh-client-v1 effective prefill, client first token and client decode. Report cache state, prompt and answer counts, build, context and storage. Report the first valid run and label any repeat separately.', '',
          '| Route | Prefill t/s | Time to first token | Decode t/s | Prompt / answer tokens | Date | Evidence |', '|---|---:|---:|---:|---:|---|---|']
    for r in ROUTES:
        if r[0] in CLIENT_ONLY:
            continue
        p, t, d, pt, at, date, ev = SPEED[r[0]]
        L.append(f'| `{public.get(r[0],r[0])}` | {fmt(p)} | {t:.2f} s | {"n/a" if d is None else f"{d:.1f}"} | {fmt(pt)} / {at} | {date} | [{Path(ev).name}]({GH}{ev}) |')
    L += [''] + [f'- {n}' for n in SPEED_NOTES] + ['']
    L += ['## 3. Retired or removed routes', '', '| Route | Date | What happened |', '|---|---|---|']
    L += [f'| {r[0] if "," in r[0] or " " in r[0] else "`" + r[0] + "`"} | {r[1]} | {r[2]} |' for r in RETIRED]
    L += ['', '## 4. Quality ranking', '',
          'The active tables include Maya 1214 and exclude both retired 1017 routes.', '',
          '**Standard (owner, November 26): the broad ranking test.** A broad mix (knowledge, math, code, instructions, reasoning, tool calls) in 15 minutes for smaller models and 30 for large ones. '
          'Each route answers a 30-item core and up to 144 items. All reached the 45-item ranking checkpoint. Qwen4 grades come from December 17 production runs. Mistral 5 Nano and Muse Glimmer 1.5 grades come from isolated December 19 runs, Glimmer on one card. '
          'Temperature zero, thinking off.', '',
          '| Rank | Route | Correct /45 | Core /30 | Items answered in budget |', '|---:|---|---:|---:|---:|']
    L += [f'| {b[0]} | `{public.get(b[1],b[1])}` | {b[2]} | {b[3]} | {b[4]} |' for b in BROAD]
    L += ['', 'Strict scores determine the ranking. Equal strict counts share rank. See the current report for paired comparisons.',
          f'- [Qwen4 production]({GH}hardware/QWEN4-TP2-PRODUCTION-2026-12-12.md) and [active ranking]({GH}hardware/AMD-PRODUCTION-2026-12-17.md).', '',
          '### Tool-calling ranking: short tool-use test (shared 55-item list, December 2-17)', '',
          'The exact same 55-item BFCL v4 list the NVIDIA server runs (`benchmarks/shared/tooluse-short-manifest.json`, seed 20261122): 40 single-turn tool-calling items '
          '(parallel calls, irrelevance, simple calls) and 9 core multi-turn episodes; score = 50 x single-turn correct / 40 + 50 x episodes passed / 9, out of 100. '
          'Larger models (the large group) also run 6 extra episodes, shown as a 15-episode score. Measured for ten routes on December 2-17 through the hub at temperature 0.6. Mistral 5 Nano and Muse Glimmer 1.5 were measured on isolated servers on December 19, before they became routes.', '',
          '| Rank | Route | Model and quant | Engine at the run | Score /100 | Single-turn /40 | Episodes /9 | 15-episode score | Coverage |',
          '|---:|---|---|---|---:|---:|---:|---:|---|']
    prev, rank = None, 0
    for i, r in enumerate(sorted(TOOLUSE, key=lambda r: -r[3]), 1):
        rank = rank if r[3] == prev else i
        prev = r[3]
        L.append(f'| {rank} | `{r[0]}` | {r[1]} | {r[2]} | {r[3]:.1f} | {r[4]} | {r[5]} | {"—" if r[6] is None else f"{r[6]:.1f}"} | {r[7]} |')
    L += ['', '- One episode moves the score by 5.6 points and one single-turn item by 1.25; routes a few points apart are not separated (no significance test).',
          '- Maya 1214 coverage was single 40/40, episodes 9/9, episodes15 15/15, with 0 timeouts. The other active routes completed the shared core without timeouts.',
          f'- [December 17 results]({GH}hardware/AMD-PRODUCTION-2026-12-17.md) Qwen4 Strata scored 67.2/100 through the hub, up from 54.9. It passed 36/40 single turns and 4/9 core episodes. The isolated 72.8 run passed one more episode.',
          f'- Source: [shared results JSON]({GH}hardware/results/tooluse-short-shared-2026-12.json), [earlier Nov 24 unshared report]({GH}hardware/TOOLUSE-SHORT-TEST-2026-11-24.md), [test code]({GH}hardware/quant-eval/tooluse/README.md).', '',
          '### Reference: old standard (216-item public suite)', '',
          'Not comparable with the rankings above or with the NVIDIA ranking: 216-item public suite (MMLU-Pro, MATH-500, AIME, BigCodeBench, IFEval, BFCL, MuSR), '
          'one attempt, temperature 0, thinking off, November 10-18. One row per model, best engine first.', '',
          '| Rank | Model and quant | Route | Correct / 216 | Score | 95% interval | Code /20 | Instructions /32 | Knowledge /60 | Math /40 | Reasoning /32 | Tools /32 | Other engines and notes |',
          '|---:|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---|']
    for i, r in enumerate(RANKING_216, 1):
        L.append(f'| {i} | {r[0]} | `{r[1]}` | {r[2]} | {r[3]} | {r[4]} | ' + ' | '.join(str(x) for x in r[5:11]) + f' | {r[11]} |')
    L += ['', '- Old-standard ties: ranks 1-3 are not statistically separated, nor are ranks 4-5 (exact McNemar, Holm-corrected).',
          '- No 216-item score was recorded for DeepSeek 1214, dual-card Inkling, Hy4-Flash or any of the three Qwen4 routes. The historical DeepSeek score belongs to 1017.',
          f'- Source: [current results]({GH}hardware/CURRENT-AMD-BENCHMARKS.md#old-quality-ranking-216-item-public-suite).', '']
    L += ['## 5. Short quality test', '',
          'The AMD quick quality test runs only on request, including for new models and weights. Its sample is too small to rank models.', '',
          '| Model and quant | Route | Agent core /12 | Agent extra /8 | Tool calls /16 | General /10 | Date | Note |', '|---|---|---:|---:|---:|---:|---|---|']
    L += [f'| {q[0]} | `{q[1]}` | {q[2]} | {q[3]} | {q[4]} | {q[5]} | {q[6]} | {q[7]} |' for q in QUICK]
    L += ['', '### Sustained generation (December 17)', '',
          f'[Strata and Maya endurance]({GH}hardware/STRATA-MAYA-SUSTAINED-2026-12-17.md) · Qwen4 Strata completed 84 streams. At the 128K tier its median client decode was 254.3 tok/s for prose and 422.0 for Python. All six Strata and Maya routes finished. Both Radiance routes passed on December 18. Monitor IQ8R for recurrence.', '']
    L += ['### Maya 1214 long-context tests (December 14)', '',
          f'[Isolated ledger tests]({GH}hardware/MAYA-1214-LONG-CONTEXT-2026-12-14.md) · Maya 1214 retrieved all three codes in order and generated 512 tokens at 32K, 64K, 128K and 256K. Production now uses 128K. Decode rates were 10.07 / 11.58 / 11.23 / 8.58 tok/s respectively.', '']
    L += ['### Long-context retrieval (December 12)', '',
          'Qwen4 comparison, 12 exact replies. The isolated Strata-rdna3 TP2 trial finished 32K, 64K and 128K in 4.55, 8.73 and 19.56 s. At 128K Radiance IQ4R took 37.24 s, previous single-card Strata 52.35 s and IQ8R 52.40 s.',
          f'[Qwen4 comparison]({GH}hardware/QWEN4-FOUR-2026-12-12.md)', '',
          'Earlier run — All nine original routes found all three codes. Inkling repeated one answer, giving 18 exact replies in 19 requests. Flash-Next completed the longest ledger in 32.10 seconds, Radiance IQ4R in 35.72 and Qwen4 Strata in 52.46.',
          f'[Input sizes, timing and limits]({GH}hardware/ALL-ROUTES-LONG-CONTEXT-2026-12-12.md)', '']
    L += ['## 6. Trials (not router entries)', '']
    L += [f'- **{t[0]}** ({t[1]}, {t[2]}): {t[3]}. [Report]({GH}{t[4]}) **Trial, not for the website.**' for t in TRIALS]
    L += ['', '## 7. Hardware', ''] + [f'- {h}' for h in HARDWARE] + ['']
    return '\n'.join(L)


def main():
    live = live_routes()
    mine = {r[0]: r[3] for r in ROUTES}
    if live != mine:
        sys.exit(f'Route list differs from the live registry: missing {sorted(set(live) - set(mine))}, extra {sorted(set(mine) - set(live))}, '
                 f'context {[k for k in live if k in mine and live[k] != mine[k]]}')
    assert set(SPEED).isdisjoint(CLIENT_ONLY) and set(SPEED) | CLIENT_ONLY == set(mine)
    cohort = set(mine)
    assert {r[0] for r in TOOLUSE} == cohort, 'missing or extra short tool-use result'
    assert {b[1] for b in BROAD} == cohort, 'missing or extra broad ranking result'
    text = render()
    if '--check' in sys.argv:
        sys.exit(0 if OUT.exists() and OUT.read_text() == text else 'docs/WEBSITE-SUMMARY.md is out of date')
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(text)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
