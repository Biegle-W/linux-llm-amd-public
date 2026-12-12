# Long-context retrieval on all nine AMD routes

December 12, 2026 · 19 new hub requests and six [Radiance reference requests](RADIANCE-LONG-CONTEXT-2026-12-12.md)

**Flash-Next on Strata finished the longest ledger fastest at 32.10 seconds.** For Qwen4-35B, Radiance IQ4R-V4 took 35.72 seconds against 52.46 for Strata IQ4_XS, a 31.9% reduction. Radiance IQ8R took 52.28 seconds. All seven configurations that fit the longest ledger answered it exactly.

## Results

Each cell gives **input tokens / request seconds**. The same text tokenizes differently across models. Dashes mark prompts beyond the route’s 32,768-token limit.

| Model and engine | 906 rows | 1,814 rows | 3,608 rows |
|---|---:|---:|---:|
| Flash-Next · Strata | 32,766 / 11.58 | 65,556 / 17.37 | 130,568 / 32.10 |
| Qwen4-35B · Radiance IQ4R | 32,777 / 13.00 | 65,567 / 19.56 | 130,579 / 35.72 |
| Qwen4-35B · Radiance IQ8R | 32,777 / 18.91 | 65,567 / 28.65 | 130,579 / 52.28 |
| Qwen4-35B · Strata | 32,777 / 13.79 | 65,567 / 26.70 | 130,579 / 52.46 |
| Inkling 2 Mini · Strata | 27,012 / 12.62 | 53,906 / 30.24 ‡ | 107,348 / 73.98 |
| Qwen3.8-27B · vLLM | 32,766 / 61.49 † | 65,556 / 46.41 | 130,568 / 116.00 |
| Qwen3.8-27B · SGLang | 32,766 / 100.07 † | 65,556 / 57.90 | 130,568 / 163.34 |
| Hy4-Flash · Strata | 27,252 / 39.90 | — | — |
| GLM-5.3-Flash · Maya | 28,513 / 61.38 | — | — |
| DeepSeek · Maya | 27,202 / 89.35 | — | — |
| DeepSeek · Strata | 27,202 / 119.94 | — | — |

† SGLang and vLLM started their engines on the first request. These two cells include startup and are unsuitable for comparing warm latency. Times otherwise exclude the separate router selection or side-server launch.

‡ Inkling returned all three correct codes, then repeated part of the answer and reached the 128-token output cap. This was the only exact-answer failure across 25 requests. Its longest answer was correct.

## Qwen4 at 130,579 tokens

The one-card Strata route spent 52.14 seconds processing the prompt and reported 145.1 tokens/s generating the 29-token reply. Dual-card Radiance IQ4R reached its first token in 35.45 seconds and reported 110.7 tokens/s during generation. Radiance finished earlier because it read the prompt faster. The different GPU counts, quantizations, P2P settings and serving paths limit conclusions about the engines themselves. No production route changed.

## Method and limits

Reused the seeded ledger generator in [the Radiance client](radiance_long_context.py) with target seeds 32768, 65536 and 130560 and the row counts above. SHA-256 matched each prompt to its earlier Radiance reference. Each request asks for three random references at about 5%, 50% and 95% of the rows, in order, with no extra text. Exactness ignores whitespace differences. Requested temperature zero, thinking off and a 128-token output cap. The engines can handle these options differently.

The hub ran one route at a time in ascending prompt length, then unloaded each owned backend. No outstanding KFD clients, fault holds or router latches remained. Each elapsed time covers one non-streaming chat request. Cache counts are zero where reported and unknown where absent. A single synthetic lookup per size does not establish sustained decode speed, maximum supported context or general quality. The 163,840 and 262,144 routes were tested through the longest shared ledger only.

[Hub measurements and hashes](results/all-routes-long-context-2026-12-12.json) · [Radiance measurements](results/radiance-long-context-2026-12-12.json)
