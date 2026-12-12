# Radiance on dual RX 7900 XTX at 131,072 context

December 12, 2026 · Isolated Qwen4-35B-A3B trials

Both variants returned all three requested codes in order at every length. The longest prompt used 130,579 tokens (99.6% of the configured window), followed by 29 output tokens. IQ4R-V4 finished 16.56 seconds earlier than IQ8R on that request. These configurations differ in both weight format and peer access.

## Results

| Input tokens | Configuration | Time to first token (s) | Total (s) | Answer tokens | Engine decode (tok/s) | Codes |
|---:|---|---:|---:|---:|---:|---:|
| 32,777 | IQ4R-V4, P2P on | 12.77 | 13.001 | 30 | 127.4 | 3/3 |
| 32,777 | IQ8R, P2P off | 18.47 | 18.907 | 30 | 66.8 | 3/3 |
| 65,567 | IQ4R-V4, P2P on | 19.32 | 19.556 | 22 | 93.5 | 3/3 |
| 65,567 | IQ8R, P2P off | 28.20 | 28.651 | 22 | 47.9 | 3/3 |
| 130,579 | IQ4R-V4, P2P on | 35.45 | 35.722 | 29 | 110.7 | 3/3 |
| 130,579 | IQ8R, P2P off | 51.76 | 52.279 | 29 | 56.0 | 3/3 |

Total time covers one non-streaming request to an already loaded server. Radiance supplied first-token and decode timings. The short answers make decode rates noisy. There was one run per length and configuration, with no Strata control, sustained generation or long conversation test.

## Method

Both used the [patched Radiance 2.9.0 loader](RADIANCE-IQ8R-FIX-2026-12-12.md) with CPU packing enabled, TP2, one sequence, BF16 KV, DFlash2, a disk-backed n-gram table, four checkpoint slots, 256 MiB prefix cache and a 12 GiB scoped memlock limit. Both allocated 1.41 GiB KV per GPU and reported full coverage for one 131,072-token session. The host prefix cache is smaller than the context window. Each server passed a separate short strict DSH read-tool check before the retrieval requests.

The [request script](radiance_long_context.py) generates a different synthetic ledger at each length. Each contains three named stations with random 12-character references near 5%, 50% and 95% of the rows. The request asks for the references in order at temperature zero with thinking disabled and a 128-token output limit. The script only sends requests to an already guarded local test server. [Measurements and prompt hashes](results/radiance-long-context-2026-12-12.json) confirm identical prompts across variants, exact agreement between tokenizer and usage counts, and zero cached tokens on every retrieval.

## Resource checks

| Configuration | Ready (s) | Minimum free VRAM, cards 0 / 1 (GiB) | Peak GPU temperature |
|---|---:|---:|---:|
| IQ4R-V4 | 37 | 11.61 / 11.95 | 70 °C |
| IQ8R | 26 | 3.86 / 4.20 | 77 °C |

Both owned servers unloaded with zero spill, no new kernel faults, empty cgroups and no remaining KFD clients. The guard released both locks. Production routes and settings were unchanged.
