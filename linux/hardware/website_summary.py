#!/usr/bin/env python3
"""Write docs/WEBSITE-SUMMARY.md in the public repo (owner, November 24: biegle.ca reads it every 6 hours).

Run after every change to the routes or the results, and commit its output in the same public commit:

    python3 hardware/website_summary.py            # writes ../local-llm-public/docs/WEBSITE-SUMMARY.md
    python3 hardware/website_summary.py --check    # exits 1 if the file is out of date or a route is missing

The data below is kept by hand from the dated reports. The script refuses to write if the enabled routes
here differ from the live registry (dsh/model_catalog.py) or a context differs, so the page cannot
silently miss a route.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT.parent / 'local-llm-public' / 'docs' / 'WEBSITE-SUMMARY.md'
UPDATED = '2026-12-04'
GH = 'https://github.com/Biegle-W/linux-llm-amd-public/blob/main/linux/'

# 1. Enabled routes ---------------------------------------------------------------------------------------
ROUTES = [  # id, model and quant, engine and version, context, weights (size, drive), placement
    ('qwen3.8-27b-sglang-dflash2', 'Qwen3.8-27B AutoRound W4A16 (GPTQ) + DFlash2 W4A16 drafter',
     'SGLang TP2, gfx1100 build `f84475ccf593`', 163840, '19 GB + 1.2 GB drafter, shared SATA SSD', 'VRAM only (both cards)'),
    ('qwen3.8-27b-vllm', 'Qwen3.8-27B AutoRound W4A16 (GPTQ)',
     'vLLM TP2 `0.33.0rc1.dev229+g3966924d5.rocm72`', 163840, '19 GB, shared SATA SSD (same files as SGLang)', 'VRAM only (both cards)'),
    ('ripple-65b-vllm', 'Ripple-65B-Preview GPTQ W4A16',
     'vLLM TP2 `0.34.0+rocm100` (ROCm 10.0 in its own environment, since November 30)', 65536, '33 GB, shared SATA SSD', 'VRAM only (both cards)'),
    ('kolibri-1.1-iq4_xs', 'Aleph Alpha Kolibri 1.1 (75B MoE, 3.4B active) IQ4_XS GGUF',
     'llama.cpp HIP, pull request 32891 at `5f4d222898dd` (unmerged, pinned for this route)', 262144, '40.2 GB, shared SATA SSD', 'VRAM only (both cards)'),
    ('inkling-2-mini-sq-20-strata-2gpu', 'Inkling 2 Mini SQ-20 `.strata` + vision',
     'Strata `v0.2.28` (`e654c31512de`) `strata-inkling`', 262144, '19 GB, shared NVMe SSD', 'VRAM only (both cards, expert parallel)'),
    ('hy4-flash-sq-64-strata', 'Tencent Hy4-Flash SQ-64 `.strata` + Engram Q8 + vision',
     'Strata `v0.2.28` (`e654c31512de`) `strata-hy4`', 32768, '130 GB, shared NVMe SSD', 'Partly in system memory (experts split between both cards and RAM, nothing streamed from SSD)'),
    ('qwen3.8-flash-next-iq3_xxs', 'Qwen3.8-Flash-Next GSQ-RCO IQ3_XXS GGUF',
     'Strata `v0.2.28` (`e654c31512de`)', 262144, '71 GB + 2.3 GB pack and MTP head, system NVMe SSD', 'Partly in system memory (experts in RAM, streamed from SSD)'),
    ('deepseek-v4.1-flash-1017-maya-unsloth-q1', 'DeepSeek-V4.1-Flash-1017 Unsloth UD-IQ1_S GGUF',
     'Maya 1.1.94 (`cacbe736262f`)', 32768, '217 GB, system NVMe SSD (shared with the Strata route)', 'Partly in system memory (RAM expert tier, streamed from SSD)'),
    ('deepseek-v4.1-flash-1017-strata-unsloth-q1', 'DeepSeek-V4.1-Flash-1017 Unsloth UD-IQ1_S GGUF',
     'Strata DeepSeek `13eedf552417` (frozen)', 32768, '217 GB, system NVMe SSD (shared with the Maya route)', 'Partly in system memory (streamed from SSD, RAM store off)'),
    ('glm-5.3-flash-maya', 'GLM-5.3-Flash Maya-S v2 IQ2_XXS GGUF',
     'Maya 1.1.94 (`cacbe736262f`)', 32768, '91 GB, system NVMe SSD', 'Partly in system memory (40 GB RAM tier, streamed from SSD)'),
    ('qwen4-35b-strata', 'Qwen4-35B-A3B Unsloth UD-IQ4_XS GGUF (packed for Strata)',
     'Strata pull request #7774 build `ac85058` + rdna_gr fix `34c5ec6` (HIP gfx1100, MTP drafter, pinned for this route)', 131072, '57 GB, system NVMe SSD', 'One card; every expert in VRAM, the 10.7 GiB n-gram table locked in RAM'),
]

# 2. Speed rows: the standard short tool-call check (one DSH read-tool round trip, about 6.2-7.6K prompt tokens,
# 25 tool definitions, cold start). For each route: the run with the fastest decode since its current engine
# was installed. Decode = (answer tokens - 1) / (time after the first token); prefill = prompt / time to first token.
SPEED = {  # id: (prefill t/s, TTFT s, decode t/s or None, prompt tokens, answer tokens, date, evidence)
    'qwen3.8-27b-sglang-dflash2': (1736, 3.86, 208.5, 6705, 80, '2026-11-09', 'hardware/results/AMD-ALL-MODELS-TOOL-AND-QUALITY-2026-11-09.json'),
    'qwen3.8-27b-vllm': (1766, 3.64, 153.1, 6420, 77, '2026-11-09', 'hardware/results/AMD-ALL-MODELS-TOOL-AND-QUALITY-2026-11-09.json'),
    'ripple-65b-vllm': (752, 8.49, None, 6381, 99, '2026-11-30', 'hardware/VLLM-034-RIPPLE-2026-11-30.md'),
    'kolibri-1.1-iq4_xs': (2466, 2.58, 80.2, 6351, 82, '2026-11-24', 'hardware/KOLIBRI-1.1-TRIAL-2026-11-24.md'),
    'inkling-2-mini-sq-20-strata-2gpu': (2147, 3.69, 140.5, 7927, 131, '2026-12-05', 'hardware/DAILY-UPDATES.md'),
    'hy4-flash-sq-64-strata': (595, 10.74, 57.6, 6385, 68, '2026-12-05', 'hardware/DAILY-UPDATES.md'),
    'qwen3.8-flash-next-iq3_xxs': (1334, 4.86, 145.9, 6485, 84, '2026-12-05', 'hardware/DAILY-UPDATES.md'),
    'deepseek-v4.1-flash-1017-maya-unsloth-q1': (63, 104.9, 6.5, 6448, 105, '2026-12-04', 'hardware/DAILY-UPDATES.md'),
    'deepseek-v4.1-flash-1017-strata-unsloth-q1': (108, 58.91, 4.4, 6338, 107, '2026-11-12', 'hardware/DAILY-UPDATES.md'),
    'glm-5.3-flash-maya': (172, 36.4, 12.6, 6104, 54, '2026-12-04', 'hardware/DAILY-UPDATES.md'),
    'qwen4-35b-strata': (1525, 4.49, 192.3, 6601, 81, '2026-12-05', 'hardware/QWEN4-STRATA-MTP-2026-12-05.md'),
}
SPEED_NOTES = [
    'Flash-Next, Inkling and Hy4-Flash: checked after Strata 0.2.28 was installed on December 5 (first check on the new engine; a repeat gave Flash-Next 139 and Hy4-Flash 54 tok/s, about 18% and 25% below 0.2.25; Inkling decode is the count the engine reports). Flash-Next keeps greedy decoding through its route-config sampling block (owner, November 25). Inkling drafts with DFlash 2 since November 30.',
    'DeepSeek on Maya and GLM: checked after Maya 1.1.94 was installed on December 4 (one check each on the new engine).',
    'DeepSeek on Strata: checked after its last engine update on November 12; the engine is frozen.',
    'Qwen4-35B-A3B: checked on December 4 after its n-gram table was locked in RAM (decode helped by prompt-lookup drafts, 43 of 48 accepted).',
    'Ripple: checked after its move to vLLM 0.34.0 on November 30. No decode figure: the native reasoning parser holds back the first tokens, so the burst formula overstates it (43 t/s); the isolated run on the same build decoded at 30.3 t/s.',
    'The Qwen3.8-27B routes: their engines have not changed since the November 9 check.',
    'Decode here is a short burst (54-134 answer tokens), not a sustained rate.',
    'Each evidence link is the page that records the check or the engine update it followed; the raw per-request timings stay in the private stage folders.',
]

# 3. Retired or removed routes -----------------------------------------------------------------------------
RETIRED = [
    ('inkling-2-mini-sq-20-strata', '2026-11-23', 'retired; replaced by the two-card entry (same weights)'),
    ('inkling-2-mini-q8', '2026-11-23', 'retired; weights kept'),
    ('empero-qwen3.8-35b-a3b', '2026-11-23', 'retired; weights kept'),
    ('nemotron-3.5-bolt-vllm', '2026-11-23', 'retired; weights kept'),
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
TOOLUSE = [  # route, model and quant, engine at the run, score, single/40, episodes/9, 15-episode score or None, coverage note
    ('qwen3.8-27b-sglang-dflash2', 'Qwen3.8-27B AutoRound W4A16 + DFlash2', 'SGLang TP2 `f84475ccf593`', 74.6, 33, 6, None, 'complete'),
    ('glm-5.3-flash-maya', 'GLM-5.3-Flash Maya-S v2 IQ2_XXS', 'Maya 1.1.73', 72.1, 31, 6, 68.8, 'complete'),
    ('hy4-flash-sq-64-strata', 'Hy4-Flash SQ-64', 'Strata 0.2.21.1 `strata-hy4`, side server on November 24 (same settings as the route)', 72.1, 31, 6, 62.1, 'complete'),
    ('qwen3.8-27b-vllm', 'Qwen3.8-27B AutoRound W4A16', 'vLLM TP2 0.33.0rc1', 71.5, 35, 5, None, 'complete'),
    ('deepseek-v4.1-flash-1017-strata-unsloth-q1', 'DeepSeek-V4.1-Flash-1017 UD-IQ1_S', 'Strata DeepSeek `13eedf552417`', 64.0, 29, 5, 52.9,
     'core complete; 4 of 6 extra episodes cut by the time budget'),
    ('deepseek-v4.1-flash-1017-maya-unsloth-q1', 'DeepSeek-V4.1-Flash-1017 UD-IQ1_S', 'Maya 1.1.73', 62.2, 32, 4, 56.7,
     'core complete; 2 of 6 extra episodes cut by the time budget'),
    ('ripple-65b-vllm', 'Ripple-65B-Preview GPTQ W4A16', 'vLLM TP2 0.33.0rc1', 62.2, 32, 4, 56.7, 'complete'),
    ('inkling-2-mini-sq-20-strata-2gpu', 'Inkling 2 Mini SQ-20', 'Strata 0.2.20 `strata-inkling`', 60.4, 35, 3, None, 'complete'),
    ('qwen3.8-flash-next-iq3_xxs', 'Qwen3.8-Flash-Next IQ3_XXS', 'Strata 0.2.20', 52.9, 29, 3, None, 'complete'),
    ('kolibri-1.1-iq4_xs', 'Kolibri 1.1 IQ4_XS', 'llama.cpp PR 32891 `5f4d222898dd`', 45.6, 32, 1, None, 'complete'),
    ('qwen4-35b-strata', 'Qwen4-35B-A3B UD-IQ4_XS', 'Strata PR #7774 `ac85058`', 54.9, 35, 2, 63.8,
     'complete; December 4 on the shared items (the NVIDIA list), not the November 24 draw'),
]
BROAD = [  # rank, route, correct/45, format-tolerant/45, group, core/30, items answered (Nov 25-26 and Qwen4 Dec 4, scored together: hardware/results/rank-test-2026-12-04)
    (1, 'qwen3.8-flash-next-iq3_xxs', 37, 37, 'A B', 24, 137), (2, 'qwen3.8-27b-sglang-dflash2', 36, 36, 'A C', 26, 134),
    (3, 'deepseek-v4.1-flash-1017-maya-unsloth-q1', 35, 35, 'A B C D', 24, 51), (4, 'kolibri-1.1-iq4_xs', 34, 34, 'A B C D', 23, 144),
    (4, 'qwen3.8-27b-vllm', 34, 34, 'A B C D', 25, 123), (6, 'deepseek-v4.1-flash-1017-strata-unsloth-q1', 33, 34, 'A B C D', 23, 50),
    (7, 'qwen4-35b-strata', 31, 31, 'A B C D', 23, 144),
    (8, 'ripple-65b-vllm', 29, 29, 'A B C D', 21, 47), (9, 'hy4-flash-sq-64-strata', 28, 29, 'A B C D', 18, 144),
    (10, 'inkling-2-mini-sq-20-strata-2gpu', 23, 27, 'C D', 16, 144), (11, 'glm-5.3-flash-maya', 22, 22, 'B D', 16, 111),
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
     'lower bound: 65 answers cut off while still reasoning'),
]

# 5. Short quality test run here so far (AMD quick quality test; not a ranking test) -----------------
QUICK = [  # model, route, agent core/12, agent extra/8, tool calls/16, general/10, date, note
    ('Kolibri 1.1 IQ4_XS', 'kolibri-1.1-iq4_xs', 8, 7, 12, 7, '2026-11-24', 'llama.cpp; gBench Golden Set 14/14'),
    ('Hy4-Flash SQ-64', 'hy4-flash-sq-64-strata', 12, 8, 9, 5, '2026-11-22', 'tested on the one-card Strata 0.2.18 trial with the same weights'),
    ('Inkling 2 Mini SQ-20', 'inkling-2-mini-sq-20-strata-2gpu', 12, 8, 11, 4, '2026-11-23',
     'tested on the retired one-card entry (Strata 0.2.19) with the same weights'),
]

# 6. Trials (not router entries) ---------------------------------------------------------------------------
TRIALS = [
    ('vLLM 0.34.0 + ROCm 10.0', 'isolated environment (ROCm 10.0 SDK as pip wheels), both cards, Qwen3.8-27B and Ripple', '2026-11-30',
     'both pass the strict check; Ripple reads a 30K prompt at 845 against 616 t/s with the same decode and became its route on 0.34 (gBench 6/6); Qwen decodes 30K answers about 10% slower and stays on dev229', 'hardware/VLLM-034-RIPPLE-2026-11-30.md'),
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
    L += ['## 1. Enabled routes', '', '| Route | Model and quant | Engine and version | Context | Weights and disk | Placement |', '|---|---|---|---:|---|---|']
    for r in ROUTES:
        L.append(f'| `{r[0]}` | {r[1]} | {r[2]} | {fmt(r[3])} | {r[4]} | {r[5]} |')
    L += ['', 'One model is loaded at a time through one OpenAI-compatible API; an idle model unloads after 600 s.', '']
    L += ['## 2. Speed (standard short tool-call check)', '',
          'One DSH read-tool round trip through the hub from a cold start: about 6.2-7.6K prompt tokens and 25 tool definitions. '
          'For each route, the run with the fastest decode since its current engine was installed.', '',
          '| Route | Prefill t/s | Time to first token | Decode t/s | Prompt / answer tokens | Date | Evidence |', '|---|---:|---:|---:|---:|---|---|']
    for r in ROUTES:
        p, t, d, pt, at, date, ev = SPEED[r[0]]
        L.append(f'| `{r[0]}` | {fmt(p)} | {t:.2f} s | {"n/a" if d is None else f"{d:.1f}"} | {fmt(pt)} / {at} | {date} | [{Path(ev).name}]({GH}{ev}) |')
    L += [''] + [f'- {n}' for n in SPEED_NOTES] + ['']
    L += ['## 3. Retired or removed routes', '', '| Route | Date | What happened |', '|---|---|---|']
    L += [f'| {r[0] if "," in r[0] or " " in r[0] else "`" + r[0] + "`"} | {r[1]} | {r[2]} |' for r in RETIRED]
    L += ['', '## 4. Quality ranking', '',
          '**Standard (owner, November 26): the broad ranking test.** A broad mix (knowledge, math, code, instructions, reasoning, tool calls) in 15 minutes for smaller models and 30 for large ones. '
          'Every route answers the same 30-item core from the public suite, then up to 144 items while the next one fits. Ranked on the first 45 items, which every route reached (ten routes on November 25-26, Qwen4-35B-A3B on December 4, scored together); shared with the NVIDIA server since December 4; '
          'routes sharing a letter are not separated (exact McNemar, Holm). Temperature 0, thinking off, through the hub.', '',
          '| Rank | Route | Correct /45 | Format-tolerant /45 | Group | Core /30 | Items answered in budget |', '|---:|---|---:|---:|---|---:|---:|']
    L += [f'| {b[0]} | `{b[1]}` | {b[2]} | {b[3]} | {b[4]} | {b[5]} | {b[6]} |' for b in BROAD]
    L += ['', '- About ±12 points of uncertainty at 45 items; only two pairs are separated (Flash-Next above Inkling, SGLang above GLM). Format-tolerant re-grades answers the frozen grader could not read (bold final lines, run-together answer markers); with it, Flash-Next and SGLang are no longer separated from Inkling.',
          f'- Source: [report]({GH}hardware/RANK-TEST-2026-11-26.md), [Qwen4 report]({GH}hardware/QWEN4-QUALITY-2026-12-04.md), [results]({GH}hardware/results/rank-test-2026-12-04/ranking.md), [test code]({GH}benchmarks/shared/rank/README.md).', '',
          '### Tool-calling ranking: short tool-use test (the standard November 24-26)', '',
          'The same test the NVIDIA server ranks by. 40 single-turn BFCL v4 tool-calling items '
          '(parallel calls, irrelevance, simple calls) and 9 multi-turn episodes; score = 50 x single-turn correct / 40 + 50 x episodes passed / 9, out of 100. '
          'Larger models (the large group) also ran 6 extra episodes, shown as a 15-episode score. Run on November 24 on the nine routes then enabled, one route at a time through the hub, and on Hy4-Flash through its side server before it became the tenth route on November 25; '
          'temperature 0.6. Items were drawn from BFCL v4 by the NVIDIA rule (seed 20261122) but need not match its frozen list, so compare ranks within one machine.', '',
          '| Rank | Route | Model and quant | Engine at the run | Score /100 | Single-turn /40 | Episodes /9 | 15-episode score | Coverage |',
          '|---:|---|---|---|---:|---:|---:|---:|---|']
    prev, rank = None, 0
    for i, r in enumerate(sorted(TOOLUSE, key=lambda r: -r[3]), 1):
        rank = rank if r[3] == prev else i
        prev = r[3]
        L.append(f'| {rank} | `{r[0]}` | {r[1]} | {r[2]} | {r[3]:.1f} | {r[4]} | {r[5]} | {"—" if r[6] is None else f"{r[6]:.1f}"} | {r[7]} |')
    L += ['', '- One episode moves the score by 5.6 points and one single-turn item by 1.25; routes a few points apart are not separated (no significance test).',
          '- Every route ran all 40 single-turn items and all 9 core episodes with no timeout, so every score is complete.',
          f'- Source: [report]({GH}hardware/TOOLUSE-SHORT-TEST-2026-11-24.md), [results JSON]({GH}hardware/results/tooluse-short-2026-11-24.json), [test code]({GH}hardware/quant-eval/tooluse/README.md).', '',
          '### Reference: old standard (216-item public suite)', '',
          'Not comparable with the rankings above or with the NVIDIA ranking: 216-item public suite (MMLU-Pro, MATH-500, AIME, BigCodeBench, IFEval, BFCL, MuSR), '
          'one attempt, temperature 0, thinking off, November 10-18. One row per model, best engine first.', '',
          '| Rank | Model and quant | Route | Correct / 216 | Score | 95% interval | Code /20 | Instructions /32 | Knowledge /60 | Math /40 | Reasoning /32 | Tools /32 | Other engines and notes |',
          '|---:|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---|']
    for i, r in enumerate(RANKING_216, 1):
        L.append(f'| {i} | {r[0]} | `{r[1]}` | {r[2]} | {r[3]} | {r[4]} | ' + ' | '.join(str(x) for x in r[5:11]) + f' | {r[11]} |')
    L += ['', '- Old-standard ties: ranks 1-3 are not statistically separated, nor are ranks 4-5 (exact McNemar, Holm-corrected).',
          '- Not on the old standard: `kolibri-1.1-iq4_xs`, `inkling-2-mini-sq-20-strata-2gpu` and `hy4-flash-sq-64-strata` (no 216-item run).',
          f'- Source: [current results]({GH}hardware/CURRENT-AMD-BENCHMARKS.md#old-quality-ranking-216-item-public-suite).', '']
    L += ['## 5. Short quality test', '',
          'The AMD quick quality test for new models (run once per new model or new weights since November 22). It is neither ranking test and is too small to rank models.', '',
          '| Model and quant | Route | Agent core /12 | Agent extra /8 | Tool calls /16 | General /10 | Date | Note |', '|---|---|---:|---:|---:|---:|---|---|']
    L += [f'| {q[0]} | `{q[1]}` | {q[2]} | {q[3]} | {q[4]} | {q[5]} | {q[6]} | {q[7]} |' for q in QUICK]
    L += ['', 'Other engines: none of these models runs on a second engine here.', '']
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
    assert set(SPEED) == set(mine)
    assert {r[0] for r in TOOLUSE} == set(mine), 'every enabled route needs a short tool-use row'
    assert {b[1] for b in BROAD} == set(mine), 'every enabled route needs a broad ranking row'
    text = render()
    if '--check' in sys.argv:
        sys.exit(0 if OUT.exists() and OUT.read_text() == text else 'docs/WEBSITE-SUMMARY.md is out of date')
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(text)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
