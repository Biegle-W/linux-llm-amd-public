# Frozen rank-tier results

Supplied graded runs. Without run.json, coverage is inferred from grades; timing is unknown.

The core compares routes with a fully graded core. GPU holds exclude a run from every ranking. Extensions require at least three routes with a fully graded prefix. Capped, malformed and started errors are wrong; not-run and ungraded are not.

Wilson intervals are pointwise approximations for a fixed item mix. Each ranking and the longest-shared table uses its own exact two-sided McNemar/Holm family at α=0.05. No simultaneous guarantee across tables. Shared letters mean no detected difference, not equivalence. Minutes always refer to the whole run.

## Main ranking: first 45 items

### Complete routes (score order)

| Route | Group | Complete | Correct/scored | Scored/frozen | Score | Wilson 95% | Capped | Malformed | Not run | Ungraded | Used/budget (min) |
|---|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| qwen3.8-flash-next-iq3_xxs | A B | yes | 37/45 | 45/45 | 82.2% | 68.7%–90.7% | 0 | 0 | 0 | 0 | 14.77/15 |
| qwen3.8-27b-sglang-dflash2 | A C | yes | 36/45 | 45/45 | 80.0% | 66.2%–89.1% | 2 | 0 | 0 | 0 | 14.84/15 |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | A B C D | yes | 35/45 | 45/45 | 77.8% | 63.7%–87.5% | 0 | 0 | 0 | 0 | 30.00/30 |
| qwen3.8-27b-vllm | A B C D | yes | 34/45 | 45/45 | 75.6% | 61.3%–85.8% | 2 | 1 | 0 | 0 | 14.97/15 |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | A B C D | yes | 33/45 | 45/45 | 73.3% | 59.0%–84.0% | 0 | 1 | 0 | 0 | 30.00/30 |
| qwen4-35b-radiance-iq4r | A B C D | yes | 32/45 | 45/45 | 71.1% | 56.6%–82.3% | 0 | 0 | 0 | 0 | 6.99/30 |
| qwen4-35b-radiance-iq8r | A B C D | yes | 32/45 | 45/45 | 71.1% | 56.6%–82.3% | 0 | 0 | 0 | 0 | 11.91/30 |
| qwen4-35b-strata | A B C D | yes | 31/45 | 45/45 | 68.9% | 54.3%–80.5% | 0 | 0 | 0 | 0 | 10.27/30 |
| qwen4-35b-strata-rdna3-tp2 | A B C D | yes | 31/45 | 45/45 | 68.9% | 54.3%–80.5% | 0 | 0 | 0 | 0 | 3.40/30 |
| hy4-flash-sq-64-strata | A B C D | yes | 28/45 | 45/45 | 62.2% | 47.6%–74.9% | 0 | 1 | 0 | 0 | 16.43/30 |
| inkling-2-mini-sq-20-strata-2gpu | C D | yes | 23/45 | 45/45 | 51.1% | 37.0%–65.0% | 1 | 5 | 0 | 0 | 13.94/15 |
| glm-5.3-flash-maya | B D | yes | 22/45 | 45/45 | 48.9% | 35.0%–63.0% | 0 | 0 | 0 | 0 | 30.00/30 |

### Incomplete routes (unranked)

None.

### Per category (correct/scored; frozen N in header)

| Route | code (N=6) | instruction (N=7) | knowledge (N=11) | math (N=7) | reasoning (N=6) | tools (N=8) |
|---|---:|---:|---:|---:|---:|---:|
| qwen3.8-flash-next-iq3_xxs | 4/6 | 5/7 | 11/11 | 7/7 | 5/6 | 5/8 |
| qwen3.8-27b-sglang-dflash2 | 4/6 | 7/7 | 10/11 | 7/7 | 3/6 | 5/8 |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | 5/6 | 6/7 | 11/11 | 7/7 | 1/6 | 5/8 |
| qwen3.8-27b-vllm | 3/6 | 6/7 | 10/11 | 7/7 | 3/6 | 5/8 |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | 5/6 | 5/7 | 11/11 | 7/7 | 0/6 | 5/8 |
| qwen4-35b-radiance-iq4r | 3/6 | 3/7 | 11/11 | 7/7 | 3/6 | 5/8 |
| qwen4-35b-radiance-iq8r | 3/6 | 4/7 | 10/11 | 7/7 | 2/6 | 6/8 |
| qwen4-35b-strata | 5/6 | 3/7 | 10/11 | 7/7 | 1/6 | 5/8 |
| qwen4-35b-strata-rdna3-tp2 | 4/6 | 3/7 | 11/11 | 7/7 | 0/6 | 6/8 |
| hy4-flash-sq-64-strata | 2/6 | 7/7 | 8/11 | 5/7 | 1/6 | 5/8 |
| inkling-2-mini-sq-20-strata-2gpu | 3/6 | 3/7 | 9/11 | 4/7 | 0/6 | 4/8 |
| glm-5.3-flash-maya | 4/6 | 4/7 | 5/11 | 3/7 | 1/6 | 5/8 |

### Exact paired McNemar tests (Holm family: 66)

| A | B | Prefix N | A correct | B correct | A only | B only | Exact p | Holm p | Separated |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| qwen3.8-flash-next-iq3_xxs | qwen3.8-27b-sglang-dflash2 | 45 | 37 | 36 | 5 | 4 | 1 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | deepseek-v4.1-flash-1017-maya-unsloth-q1 | 45 | 37 | 35 | 4 | 2 | 0.6875 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen3.8-27b-vllm | 45 | 37 | 34 | 6 | 3 | 0.50781 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | deepseek-v4.1-flash-1017-strata-unsloth-q1 | 45 | 37 | 33 | 7 | 3 | 0.34375 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-radiance-iq4r | 45 | 37 | 32 | 5 | 0 | 0.0625 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-radiance-iq8r | 45 | 37 | 32 | 6 | 1 | 0.125 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-strata | 45 | 37 | 31 | 9 | 3 | 0.146 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-strata-rdna3-tp2 | 45 | 37 | 31 | 7 | 1 | 0.070312 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | hy4-flash-sq-64-strata | 45 | 37 | 28 | 12 | 3 | 0.035156 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | inkling-2-mini-sq-20-strata-2gpu | 45 | 37 | 23 | 15 | 1 | 0.0005188 | 0.034241 | yes |
| qwen3.8-flash-next-iq3_xxs | glm-5.3-flash-maya | 45 | 37 | 22 | 18 | 3 | 0.0014896 | 0.092358 | no |
| qwen3.8-27b-sglang-dflash2 | deepseek-v4.1-flash-1017-maya-unsloth-q1 | 45 | 36 | 35 | 4 | 3 | 1 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen3.8-27b-vllm | 45 | 36 | 34 | 3 | 1 | 0.625 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | deepseek-v4.1-flash-1017-strata-unsloth-q1 | 45 | 36 | 33 | 6 | 3 | 0.50781 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-radiance-iq4r | 45 | 36 | 32 | 8 | 4 | 0.3877 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-radiance-iq8r | 45 | 36 | 32 | 8 | 4 | 0.3877 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-strata | 45 | 36 | 31 | 9 | 4 | 0.26685 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-strata-rdna3-tp2 | 45 | 36 | 31 | 9 | 4 | 0.26685 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | hy4-flash-sq-64-strata | 45 | 36 | 28 | 10 | 2 | 0.038574 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | inkling-2-mini-sq-20-strata-2gpu | 45 | 36 | 23 | 14 | 1 | 0.00097656 | 0.0625 | no |
| qwen3.8-27b-sglang-dflash2 | glm-5.3-flash-maya | 45 | 36 | 22 | 15 | 1 | 0.0005188 | 0.034241 | yes |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | qwen3.8-27b-vllm | 45 | 35 | 34 | 4 | 3 | 1 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | deepseek-v4.1-flash-1017-strata-unsloth-q1 | 45 | 35 | 33 | 3 | 1 | 0.625 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | qwen4-35b-radiance-iq4r | 45 | 35 | 32 | 5 | 2 | 0.45312 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | qwen4-35b-radiance-iq8r | 45 | 35 | 32 | 5 | 2 | 0.45312 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | qwen4-35b-strata | 45 | 35 | 31 | 6 | 2 | 0.28906 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | qwen4-35b-strata-rdna3-tp2 | 45 | 35 | 31 | 5 | 1 | 0.21875 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | hy4-flash-sq-64-strata | 45 | 35 | 28 | 9 | 2 | 0.06543 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | inkling-2-mini-sq-20-strata-2gpu | 45 | 35 | 23 | 13 | 1 | 0.0018311 | 0.11169 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | glm-5.3-flash-maya | 45 | 35 | 22 | 14 | 1 | 0.00097656 | 0.0625 | no |
| qwen3.8-27b-vllm | deepseek-v4.1-flash-1017-strata-unsloth-q1 | 45 | 34 | 33 | 6 | 5 | 1 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-radiance-iq4r | 45 | 34 | 32 | 7 | 5 | 0.77441 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-radiance-iq8r | 45 | 34 | 32 | 7 | 5 | 0.77441 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-strata | 45 | 34 | 31 | 7 | 4 | 0.54883 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-strata-rdna3-tp2 | 45 | 34 | 31 | 8 | 5 | 0.58105 | 1 | no |
| qwen3.8-27b-vllm | hy4-flash-sq-64-strata | 45 | 34 | 28 | 10 | 4 | 0.17957 | 1 | no |
| qwen3.8-27b-vllm | inkling-2-mini-sq-20-strata-2gpu | 45 | 34 | 23 | 14 | 3 | 0.012726 | 0.75082 | no |
| qwen3.8-27b-vllm | glm-5.3-flash-maya | 45 | 34 | 22 | 13 | 1 | 0.0018311 | 0.11169 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | qwen4-35b-radiance-iq4r | 45 | 33 | 32 | 4 | 3 | 1 | 1 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | qwen4-35b-radiance-iq8r | 45 | 33 | 32 | 5 | 4 | 1 | 1 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | qwen4-35b-strata | 45 | 33 | 31 | 4 | 2 | 0.6875 | 1 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | qwen4-35b-strata-rdna3-tp2 | 45 | 33 | 31 | 4 | 2 | 0.6875 | 1 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | hy4-flash-sq-64-strata | 45 | 33 | 28 | 9 | 4 | 0.26685 | 1 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | inkling-2-mini-sq-20-strata-2gpu | 45 | 33 | 23 | 12 | 2 | 0.012939 | 0.75082 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | glm-5.3-flash-maya | 45 | 33 | 22 | 14 | 3 | 0.012726 | 0.75082 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-radiance-iq8r | 45 | 32 | 32 | 2 | 2 | 1 | 1 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-strata | 45 | 32 | 31 | 5 | 4 | 1 | 1 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-strata-rdna3-tp2 | 45 | 32 | 31 | 4 | 3 | 1 | 1 | no |
| qwen4-35b-radiance-iq4r | hy4-flash-sq-64-strata | 45 | 32 | 28 | 9 | 5 | 0.42395 | 1 | no |
| qwen4-35b-radiance-iq4r | inkling-2-mini-sq-20-strata-2gpu | 45 | 32 | 23 | 13 | 4 | 0.049042 | 1 | no |
| qwen4-35b-radiance-iq4r | glm-5.3-flash-maya | 45 | 32 | 22 | 15 | 5 | 0.041389 | 1 | no |
| qwen4-35b-radiance-iq8r | qwen4-35b-strata | 45 | 32 | 31 | 4 | 3 | 1 | 1 | no |
| qwen4-35b-radiance-iq8r | qwen4-35b-strata-rdna3-tp2 | 45 | 32 | 31 | 4 | 3 | 1 | 1 | no |
| qwen4-35b-radiance-iq8r | hy4-flash-sq-64-strata | 45 | 32 | 28 | 8 | 4 | 0.3877 | 1 | no |
| qwen4-35b-radiance-iq8r | inkling-2-mini-sq-20-strata-2gpu | 45 | 32 | 23 | 12 | 3 | 0.035156 | 1 | no |
| qwen4-35b-radiance-iq8r | glm-5.3-flash-maya | 45 | 32 | 22 | 14 | 4 | 0.030884 | 1 | no |
| qwen4-35b-strata | qwen4-35b-strata-rdna3-tp2 | 45 | 31 | 31 | 3 | 3 | 1 | 1 | no |
| qwen4-35b-strata | hy4-flash-sq-64-strata | 45 | 31 | 28 | 10 | 7 | 0.62906 | 1 | no |
| qwen4-35b-strata | inkling-2-mini-sq-20-strata-2gpu | 45 | 31 | 23 | 12 | 4 | 0.076813 | 1 | no |
| qwen4-35b-strata | glm-5.3-flash-maya | 45 | 31 | 22 | 13 | 4 | 0.049042 | 1 | no |
| qwen4-35b-strata-rdna3-tp2 | hy4-flash-sq-64-strata | 45 | 31 | 28 | 9 | 6 | 0.60724 | 1 | no |
| qwen4-35b-strata-rdna3-tp2 | inkling-2-mini-sq-20-strata-2gpu | 45 | 31 | 23 | 10 | 2 | 0.038574 | 1 | no |
| qwen4-35b-strata-rdna3-tp2 | glm-5.3-flash-maya | 45 | 31 | 22 | 14 | 5 | 0.063568 | 1 | no |
| hy4-flash-sq-64-strata | inkling-2-mini-sq-20-strata-2gpu | 45 | 28 | 23 | 9 | 4 | 0.26685 | 1 | no |
| hy4-flash-sq-64-strata | glm-5.3-flash-maya | 45 | 28 | 22 | 12 | 6 | 0.23788 | 1 | no |
| inkling-2-mini-sq-20-strata-2gpu | glm-5.3-flash-maya | 45 | 23 | 22 | 9 | 8 | 1 | 1 | no |

## Core ranking: first 30 items

### Complete routes (score order)

| Route | Group | Complete | Correct/scored | Scored/frozen | Score | Wilson 95% | Capped | Malformed | Not run | Ungraded | Used/budget (min) |
|---|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| qwen3.8-27b-sglang-dflash2 | A | yes | 26/30 | 30/30 | 86.7% | 70.3%–94.7% | 0 | 0 | 0 | 0 | 14.84/15 |
| qwen3.8-27b-vllm | A | yes | 25/30 | 30/30 | 83.3% | 66.4%–92.7% | 0 | 0 | 0 | 0 | 14.97/15 |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | A | yes | 24/30 | 30/30 | 80.0% | 62.7%–90.5% | 0 | 0 | 0 | 0 | 30.00/30 |
| qwen3.8-flash-next-iq3_xxs | A | yes | 24/30 | 30/30 | 80.0% | 62.7%–90.5% | 0 | 0 | 0 | 0 | 14.77/15 |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | A | yes | 23/30 | 30/30 | 76.7% | 59.1%–88.2% | 0 | 1 | 0 | 0 | 30.00/30 |
| qwen4-35b-strata | A | yes | 23/30 | 30/30 | 76.7% | 59.1%–88.2% | 0 | 0 | 0 | 0 | 10.27/30 |
| qwen4-35b-radiance-iq4r | A | yes | 21/30 | 30/30 | 70.0% | 52.1%–83.3% | 0 | 0 | 0 | 0 | 6.99/30 |
| qwen4-35b-radiance-iq8r | A | yes | 21/30 | 30/30 | 70.0% | 52.1%–83.3% | 0 | 0 | 0 | 0 | 11.91/30 |
| qwen4-35b-strata-rdna3-tp2 | A | yes | 21/30 | 30/30 | 70.0% | 52.1%–83.3% | 0 | 0 | 0 | 0 | 3.40/30 |
| hy4-flash-sq-64-strata | A | yes | 18/30 | 30/30 | 60.0% | 42.3%–75.4% | 0 | 1 | 0 | 0 | 16.43/30 |
| glm-5.3-flash-maya | A | yes | 16/30 | 30/30 | 53.3% | 36.1%–69.8% | 0 | 0 | 0 | 0 | 30.00/30 |
| inkling-2-mini-sq-20-strata-2gpu | A | yes | 16/30 | 30/30 | 53.3% | 36.1%–69.8% | 0 | 4 | 0 | 0 | 13.94/15 |

### Incomplete routes (unranked)

None.

### Per category (correct/scored; frozen N in header)

| Route | code (N=4) | instruction (N=4) | knowledge (N=8) | math (N=5) | reasoning (N=4) | tools (N=5) |
|---|---:|---:|---:|---:|---:|---:|
| qwen3.8-27b-sglang-dflash2 | 3/4 | 4/4 | 8/8 | 5/5 | 3/4 | 3/5 |
| qwen3.8-27b-vllm | 2/4 | 3/4 | 8/8 | 5/5 | 3/4 | 4/5 |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | 4/4 | 3/4 | 8/8 | 5/5 | 1/4 | 3/5 |
| qwen3.8-flash-next-iq3_xxs | 3/4 | 2/4 | 8/8 | 5/5 | 3/4 | 3/5 |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | 4/4 | 3/4 | 8/8 | 5/5 | 0/4 | 3/5 |
| qwen4-35b-strata | 4/4 | 1/4 | 8/8 | 5/5 | 1/4 | 4/5 |
| qwen4-35b-radiance-iq4r | 2/4 | 1/4 | 8/8 | 5/5 | 2/4 | 3/5 |
| qwen4-35b-radiance-iq8r | 2/4 | 1/4 | 8/8 | 5/5 | 1/4 | 4/5 |
| qwen4-35b-strata-rdna3-tp2 | 3/4 | 1/4 | 8/8 | 5/5 | 0/4 | 4/5 |
| hy4-flash-sq-64-strata | 1/4 | 4/4 | 7/8 | 3/5 | 1/4 | 2/5 |
| glm-5.3-flash-maya | 3/4 | 1/4 | 4/8 | 3/5 | 1/4 | 4/5 |
| inkling-2-mini-sq-20-strata-2gpu | 2/4 | 2/4 | 7/8 | 3/5 | 0/4 | 2/5 |

### Exact paired McNemar tests (Holm family: 66)

| A | B | Prefix N | A correct | B correct | A only | B only | Exact p | Holm p | Separated |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| qwen3.8-27b-sglang-dflash2 | qwen3.8-27b-vllm | 30 | 26 | 25 | 2 | 1 | 1 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | deepseek-v4.1-flash-1017-maya-unsloth-q1 | 30 | 26 | 24 | 4 | 2 | 0.6875 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen3.8-flash-next-iq3_xxs | 30 | 26 | 24 | 4 | 2 | 0.6875 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | deepseek-v4.1-flash-1017-strata-unsloth-q1 | 30 | 26 | 23 | 5 | 2 | 0.45312 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-strata | 30 | 26 | 23 | 7 | 4 | 0.54883 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-radiance-iq4r | 30 | 26 | 21 | 7 | 2 | 0.17969 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-radiance-iq8r | 30 | 26 | 21 | 8 | 3 | 0.22656 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-strata-rdna3-tp2 | 30 | 26 | 21 | 8 | 3 | 0.22656 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | hy4-flash-sq-64-strata | 30 | 26 | 18 | 9 | 1 | 0.021484 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | glm-5.3-flash-maya | 30 | 26 | 16 | 11 | 1 | 0.0063477 | 0.41895 | no |
| qwen3.8-27b-sglang-dflash2 | inkling-2-mini-sq-20-strata-2gpu | 30 | 26 | 16 | 11 | 1 | 0.0063477 | 0.41895 | no |
| qwen3.8-27b-vllm | deepseek-v4.1-flash-1017-maya-unsloth-q1 | 30 | 25 | 24 | 3 | 2 | 1 | 1 | no |
| qwen3.8-27b-vllm | qwen3.8-flash-next-iq3_xxs | 30 | 25 | 24 | 3 | 2 | 1 | 1 | no |
| qwen3.8-27b-vllm | deepseek-v4.1-flash-1017-strata-unsloth-q1 | 30 | 25 | 23 | 5 | 3 | 0.72656 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-strata | 30 | 25 | 23 | 6 | 4 | 0.75391 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-radiance-iq4r | 30 | 25 | 21 | 6 | 2 | 0.28906 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-radiance-iq8r | 30 | 25 | 21 | 7 | 3 | 0.34375 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-strata-rdna3-tp2 | 30 | 25 | 21 | 7 | 3 | 0.34375 | 1 | no |
| qwen3.8-27b-vllm | hy4-flash-sq-64-strata | 30 | 25 | 18 | 9 | 2 | 0.06543 | 1 | no |
| qwen3.8-27b-vllm | glm-5.3-flash-maya | 30 | 25 | 16 | 10 | 1 | 0.011719 | 0.75 | no |
| qwen3.8-27b-vllm | inkling-2-mini-sq-20-strata-2gpu | 30 | 25 | 16 | 11 | 2 | 0.022461 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | qwen3.8-flash-next-iq3_xxs | 30 | 24 | 24 | 2 | 2 | 1 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | deepseek-v4.1-flash-1017-strata-unsloth-q1 | 30 | 24 | 23 | 2 | 1 | 1 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | qwen4-35b-strata | 30 | 24 | 23 | 3 | 2 | 1 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | qwen4-35b-radiance-iq4r | 30 | 24 | 21 | 4 | 1 | 0.375 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | qwen4-35b-radiance-iq8r | 30 | 24 | 21 | 4 | 1 | 0.375 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | qwen4-35b-strata-rdna3-tp2 | 30 | 24 | 21 | 4 | 1 | 0.375 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | hy4-flash-sq-64-strata | 30 | 24 | 18 | 7 | 1 | 0.070312 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | glm-5.3-flash-maya | 30 | 24 | 16 | 9 | 1 | 0.021484 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | inkling-2-mini-sq-20-strata-2gpu | 30 | 24 | 16 | 9 | 1 | 0.021484 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | deepseek-v4.1-flash-1017-strata-unsloth-q1 | 30 | 24 | 23 | 4 | 3 | 1 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-strata | 30 | 24 | 23 | 4 | 3 | 1 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-radiance-iq4r | 30 | 24 | 21 | 3 | 0 | 0.25 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-radiance-iq8r | 30 | 24 | 21 | 4 | 1 | 0.375 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-strata-rdna3-tp2 | 30 | 24 | 21 | 4 | 1 | 0.375 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | hy4-flash-sq-64-strata | 30 | 24 | 18 | 8 | 2 | 0.10938 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | glm-5.3-flash-maya | 30 | 24 | 16 | 11 | 3 | 0.057373 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | inkling-2-mini-sq-20-strata-2gpu | 30 | 24 | 16 | 9 | 1 | 0.021484 | 1 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | qwen4-35b-strata | 30 | 23 | 23 | 2 | 2 | 1 | 1 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | qwen4-35b-radiance-iq4r | 30 | 23 | 21 | 4 | 2 | 0.6875 | 1 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | qwen4-35b-radiance-iq8r | 30 | 23 | 21 | 4 | 2 | 0.6875 | 1 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | qwen4-35b-strata-rdna3-tp2 | 30 | 23 | 21 | 4 | 2 | 0.6875 | 1 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | hy4-flash-sq-64-strata | 30 | 23 | 18 | 7 | 2 | 0.17969 | 1 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | glm-5.3-flash-maya | 30 | 23 | 16 | 9 | 2 | 0.06543 | 1 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | inkling-2-mini-sq-20-strata-2gpu | 30 | 23 | 16 | 8 | 1 | 0.039062 | 1 | no |
| qwen4-35b-strata | qwen4-35b-radiance-iq4r | 30 | 23 | 21 | 4 | 2 | 0.6875 | 1 | no |
| qwen4-35b-strata | qwen4-35b-radiance-iq8r | 30 | 23 | 21 | 3 | 1 | 0.625 | 1 | no |
| qwen4-35b-strata | qwen4-35b-strata-rdna3-tp2 | 30 | 23 | 21 | 3 | 1 | 0.625 | 1 | no |
| qwen4-35b-strata | hy4-flash-sq-64-strata | 30 | 23 | 18 | 9 | 4 | 0.26685 | 1 | no |
| qwen4-35b-strata | glm-5.3-flash-maya | 30 | 23 | 16 | 10 | 3 | 0.092285 | 1 | no |
| qwen4-35b-strata | inkling-2-mini-sq-20-strata-2gpu | 30 | 23 | 16 | 9 | 2 | 0.06543 | 1 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-radiance-iq8r | 30 | 21 | 21 | 1 | 1 | 1 | 1 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-strata-rdna3-tp2 | 30 | 21 | 21 | 3 | 3 | 1 | 1 | no |
| qwen4-35b-radiance-iq4r | hy4-flash-sq-64-strata | 30 | 21 | 18 | 6 | 3 | 0.50781 | 1 | no |
| qwen4-35b-radiance-iq4r | glm-5.3-flash-maya | 30 | 21 | 16 | 9 | 4 | 0.26685 | 1 | no |
| qwen4-35b-radiance-iq4r | inkling-2-mini-sq-20-strata-2gpu | 30 | 21 | 16 | 8 | 3 | 0.22656 | 1 | no |
| qwen4-35b-radiance-iq8r | qwen4-35b-strata-rdna3-tp2 | 30 | 21 | 21 | 2 | 2 | 1 | 1 | no |
| qwen4-35b-radiance-iq8r | hy4-flash-sq-64-strata | 30 | 21 | 18 | 6 | 3 | 0.50781 | 1 | no |
| qwen4-35b-radiance-iq8r | glm-5.3-flash-maya | 30 | 21 | 16 | 9 | 4 | 0.26685 | 1 | no |
| qwen4-35b-radiance-iq8r | inkling-2-mini-sq-20-strata-2gpu | 30 | 21 | 16 | 8 | 3 | 0.22656 | 1 | no |
| qwen4-35b-strata-rdna3-tp2 | hy4-flash-sq-64-strata | 30 | 21 | 18 | 7 | 4 | 0.54883 | 1 | no |
| qwen4-35b-strata-rdna3-tp2 | glm-5.3-flash-maya | 30 | 21 | 16 | 9 | 4 | 0.26685 | 1 | no |
| qwen4-35b-strata-rdna3-tp2 | inkling-2-mini-sq-20-strata-2gpu | 30 | 21 | 16 | 6 | 1 | 0.125 | 1 | no |
| hy4-flash-sq-64-strata | glm-5.3-flash-maya | 30 | 18 | 16 | 8 | 6 | 0.79053 | 1 | no |
| hy4-flash-sq-64-strata | inkling-2-mini-sq-20-strata-2gpu | 30 | 18 | 16 | 5 | 3 | 0.72656 | 1 | no |
| glm-5.3-flash-maya | inkling-2-mini-sq-20-strata-2gpu | 30 | 16 | 16 | 6 | 6 | 1 | 1 | no |

## Extended ranking: first 60 items

### Complete routes (score order)

| Route | Group | Complete | Correct/scored | Scored/frozen | Score | Wilson 95% | Capped | Malformed | Not run | Ungraded | Used/budget (min) |
|---|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| qwen3.8-flash-next-iq3_xxs | A B | yes | 50/60 | 60/60 | 83.3% | 72.0%–90.7% | 0 | 0 | 0 | 0 | 14.77/15 |
| qwen3.8-27b-sglang-dflash2 | A | yes | 49/60 | 60/60 | 81.7% | 70.1%–89.4% | 2 | 0 | 0 | 0 | 14.84/15 |
| qwen3.8-27b-vllm | A B C | yes | 47/60 | 60/60 | 78.3% | 66.4%–86.9% | 3 | 1 | 0 | 0 | 14.97/15 |
| qwen4-35b-radiance-iq4r | A B C | yes | 45/60 | 60/60 | 75.0% | 62.8%–84.2% | 0 | 0 | 0 | 0 | 6.99/30 |
| qwen4-35b-radiance-iq8r | A B C | yes | 45/60 | 60/60 | 75.0% | 62.8%–84.2% | 0 | 0 | 0 | 0 | 11.91/30 |
| hy4-flash-sq-64-strata | A B C | yes | 43/60 | 60/60 | 71.7% | 59.2%–81.5% | 0 | 1 | 0 | 0 | 16.43/30 |
| qwen4-35b-strata | A B C | yes | 43/60 | 60/60 | 71.7% | 59.2%–81.5% | 0 | 0 | 0 | 0 | 10.27/30 |
| qwen4-35b-strata-rdna3-tp2 | A B C | yes | 42/60 | 60/60 | 70.0% | 57.5%–80.1% | 0 | 0 | 0 | 0 | 3.40/30 |
| glm-5.3-flash-maya | B C | yes | 33/60 | 60/60 | 55.0% | 42.5%–66.9% | 0 | 0 | 0 | 0 | 30.00/30 |
| inkling-2-mini-sq-20-strata-2gpu | C | yes | 31/60 | 60/60 | 51.7% | 39.3%–63.8% | 1 | 6 | 0 | 0 | 13.94/15 |

### Incomplete routes (unranked)

None.

### Per category (correct/scored; frozen N in header)

| Route | code (N=9) | instruction (N=9) | knowledge (N=15) | math (N=9) | reasoning (N=8) | tools (N=10) |
|---|---:|---:|---:|---:|---:|---:|
| qwen3.8-flash-next-iq3_xxs | 6/9 | 7/9 | 15/15 | 9/9 | 6/8 | 7/10 |
| qwen3.8-27b-sglang-dflash2 | 6/9 | 9/9 | 13/15 | 9/9 | 5/8 | 7/10 |
| qwen3.8-27b-vllm | 6/9 | 8/9 | 13/15 | 9/9 | 5/8 | 6/10 |
| qwen4-35b-radiance-iq4r | 6/9 | 4/9 | 15/15 | 9/9 | 4/8 | 7/10 |
| qwen4-35b-radiance-iq8r | 6/9 | 5/9 | 13/15 | 9/9 | 4/8 | 8/10 |
| hy4-flash-sq-64-strata | 5/9 | 9/9 | 12/15 | 7/9 | 3/8 | 7/10 |
| qwen4-35b-strata | 7/9 | 4/9 | 13/15 | 9/9 | 3/8 | 7/10 |
| qwen4-35b-strata-rdna3-tp2 | 6/9 | 4/9 | 14/15 | 9/9 | 1/8 | 8/10 |
| glm-5.3-flash-maya | 7/9 | 6/9 | 8/15 | 3/9 | 2/8 | 7/10 |
| inkling-2-mini-sq-20-strata-2gpu | 5/9 | 4/9 | 11/15 | 5/9 | 1/8 | 5/10 |

### Exact paired McNemar tests (Holm family: 45)

| A | B | Prefix N | A correct | B correct | A only | B only | Exact p | Holm p | Separated |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| qwen3.8-flash-next-iq3_xxs | qwen3.8-27b-sglang-dflash2 | 60 | 50 | 49 | 7 | 6 | 1 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen3.8-27b-vllm | 60 | 50 | 47 | 8 | 5 | 0.58105 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-radiance-iq4r | 60 | 50 | 45 | 6 | 1 | 0.125 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-radiance-iq8r | 60 | 50 | 45 | 8 | 3 | 0.22656 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | hy4-flash-sq-64-strata | 60 | 50 | 43 | 12 | 5 | 0.14346 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-strata | 60 | 50 | 43 | 11 | 4 | 0.11847 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-strata-rdna3-tp2 | 60 | 50 | 42 | 10 | 2 | 0.038574 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | glm-5.3-flash-maya | 60 | 50 | 33 | 22 | 5 | 0.0015137 | 0.063576 | no |
| qwen3.8-flash-next-iq3_xxs | inkling-2-mini-sq-20-strata-2gpu | 60 | 50 | 31 | 21 | 2 | 6.6042e-05 | 0.0029719 | yes |
| qwen3.8-27b-sglang-dflash2 | qwen3.8-27b-vllm | 60 | 49 | 47 | 4 | 2 | 0.6875 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-radiance-iq4r | 60 | 49 | 45 | 10 | 6 | 0.4545 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-radiance-iq8r | 60 | 49 | 45 | 10 | 6 | 0.4545 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | hy4-flash-sq-64-strata | 60 | 49 | 43 | 10 | 4 | 0.17957 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-strata | 60 | 49 | 43 | 11 | 5 | 0.21011 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-strata-rdna3-tp2 | 60 | 49 | 42 | 12 | 5 | 0.14346 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | glm-5.3-flash-maya | 60 | 49 | 33 | 19 | 3 | 0.00085545 | 0.036784 | yes |
| qwen3.8-27b-sglang-dflash2 | inkling-2-mini-sq-20-strata-2gpu | 60 | 49 | 31 | 20 | 2 | 0.00012112 | 0.0053291 | yes |
| qwen3.8-27b-vllm | qwen4-35b-radiance-iq4r | 60 | 47 | 45 | 9 | 7 | 0.80362 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-radiance-iq8r | 60 | 47 | 45 | 9 | 7 | 0.80362 | 1 | no |
| qwen3.8-27b-vllm | hy4-flash-sq-64-strata | 60 | 47 | 43 | 10 | 6 | 0.4545 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-strata | 60 | 47 | 43 | 9 | 5 | 0.42395 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-strata-rdna3-tp2 | 60 | 47 | 42 | 11 | 6 | 0.33231 | 1 | no |
| qwen3.8-27b-vllm | glm-5.3-flash-maya | 60 | 47 | 33 | 17 | 3 | 0.0025768 | 0.10307 | no |
| qwen3.8-27b-vllm | inkling-2-mini-sq-20-strata-2gpu | 60 | 47 | 31 | 20 | 4 | 0.0015439 | 0.063576 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-radiance-iq8r | 60 | 45 | 45 | 3 | 3 | 1 | 1 | no |
| qwen4-35b-radiance-iq4r | hy4-flash-sq-64-strata | 60 | 45 | 43 | 9 | 7 | 0.80362 | 1 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-strata | 60 | 45 | 43 | 7 | 5 | 0.77441 | 1 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-strata-rdna3-tp2 | 60 | 45 | 42 | 7 | 4 | 0.54883 | 1 | no |
| qwen4-35b-radiance-iq4r | glm-5.3-flash-maya | 60 | 45 | 33 | 19 | 7 | 0.028959 | 0.95566 | no |
| qwen4-35b-radiance-iq4r | inkling-2-mini-sq-20-strata-2gpu | 60 | 45 | 31 | 20 | 6 | 0.0093553 | 0.3555 | no |
| qwen4-35b-radiance-iq8r | hy4-flash-sq-64-strata | 60 | 45 | 43 | 8 | 6 | 0.79053 | 1 | no |
| qwen4-35b-radiance-iq8r | qwen4-35b-strata | 60 | 45 | 43 | 6 | 4 | 0.75391 | 1 | no |
| qwen4-35b-radiance-iq8r | qwen4-35b-strata-rdna3-tp2 | 60 | 45 | 42 | 7 | 4 | 0.54883 | 1 | no |
| qwen4-35b-radiance-iq8r | glm-5.3-flash-maya | 60 | 45 | 33 | 18 | 6 | 0.022656 | 0.7703 | no |
| qwen4-35b-radiance-iq8r | inkling-2-mini-sq-20-strata-2gpu | 60 | 45 | 31 | 18 | 4 | 0.0043435 | 0.1694 | no |
| hy4-flash-sq-64-strata | qwen4-35b-strata | 60 | 43 | 43 | 10 | 10 | 1 | 1 | no |
| hy4-flash-sq-64-strata | qwen4-35b-strata-rdna3-tp2 | 60 | 43 | 42 | 10 | 9 | 1 | 1 | no |
| hy4-flash-sq-64-strata | glm-5.3-flash-maya | 60 | 43 | 33 | 16 | 6 | 0.052479 | 1 | no |
| hy4-flash-sq-64-strata | inkling-2-mini-sq-20-strata-2gpu | 60 | 43 | 31 | 16 | 4 | 0.011818 | 0.43726 | no |
| qwen4-35b-strata | qwen4-35b-strata-rdna3-tp2 | 60 | 43 | 42 | 4 | 3 | 1 | 1 | no |
| qwen4-35b-strata | glm-5.3-flash-maya | 60 | 43 | 33 | 17 | 7 | 0.063915 | 1 | no |
| qwen4-35b-strata | inkling-2-mini-sq-20-strata-2gpu | 60 | 43 | 31 | 17 | 5 | 0.016901 | 0.59152 | no |
| qwen4-35b-strata-rdna3-tp2 | glm-5.3-flash-maya | 60 | 42 | 33 | 17 | 8 | 0.10775 | 1 | no |
| qwen4-35b-strata-rdna3-tp2 | inkling-2-mini-sq-20-strata-2gpu | 60 | 42 | 31 | 14 | 3 | 0.012726 | 0.45813 | no |
| glm-5.3-flash-maya | inkling-2-mini-sq-20-strata-2gpu | 60 | 33 | 31 | 13 | 11 | 0.83882 | 1 | no |

## Extended ranking: first 75 items

### Complete routes (score order)

| Route | Group | Complete | Correct/scored | Scored/frozen | Score | Wilson 95% | Capped | Malformed | Not run | Ungraded | Used/budget (min) |
|---|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| qwen3.8-flash-next-iq3_xxs | A | yes | 64/75 | 75/75 | 85.3% | 75.6%–91.6% | 0 | 0 | 0 | 0 | 14.77/15 |
| qwen3.8-27b-sglang-dflash2 | A B | yes | 59/75 | 75/75 | 78.7% | 68.1%–86.4% | 3 | 0 | 0 | 0 | 14.84/15 |
| qwen3.8-27b-vllm | A B C | yes | 57/75 | 75/75 | 76.0% | 65.2%–84.2% | 5 | 1 | 0 | 0 | 14.97/15 |
| qwen4-35b-radiance-iq4r | A B C | yes | 56/75 | 75/75 | 74.7% | 63.8%–83.1% | 0 | 0 | 0 | 0 | 6.99/30 |
| qwen4-35b-radiance-iq8r | A B C | yes | 54/75 | 75/75 | 72.0% | 61.0%–80.9% | 0 | 0 | 0 | 0 | 11.91/30 |
| hy4-flash-sq-64-strata | A B C | yes | 53/75 | 75/75 | 70.7% | 59.6%–79.8% | 0 | 1 | 0 | 0 | 16.43/30 |
| qwen4-35b-strata-rdna3-tp2 | A B C | yes | 52/75 | 75/75 | 69.3% | 58.2%–78.6% | 0 | 0 | 0 | 0 | 3.40/30 |
| qwen4-35b-strata | A B C | yes | 51/75 | 75/75 | 68.0% | 56.8%–77.5% | 0 | 0 | 0 | 0 | 10.27/30 |
| glm-5.3-flash-maya | B C | yes | 43/75 | 75/75 | 57.3% | 46.1%–67.9% | 0 | 0 | 0 | 0 | 30.00/30 |
| inkling-2-mini-sq-20-strata-2gpu | C | yes | 39/75 | 75/75 | 52.0% | 40.9%–62.9% | 1 | 9 | 0 | 0 | 13.94/15 |

### Incomplete routes (unranked)

None.

### Per category (correct/scored; frozen N in header)

| Route | code (N=11) | instruction (N=11) | knowledge (N=19) | math (N=11) | reasoning (N=10) | tools (N=13) |
|---|---:|---:|---:|---:|---:|---:|
| qwen3.8-flash-next-iq3_xxs | 7/11 | 9/11 | 19/19 | 11/11 | 8/10 | 10/13 |
| qwen3.8-27b-sglang-dflash2 | 6/11 | 11/11 | 15/19 | 11/11 | 6/10 | 10/13 |
| qwen3.8-27b-vllm | 6/11 | 10/11 | 16/19 | 11/11 | 5/10 | 9/13 |
| qwen4-35b-radiance-iq4r | 7/11 | 6/11 | 19/19 | 11/11 | 4/10 | 9/13 |
| qwen4-35b-radiance-iq8r | 7/11 | 6/11 | 16/19 | 11/11 | 4/10 | 10/13 |
| hy4-flash-sq-64-strata | 5/11 | 11/11 | 15/19 | 9/11 | 4/10 | 9/13 |
| qwen4-35b-strata-rdna3-tp2 | 6/11 | 5/11 | 18/19 | 11/11 | 1/10 | 11/13 |
| qwen4-35b-strata | 7/11 | 5/11 | 17/19 | 11/11 | 3/10 | 8/13 |
| glm-5.3-flash-maya | 7/11 | 8/11 | 10/19 | 5/11 | 3/10 | 10/13 |
| inkling-2-mini-sq-20-strata-2gpu | 7/11 | 5/11 | 12/19 | 6/11 | 1/10 | 8/13 |

### Exact paired McNemar tests (Holm family: 45)

| A | B | Prefix N | A correct | B correct | A only | B only | Exact p | Holm p | Separated |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| qwen3.8-flash-next-iq3_xxs | qwen3.8-27b-sglang-dflash2 | 75 | 64 | 59 | 11 | 6 | 0.33231 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen3.8-27b-vllm | 75 | 64 | 57 | 12 | 5 | 0.14346 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-radiance-iq4r | 75 | 64 | 56 | 9 | 1 | 0.021484 | 0.70193 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-radiance-iq8r | 75 | 64 | 54 | 13 | 3 | 0.021271 | 0.70193 | no |
| qwen3.8-flash-next-iq3_xxs | hy4-flash-sq-64-strata | 75 | 64 | 53 | 16 | 5 | 0.026604 | 0.82471 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-strata-rdna3-tp2 | 75 | 64 | 52 | 14 | 2 | 0.0041809 | 0.16724 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-strata | 75 | 64 | 51 | 17 | 4 | 0.0071974 | 0.2663 | no |
| qwen3.8-flash-next-iq3_xxs | glm-5.3-flash-maya | 75 | 64 | 43 | 26 | 5 | 0.0001922 | 0.0084566 | yes |
| qwen3.8-flash-next-iq3_xxs | inkling-2-mini-sq-20-strata-2gpu | 75 | 64 | 39 | 28 | 3 | 4.6492e-06 | 0.00020921 | yes |
| qwen3.8-27b-sglang-dflash2 | qwen3.8-27b-vllm | 75 | 59 | 57 | 5 | 3 | 0.72656 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-radiance-iq4r | 75 | 59 | 56 | 12 | 9 | 0.66362 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-radiance-iq8r | 75 | 59 | 54 | 13 | 8 | 0.38331 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | hy4-flash-sq-64-strata | 75 | 59 | 53 | 12 | 6 | 0.23788 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-strata-rdna3-tp2 | 75 | 59 | 52 | 14 | 7 | 0.18925 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-strata | 75 | 59 | 51 | 15 | 7 | 0.1338 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | glm-5.3-flash-maya | 75 | 59 | 43 | 21 | 5 | 0.0024939 | 0.10225 | no |
| qwen3.8-27b-sglang-dflash2 | inkling-2-mini-sq-20-strata-2gpu | 75 | 59 | 39 | 25 | 5 | 0.00032491 | 0.013971 | yes |
| qwen3.8-27b-vllm | qwen4-35b-radiance-iq4r | 75 | 57 | 56 | 10 | 9 | 1 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-radiance-iq8r | 75 | 57 | 54 | 12 | 9 | 0.66362 | 1 | no |
| qwen3.8-27b-vllm | hy4-flash-sq-64-strata | 75 | 57 | 53 | 12 | 8 | 0.50344 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-strata-rdna3-tp2 | 75 | 57 | 52 | 12 | 7 | 0.35928 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-strata | 75 | 57 | 51 | 12 | 6 | 0.23788 | 1 | no |
| qwen3.8-27b-vllm | glm-5.3-flash-maya | 75 | 57 | 43 | 18 | 4 | 0.0043435 | 0.1694 | no |
| qwen3.8-27b-vllm | inkling-2-mini-sq-20-strata-2gpu | 75 | 57 | 39 | 25 | 7 | 0.0021024 | 0.088301 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-radiance-iq8r | 75 | 56 | 54 | 5 | 3 | 0.72656 | 1 | no |
| qwen4-35b-radiance-iq4r | hy4-flash-sq-64-strata | 75 | 56 | 53 | 11 | 8 | 0.64761 | 1 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-strata-rdna3-tp2 | 75 | 56 | 52 | 9 | 5 | 0.42395 | 1 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-strata | 75 | 56 | 51 | 10 | 5 | 0.30176 | 1 | no |
| qwen4-35b-radiance-iq4r | glm-5.3-flash-maya | 75 | 56 | 43 | 22 | 9 | 0.029449 | 0.88348 | no |
| qwen4-35b-radiance-iq4r | inkling-2-mini-sq-20-strata-2gpu | 75 | 56 | 39 | 25 | 8 | 0.0045514 | 0.17295 | no |
| qwen4-35b-radiance-iq8r | hy4-flash-sq-64-strata | 75 | 54 | 53 | 10 | 9 | 1 | 1 | no |
| qwen4-35b-radiance-iq8r | qwen4-35b-strata-rdna3-tp2 | 75 | 54 | 52 | 8 | 6 | 0.79053 | 1 | no |
| qwen4-35b-radiance-iq8r | qwen4-35b-strata | 75 | 54 | 51 | 8 | 5 | 0.58105 | 1 | no |
| qwen4-35b-radiance-iq8r | glm-5.3-flash-maya | 75 | 54 | 43 | 21 | 10 | 0.070756 | 1 | no |
| qwen4-35b-radiance-iq8r | inkling-2-mini-sq-20-strata-2gpu | 75 | 54 | 39 | 22 | 7 | 0.0081301 | 0.29268 | no |
| hy4-flash-sq-64-strata | qwen4-35b-strata-rdna3-tp2 | 75 | 53 | 52 | 12 | 11 | 1 | 1 | no |
| hy4-flash-sq-64-strata | qwen4-35b-strata | 75 | 53 | 51 | 13 | 11 | 0.83882 | 1 | no |
| hy4-flash-sq-64-strata | glm-5.3-flash-maya | 75 | 53 | 43 | 18 | 8 | 0.075519 | 1 | no |
| hy4-flash-sq-64-strata | inkling-2-mini-sq-20-strata-2gpu | 75 | 53 | 39 | 21 | 7 | 0.012541 | 0.43893 | no |
| qwen4-35b-strata-rdna3-tp2 | qwen4-35b-strata | 75 | 52 | 51 | 5 | 4 | 1 | 1 | no |
| qwen4-35b-strata-rdna3-tp2 | glm-5.3-flash-maya | 75 | 52 | 43 | 19 | 10 | 0.13605 | 1 | no |
| qwen4-35b-strata-rdna3-tp2 | inkling-2-mini-sq-20-strata-2gpu | 75 | 52 | 39 | 19 | 6 | 0.014633 | 0.49753 | no |
| qwen4-35b-strata | glm-5.3-flash-maya | 75 | 51 | 43 | 19 | 11 | 0.20049 | 1 | no |
| qwen4-35b-strata | inkling-2-mini-sq-20-strata-2gpu | 75 | 51 | 39 | 22 | 10 | 0.050102 | 1 | no |
| glm-5.3-flash-maya | inkling-2-mini-sq-20-strata-2gpu | 75 | 43 | 39 | 18 | 14 | 0.59661 | 1 | no |

## Extended ranking: first 90 items

### Complete routes (score order)

| Route | Group | Complete | Correct/scored | Scored/frozen | Score | Wilson 95% | Capped | Malformed | Not run | Ungraded | Used/budget (min) |
|---|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| qwen3.8-flash-next-iq3_xxs | A | yes | 76/90 | 90/90 | 84.4% | 75.6%–90.5% | 1 | 0 | 0 | 0 | 14.77/15 |
| qwen3.8-27b-sglang-dflash2 | A B C | yes | 70/90 | 90/90 | 77.8% | 68.2%–85.1% | 5 | 0 | 0 | 0 | 14.84/15 |
| qwen3.8-27b-vllm | A B | yes | 69/90 | 90/90 | 76.7% | 66.9%–84.2% | 6 | 1 | 0 | 0 | 14.97/15 |
| qwen4-35b-radiance-iq4r | A B C | yes | 66/90 | 90/90 | 73.3% | 63.4%–81.4% | 0 | 0 | 0 | 0 | 6.99/30 |
| qwen4-35b-radiance-iq8r | A B C | yes | 64/90 | 90/90 | 71.1% | 61.0%–79.5% | 0 | 0 | 0 | 0 | 11.91/30 |
| qwen4-35b-strata | A B C | yes | 63/90 | 90/90 | 70.0% | 59.9%–78.5% | 0 | 0 | 0 | 0 | 10.27/30 |
| qwen4-35b-strata-rdna3-tp2 | A B C | yes | 63/90 | 90/90 | 70.0% | 59.9%–78.5% | 0 | 1 | 0 | 0 | 3.40/30 |
| hy4-flash-sq-64-strata | A B C | yes | 62/90 | 90/90 | 68.9% | 58.7%–77.5% | 0 | 1 | 0 | 0 | 16.43/30 |
| glm-5.3-flash-maya | C | yes | 51/90 | 90/90 | 56.7% | 46.4%–66.4% | 0 | 0 | 0 | 0 | 30.00/30 |
| inkling-2-mini-sq-20-strata-2gpu | B C | yes | 51/90 | 90/90 | 56.7% | 46.4%–66.4% | 2 | 9 | 0 | 0 | 13.94/15 |

### Incomplete routes (unranked)

None.

### Per category (correct/scored; frozen N in header)

| Route | code (N=13) | instruction (N=13) | knowledge (N=23) | math (N=13) | reasoning (N=13) | tools (N=15) |
|---|---:|---:|---:|---:|---:|---:|
| qwen3.8-flash-next-iq3_xxs | 8/13 | 11/13 | 23/23 | 13/13 | 9/13 | 12/15 |
| qwen3.8-27b-sglang-dflash2 | 6/13 | 13/13 | 18/23 | 13/13 | 8/13 | 12/15 |
| qwen3.8-27b-vllm | 7/13 | 12/13 | 20/23 | 13/13 | 7/13 | 10/15 |
| qwen4-35b-radiance-iq4r | 8/13 | 8/13 | 23/23 | 13/13 | 4/13 | 10/15 |
| qwen4-35b-radiance-iq8r | 8/13 | 8/13 | 20/23 | 13/13 | 4/13 | 11/15 |
| qwen4-35b-strata | 9/13 | 6/13 | 21/23 | 13/13 | 5/13 | 9/15 |
| qwen4-35b-strata-rdna3-tp2 | 8/13 | 7/13 | 22/23 | 13/13 | 1/13 | 12/15 |
| hy4-flash-sq-64-strata | 6/13 | 12/13 | 19/23 | 10/13 | 5/13 | 10/15 |
| glm-5.3-flash-maya | 8/13 | 10/13 | 12/23 | 5/13 | 5/13 | 11/15 |
| inkling-2-mini-sq-20-strata-2gpu | 9/13 | 7/13 | 15/23 | 8/13 | 2/13 | 10/15 |

### Exact paired McNemar tests (Holm family: 45)

| A | B | Prefix N | A correct | B correct | A only | B only | Exact p | Holm p | Separated |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| qwen3.8-flash-next-iq3_xxs | qwen3.8-27b-sglang-dflash2 | 90 | 76 | 70 | 13 | 7 | 0.26318 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen3.8-27b-vllm | 90 | 76 | 69 | 13 | 6 | 0.16707 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-radiance-iq4r | 90 | 76 | 66 | 11 | 1 | 0.0063477 | 0.24121 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-radiance-iq8r | 90 | 76 | 64 | 15 | 3 | 0.0075378 | 0.2789 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-strata | 90 | 76 | 63 | 19 | 6 | 0.014633 | 0.51217 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-strata-rdna3-tp2 | 90 | 76 | 63 | 16 | 3 | 0.004425 | 0.17258 | no |
| qwen3.8-flash-next-iq3_xxs | hy4-flash-sq-64-strata | 90 | 76 | 62 | 20 | 6 | 0.0093553 | 0.33679 | no |
| qwen3.8-flash-next-iq3_xxs | glm-5.3-flash-maya | 90 | 76 | 51 | 31 | 6 | 4.1258e-05 | 0.0018153 | yes |
| qwen3.8-flash-next-iq3_xxs | inkling-2-mini-sq-20-strata-2gpu | 90 | 76 | 51 | 29 | 4 | 1.0929e-05 | 0.00049179 | yes |
| qwen3.8-27b-sglang-dflash2 | qwen3.8-27b-vllm | 90 | 70 | 69 | 6 | 5 | 1 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-radiance-iq4r | 90 | 70 | 66 | 15 | 11 | 0.5572 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-radiance-iq8r | 90 | 70 | 64 | 16 | 10 | 0.32694 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-strata | 90 | 70 | 63 | 18 | 11 | 0.26493 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-strata-rdna3-tp2 | 90 | 70 | 63 | 17 | 10 | 0.24779 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | hy4-flash-sq-64-strata | 90 | 70 | 62 | 17 | 9 | 0.16864 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | glm-5.3-flash-maya | 90 | 70 | 51 | 26 | 7 | 0.0013187 | 0.055387 | no |
| qwen3.8-27b-sglang-dflash2 | inkling-2-mini-sq-20-strata-2gpu | 90 | 70 | 51 | 26 | 7 | 0.0013187 | 0.055387 | no |
| qwen3.8-27b-vllm | qwen4-35b-radiance-iq4r | 90 | 69 | 66 | 12 | 9 | 0.66362 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-radiance-iq8r | 90 | 69 | 64 | 14 | 9 | 0.40487 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-strata | 90 | 69 | 63 | 14 | 8 | 0.28628 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-strata-rdna3-tp2 | 90 | 69 | 63 | 14 | 8 | 0.28628 | 1 | no |
| qwen3.8-27b-vllm | hy4-flash-sq-64-strata | 90 | 69 | 62 | 16 | 9 | 0.22952 | 1 | no |
| qwen3.8-27b-vllm | glm-5.3-flash-maya | 90 | 69 | 51 | 23 | 5 | 0.00091223 | 0.039226 | yes |
| qwen3.8-27b-vllm | inkling-2-mini-sq-20-strata-2gpu | 90 | 69 | 51 | 27 | 9 | 0.0039332 | 0.15733 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-radiance-iq8r | 90 | 66 | 64 | 5 | 3 | 0.72656 | 1 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-strata | 90 | 66 | 63 | 11 | 8 | 0.64761 | 1 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-strata-rdna3-tp2 | 90 | 66 | 63 | 9 | 6 | 0.60724 | 1 | no |
| qwen4-35b-radiance-iq4r | hy4-flash-sq-64-strata | 90 | 66 | 62 | 13 | 9 | 0.52347 | 1 | no |
| qwen4-35b-radiance-iq4r | glm-5.3-flash-maya | 90 | 66 | 51 | 26 | 11 | 0.020074 | 0.68251 | no |
| qwen4-35b-radiance-iq4r | inkling-2-mini-sq-20-strata-2gpu | 90 | 66 | 51 | 26 | 11 | 0.020074 | 0.68251 | no |
| qwen4-35b-radiance-iq8r | qwen4-35b-strata | 90 | 64 | 63 | 9 | 8 | 1 | 1 | no |
| qwen4-35b-radiance-iq8r | qwen4-35b-strata-rdna3-tp2 | 90 | 64 | 63 | 8 | 7 | 1 | 1 | no |
| qwen4-35b-radiance-iq8r | hy4-flash-sq-64-strata | 90 | 64 | 62 | 12 | 10 | 0.83181 | 1 | no |
| qwen4-35b-radiance-iq8r | glm-5.3-flash-maya | 90 | 64 | 51 | 25 | 12 | 0.047031 | 1 | no |
| qwen4-35b-radiance-iq8r | inkling-2-mini-sq-20-strata-2gpu | 90 | 64 | 51 | 23 | 10 | 0.035082 | 1 | no |
| qwen4-35b-strata | qwen4-35b-strata-rdna3-tp2 | 90 | 63 | 63 | 6 | 6 | 1 | 1 | no |
| qwen4-35b-strata | hy4-flash-sq-64-strata | 90 | 63 | 62 | 15 | 14 | 1 | 1 | no |
| qwen4-35b-strata | glm-5.3-flash-maya | 90 | 63 | 51 | 24 | 12 | 0.065245 | 1 | no |
| qwen4-35b-strata | inkling-2-mini-sq-20-strata-2gpu | 90 | 63 | 51 | 24 | 12 | 0.065245 | 1 | no |
| qwen4-35b-strata-rdna3-tp2 | hy4-flash-sq-64-strata | 90 | 63 | 62 | 14 | 13 | 1 | 1 | no |
| qwen4-35b-strata-rdna3-tp2 | glm-5.3-flash-maya | 90 | 63 | 51 | 24 | 12 | 0.065245 | 1 | no |
| qwen4-35b-strata-rdna3-tp2 | inkling-2-mini-sq-20-strata-2gpu | 90 | 63 | 51 | 20 | 8 | 0.035698 | 1 | no |
| hy4-flash-sq-64-strata | glm-5.3-flash-maya | 90 | 62 | 51 | 21 | 10 | 0.070756 | 1 | no |
| hy4-flash-sq-64-strata | inkling-2-mini-sq-20-strata-2gpu | 90 | 62 | 51 | 23 | 12 | 0.089531 | 1 | no |
| glm-5.3-flash-maya | inkling-2-mini-sq-20-strata-2gpu | 90 | 51 | 51 | 19 | 19 | 1 | 1 | no |

## Extended ranking: first 105 items

### Complete routes (score order)

| Route | Group | Complete | Correct/scored | Scored/frozen | Score | Wilson 95% | Capped | Malformed | Not run | Ungraded | Used/budget (min) |
|---|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| qwen3.8-flash-next-iq3_xxs | A | yes | 89/105 | 105/105 | 84.8% | 76.7%–90.4% | 2 | 0 | 0 | 0 | 14.77/15 |
| qwen3.8-27b-sglang-dflash2 | A B | yes | 80/105 | 105/105 | 76.2% | 67.2%–83.3% | 6 | 0 | 0 | 0 | 14.84/15 |
| qwen3.8-27b-vllm | A B | yes | 77/105 | 105/105 | 73.3% | 64.2%–80.9% | 10 | 1 | 0 | 0 | 14.97/15 |
| qwen4-35b-radiance-iq4r | A B | yes | 75/105 | 105/105 | 71.4% | 62.2%–79.2% | 0 | 1 | 0 | 0 | 6.99/30 |
| qwen4-35b-radiance-iq8r | A B | yes | 74/105 | 105/105 | 70.5% | 61.2%–78.4% | 0 | 0 | 0 | 0 | 11.91/30 |
| qwen4-35b-strata | A B | yes | 73/105 | 105/105 | 69.5% | 60.2%–77.5% | 0 | 0 | 0 | 0 | 10.27/30 |
| qwen4-35b-strata-rdna3-tp2 | B | yes | 72/105 | 105/105 | 68.6% | 59.2%–76.7% | 0 | 1 | 0 | 0 | 3.40/30 |
| hy4-flash-sq-64-strata | A B | yes | 71/105 | 105/105 | 67.6% | 58.2%–75.8% | 0 | 2 | 0 | 0 | 16.43/30 |
| glm-5.3-flash-maya | B | yes | 61/105 | 105/105 | 58.1% | 48.5%–67.1% | 0 | 0 | 0 | 0 | 30.00/30 |
| inkling-2-mini-sq-20-strata-2gpu | B | yes | 60/105 | 105/105 | 57.1% | 47.6%–66.2% | 3 | 10 | 0 | 0 | 13.94/15 |

### Incomplete routes (unranked)

None.

### Per category (correct/scored; frozen N in header)

| Route | code (N=13) | instruction (N=16) | knowledge (N=27) | math (N=16) | reasoning (N=15) | tools (N=18) |
|---|---:|---:|---:|---:|---:|---:|
| qwen3.8-flash-next-iq3_xxs | 8/13 | 13/16 | 26/27 | 16/16 | 11/15 | 15/18 |
| qwen3.8-27b-sglang-dflash2 | 6/13 | 15/16 | 20/27 | 16/16 | 8/15 | 15/18 |
| qwen3.8-27b-vllm | 7/13 | 14/16 | 22/27 | 15/16 | 7/15 | 12/18 |
| qwen4-35b-radiance-iq4r | 8/13 | 11/16 | 25/27 | 15/16 | 4/15 | 12/18 |
| qwen4-35b-radiance-iq8r | 8/13 | 11/16 | 23/27 | 15/16 | 5/15 | 12/18 |
| qwen4-35b-strata | 9/13 | 8/16 | 25/27 | 15/16 | 5/15 | 11/18 |
| qwen4-35b-strata-rdna3-tp2 | 8/13 | 9/16 | 25/27 | 16/16 | 1/15 | 13/18 |
| hy4-flash-sq-64-strata | 6/13 | 15/16 | 21/27 | 12/16 | 6/15 | 11/18 |
| glm-5.3-flash-maya | 8/13 | 13/16 | 15/27 | 5/16 | 7/15 | 13/18 |
| inkling-2-mini-sq-20-strata-2gpu | 9/13 | 8/16 | 17/27 | 10/16 | 3/15 | 13/18 |

### Exact paired McNemar tests (Holm family: 45)

| A | B | Prefix N | A correct | B correct | A only | B only | Exact p | Holm p | Separated |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| qwen3.8-flash-next-iq3_xxs | qwen3.8-27b-sglang-dflash2 | 105 | 89 | 80 | 16 | 7 | 0.09314 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen3.8-27b-vllm | 105 | 89 | 77 | 18 | 6 | 0.022656 | 0.7703 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-radiance-iq4r | 105 | 89 | 75 | 16 | 2 | 0.0013123 | 0.055115 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-radiance-iq8r | 105 | 89 | 74 | 20 | 5 | 0.0040773 | 0.15902 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-strata | 105 | 89 | 73 | 23 | 7 | 0.0052229 | 0.19325 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-strata-rdna3-tp2 | 105 | 89 | 72 | 21 | 4 | 0.00091052 | 0.039152 | yes |
| qwen3.8-flash-next-iq3_xxs | hy4-flash-sq-64-strata | 105 | 89 | 71 | 25 | 7 | 0.0021024 | 0.084096 | no |
| qwen3.8-flash-next-iq3_xxs | glm-5.3-flash-maya | 105 | 89 | 61 | 36 | 8 | 2.5449e-05 | 0.0011197 | yes |
| qwen3.8-flash-next-iq3_xxs | inkling-2-mini-sq-20-strata-2gpu | 105 | 89 | 60 | 34 | 5 | 2.4299e-06 | 0.00010935 | yes |
| qwen3.8-27b-sglang-dflash2 | qwen3.8-27b-vllm | 105 | 80 | 77 | 8 | 5 | 0.58105 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-radiance-iq4r | 105 | 80 | 75 | 17 | 12 | 0.45826 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-radiance-iq8r | 105 | 80 | 74 | 19 | 13 | 0.37709 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-strata | 105 | 80 | 73 | 20 | 13 | 0.29621 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-strata-rdna3-tp2 | 105 | 80 | 72 | 19 | 11 | 0.20049 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | hy4-flash-sq-64-strata | 105 | 80 | 71 | 20 | 11 | 0.14961 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | glm-5.3-flash-maya | 105 | 80 | 61 | 30 | 11 | 0.004324 | 0.16431 | no |
| qwen3.8-27b-sglang-dflash2 | inkling-2-mini-sq-20-strata-2gpu | 105 | 80 | 60 | 29 | 9 | 0.0016581 | 0.06798 | no |
| qwen3.8-27b-vllm | qwen4-35b-radiance-iq4r | 105 | 77 | 75 | 14 | 12 | 0.84502 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-radiance-iq8r | 105 | 77 | 74 | 16 | 13 | 0.71107 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-strata | 105 | 77 | 73 | 15 | 11 | 0.5572 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-strata-rdna3-tp2 | 105 | 77 | 72 | 15 | 10 | 0.42436 | 1 | no |
| qwen3.8-27b-vllm | hy4-flash-sq-64-strata | 105 | 77 | 71 | 18 | 12 | 0.36159 | 1 | no |
| qwen3.8-27b-vllm | glm-5.3-flash-maya | 105 | 77 | 61 | 25 | 9 | 0.0090412 | 0.32548 | no |
| qwen3.8-27b-vllm | inkling-2-mini-sq-20-strata-2gpu | 105 | 77 | 60 | 30 | 13 | 0.013718 | 0.48014 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-radiance-iq8r | 105 | 75 | 74 | 7 | 6 | 1 | 1 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-strata | 105 | 75 | 73 | 13 | 11 | 0.83882 | 1 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-strata-rdna3-tp2 | 105 | 75 | 72 | 11 | 8 | 0.64761 | 1 | no |
| qwen4-35b-radiance-iq4r | hy4-flash-sq-64-strata | 105 | 75 | 71 | 15 | 11 | 0.5572 | 1 | no |
| qwen4-35b-radiance-iq4r | glm-5.3-flash-maya | 105 | 75 | 61 | 29 | 15 | 0.048767 | 1 | no |
| qwen4-35b-radiance-iq4r | inkling-2-mini-sq-20-strata-2gpu | 105 | 75 | 60 | 29 | 14 | 0.031539 | 1 | no |
| qwen4-35b-radiance-iq8r | qwen4-35b-strata | 105 | 74 | 73 | 11 | 10 | 1 | 1 | no |
| qwen4-35b-radiance-iq8r | qwen4-35b-strata-rdna3-tp2 | 105 | 74 | 72 | 11 | 9 | 0.8238 | 1 | no |
| qwen4-35b-radiance-iq8r | hy4-flash-sq-64-strata | 105 | 74 | 71 | 15 | 12 | 0.70111 | 1 | no |
| qwen4-35b-radiance-iq8r | glm-5.3-flash-maya | 105 | 74 | 61 | 27 | 14 | 0.059584 | 1 | no |
| qwen4-35b-radiance-iq8r | inkling-2-mini-sq-20-strata-2gpu | 105 | 74 | 60 | 27 | 13 | 0.038477 | 1 | no |
| qwen4-35b-strata | qwen4-35b-strata-rdna3-tp2 | 105 | 73 | 72 | 8 | 7 | 1 | 1 | no |
| qwen4-35b-strata | hy4-flash-sq-64-strata | 105 | 73 | 71 | 20 | 18 | 0.87141 | 1 | no |
| qwen4-35b-strata | glm-5.3-flash-maya | 105 | 73 | 61 | 27 | 15 | 0.08843 | 1 | no |
| qwen4-35b-strata | inkling-2-mini-sq-20-strata-2gpu | 105 | 73 | 60 | 29 | 16 | 0.072454 | 1 | no |
| qwen4-35b-strata-rdna3-tp2 | hy4-flash-sq-64-strata | 105 | 72 | 71 | 17 | 16 | 1 | 1 | no |
| qwen4-35b-strata-rdna3-tp2 | glm-5.3-flash-maya | 105 | 72 | 61 | 27 | 16 | 0.12629 | 1 | no |
| qwen4-35b-strata-rdna3-tp2 | inkling-2-mini-sq-20-strata-2gpu | 105 | 72 | 60 | 24 | 12 | 0.065245 | 1 | no |
| hy4-flash-sq-64-strata | glm-5.3-flash-maya | 105 | 71 | 61 | 24 | 14 | 0.14331 | 1 | no |
| hy4-flash-sq-64-strata | inkling-2-mini-sq-20-strata-2gpu | 105 | 71 | 60 | 26 | 15 | 0.11728 | 1 | no |
| glm-5.3-flash-maya | inkling-2-mini-sq-20-strata-2gpu | 105 | 61 | 60 | 23 | 22 | 1 | 1 | no |

## Extended ranking: first 120 items

### Complete routes (score order)

| Route | Group | Complete | Correct/scored | Scored/frozen | Score | Wilson 95% | Capped | Malformed | Not run | Ungraded | Used/budget (min) |
|---|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| qwen3.8-flash-next-iq3_xxs | A | yes | 100/120 | 120/120 | 83.3% | 75.7%–88.9% | 3 | 0 | 0 | 0 | 14.77/15 |
| qwen3.8-27b-sglang-dflash2 | A B | yes | 88/120 | 120/120 | 73.3% | 64.8%–80.4% | 10 | 0 | 0 | 0 | 14.84/15 |
| qwen3.8-27b-vllm | A B | yes | 86/120 | 120/120 | 71.7% | 63.0%–79.0% | 13 | 1 | 0 | 0 | 14.97/15 |
| qwen4-35b-radiance-iq4r | A B | yes | 86/120 | 120/120 | 71.7% | 63.0%–79.0% | 0 | 1 | 0 | 0 | 6.99/30 |
| qwen4-35b-radiance-iq8r | A B | yes | 84/120 | 120/120 | 70.0% | 61.3%–77.5% | 0 | 1 | 0 | 0 | 11.91/30 |
| qwen4-35b-strata | A B | yes | 84/120 | 120/120 | 70.0% | 61.3%–77.5% | 0 | 0 | 0 | 0 | 10.27/30 |
| qwen4-35b-strata-rdna3-tp2 | A B | yes | 83/120 | 120/120 | 69.2% | 60.4%–76.7% | 0 | 1 | 0 | 0 | 3.40/30 |
| hy4-flash-sq-64-strata | B | yes | 78/120 | 120/120 | 65.0% | 56.1%–72.9% | 0 | 4 | 0 | 0 | 16.43/30 |
| inkling-2-mini-sq-20-strata-2gpu | B | yes | 67/120 | 120/120 | 55.8% | 46.9%–64.4% | 3 | 12 | 0 | 0 | 13.94/15 |

### Incomplete routes (unranked)

None.

### Per category (correct/scored; frozen N in header)

| Route | code (N=13) | instruction (N=19) | knowledge (N=31) | math (N=19) | reasoning (N=18) | tools (N=20) |
|---|---:|---:|---:|---:|---:|---:|
| qwen3.8-flash-next-iq3_xxs | 8/13 | 16/19 | 27/31 | 19/19 | 13/18 | 17/20 |
| qwen3.8-27b-sglang-dflash2 | 6/13 | 17/19 | 21/31 | 18/19 | 9/18 | 17/20 |
| qwen3.8-27b-vllm | 7/13 | 16/19 | 23/31 | 18/19 | 8/18 | 14/20 |
| qwen4-35b-radiance-iq4r | 8/13 | 14/19 | 26/31 | 17/19 | 7/18 | 14/20 |
| qwen4-35b-radiance-iq8r | 8/13 | 12/19 | 25/31 | 17/19 | 8/18 | 14/20 |
| qwen4-35b-strata | 9/13 | 11/19 | 26/31 | 18/19 | 8/18 | 12/20 |
| qwen4-35b-strata-rdna3-tp2 | 8/13 | 11/19 | 27/31 | 19/19 | 4/18 | 14/20 |
| hy4-flash-sq-64-strata | 6/13 | 17/19 | 22/31 | 13/19 | 8/18 | 12/20 |
| inkling-2-mini-sq-20-strata-2gpu | 9/13 | 10/19 | 17/31 | 12/19 | 5/18 | 14/20 |

### Exact paired McNemar tests (Holm family: 36)

| A | B | Prefix N | A correct | B correct | A only | B only | Exact p | Holm p | Separated |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| qwen3.8-flash-next-iq3_xxs | qwen3.8-27b-sglang-dflash2 | 120 | 100 | 88 | 19 | 7 | 0.028959 | 0.66606 | no |
| qwen3.8-flash-next-iq3_xxs | qwen3.8-27b-vllm | 120 | 100 | 86 | 21 | 7 | 0.012541 | 0.33861 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-radiance-iq4r | 120 | 100 | 86 | 17 | 3 | 0.0025768 | 0.082458 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-radiance-iq8r | 120 | 100 | 84 | 23 | 7 | 0.0052229 | 0.16191 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-strata | 120 | 100 | 84 | 24 | 8 | 0.0070004 | 0.21001 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-strata-rdna3-tp2 | 120 | 100 | 83 | 23 | 6 | 0.0023157 | 0.076418 | no |
| qwen3.8-flash-next-iq3_xxs | hy4-flash-sq-64-strata | 120 | 100 | 78 | 29 | 7 | 0.00031255 | 0.010939 | yes |
| qwen3.8-flash-next-iq3_xxs | inkling-2-mini-sq-20-strata-2gpu | 120 | 100 | 67 | 39 | 6 | 5.4178e-07 | 1.9504e-05 | yes |
| qwen3.8-27b-sglang-dflash2 | qwen3.8-27b-vllm | 120 | 88 | 86 | 9 | 7 | 0.80362 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-radiance-iq4r | 120 | 88 | 86 | 17 | 15 | 0.86005 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-radiance-iq8r | 120 | 88 | 84 | 21 | 17 | 0.6271 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-strata | 120 | 88 | 84 | 21 | 17 | 0.6271 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-strata-rdna3-tp2 | 120 | 88 | 83 | 20 | 15 | 0.49956 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | hy4-flash-sq-64-strata | 120 | 88 | 78 | 23 | 13 | 0.1325 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | inkling-2-mini-sq-20-strata-2gpu | 120 | 88 | 67 | 32 | 11 | 0.001914 | 0.065075 | no |
| qwen3.8-27b-vllm | qwen4-35b-radiance-iq4r | 120 | 86 | 86 | 16 | 16 | 1 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-radiance-iq8r | 120 | 86 | 84 | 19 | 17 | 0.86794 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-strata | 120 | 86 | 84 | 17 | 15 | 0.86005 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-strata-rdna3-tp2 | 120 | 86 | 83 | 16 | 13 | 0.71107 | 1 | no |
| qwen3.8-27b-vllm | hy4-flash-sq-64-strata | 120 | 86 | 78 | 23 | 15 | 0.25588 | 1 | no |
| qwen3.8-27b-vllm | inkling-2-mini-sq-20-strata-2gpu | 120 | 86 | 67 | 33 | 14 | 0.0079427 | 0.23034 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-radiance-iq8r | 120 | 86 | 84 | 10 | 8 | 0.81453 | 1 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-strata | 120 | 86 | 84 | 14 | 12 | 0.84502 | 1 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-strata-rdna3-tp2 | 120 | 86 | 83 | 13 | 10 | 0.67764 | 1 | no |
| qwen4-35b-radiance-iq4r | hy4-flash-sq-64-strata | 120 | 86 | 78 | 19 | 11 | 0.20049 | 1 | no |
| qwen4-35b-radiance-iq4r | inkling-2-mini-sq-20-strata-2gpu | 120 | 86 | 67 | 34 | 15 | 0.0093992 | 0.26318 | no |
| qwen4-35b-radiance-iq8r | qwen4-35b-strata | 120 | 84 | 84 | 13 | 13 | 1 | 1 | no |
| qwen4-35b-radiance-iq8r | qwen4-35b-strata-rdna3-tp2 | 120 | 84 | 83 | 13 | 12 | 1 | 1 | no |
| qwen4-35b-radiance-iq8r | hy4-flash-sq-64-strata | 120 | 84 | 78 | 20 | 14 | 0.39153 | 1 | no |
| qwen4-35b-radiance-iq8r | inkling-2-mini-sq-20-strata-2gpu | 120 | 84 | 67 | 31 | 14 | 0.016094 | 0.41845 | no |
| qwen4-35b-strata | qwen4-35b-strata-rdna3-tp2 | 120 | 84 | 83 | 10 | 9 | 1 | 1 | no |
| qwen4-35b-strata | hy4-flash-sq-64-strata | 120 | 84 | 78 | 24 | 18 | 0.4408 | 1 | no |
| qwen4-35b-strata | inkling-2-mini-sq-20-strata-2gpu | 120 | 84 | 67 | 34 | 17 | 0.024093 | 0.57823 | no |
| qwen4-35b-strata-rdna3-tp2 | hy4-flash-sq-64-strata | 120 | 83 | 78 | 23 | 18 | 0.53271 | 1 | no |
| qwen4-35b-strata-rdna3-tp2 | inkling-2-mini-sq-20-strata-2gpu | 120 | 83 | 67 | 28 | 12 | 0.016589 | 0.41845 | no |
| hy4-flash-sq-64-strata | inkling-2-mini-sq-20-strata-2gpu | 120 | 78 | 67 | 30 | 19 | 0.15241 | 1 | no |

## Extended ranking: first 135 items

### Complete routes (score order)

| Route | Group | Complete | Correct/scored | Scored/frozen | Score | Wilson 95% | Capped | Malformed | Not run | Ungraded | Used/budget (min) |
|---|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| qwen3.8-flash-next-iq3_xxs | A | yes | 107/135 | 135/135 | 79.3% | 71.7%–85.2% | 8 | 0 | 0 | 0 | 14.77/15 |
| qwen4-35b-radiance-iq8r | A B | yes | 95/135 | 135/135 | 70.4% | 62.2%–77.4% | 0 | 1 | 0 | 0 | 11.91/30 |
| qwen4-35b-radiance-iq4r | A B | yes | 94/135 | 135/135 | 69.6% | 61.4%–76.8% | 2 | 1 | 0 | 0 | 6.99/30 |
| qwen4-35b-strata | A B | yes | 93/135 | 135/135 | 68.9% | 60.6%–76.1% | 0 | 1 | 0 | 0 | 10.27/30 |
| qwen4-35b-strata-rdna3-tp2 | A B | yes | 90/135 | 135/135 | 66.7% | 58.4%–74.1% | 0 | 2 | 0 | 0 | 3.40/30 |
| hy4-flash-sq-64-strata | A B | yes | 88/135 | 135/135 | 65.2% | 56.8%–72.7% | 0 | 6 | 0 | 0 | 16.43/30 |
| inkling-2-mini-sq-20-strata-2gpu | B | yes | 73/135 | 135/135 | 54.1% | 45.7%–62.3% | 5 | 15 | 0 | 0 | 13.94/15 |

### Incomplete routes (unranked)

None.

### Per category (correct/scored; frozen N in header)

| Route | code (N=13) | instruction (N=21) | knowledge (N=37) | math (N=23) | reasoning (N=21) | tools (N=20) |
|---|---:|---:|---:|---:|---:|---:|
| qwen3.8-flash-next-iq3_xxs | 8/13 | 17/21 | 28/37 | 23/23 | 14/21 | 17/20 |
| qwen4-35b-radiance-iq8r | 8/13 | 14/21 | 29/37 | 21/23 | 9/21 | 14/20 |
| qwen4-35b-radiance-iq4r | 8/13 | 14/21 | 29/37 | 20/23 | 9/21 | 14/20 |
| qwen4-35b-strata | 9/13 | 11/21 | 30/37 | 22/23 | 9/21 | 12/20 |
| qwen4-35b-strata-rdna3-tp2 | 8/13 | 11/21 | 29/37 | 22/23 | 6/21 | 14/20 |
| hy4-flash-sq-64-strata | 6/13 | 18/21 | 27/37 | 15/23 | 10/21 | 12/20 |
| inkling-2-mini-sq-20-strata-2gpu | 9/13 | 10/21 | 20/37 | 13/23 | 7/21 | 14/20 |

### Exact paired McNemar tests (Holm family: 21)

| A | B | Prefix N | A correct | B correct | A only | B only | Exact p | Holm p | Separated |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-radiance-iq8r | 135 | 107 | 95 | 23 | 11 | 0.057613 | 0.69135 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-radiance-iq4r | 135 | 107 | 94 | 19 | 6 | 0.014633 | 0.20577 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-strata | 135 | 107 | 93 | 26 | 12 | 0.033552 | 0.43618 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-strata-rdna3-tp2 | 135 | 107 | 90 | 25 | 8 | 0.0045514 | 0.086476 | no |
| qwen3.8-flash-next-iq3_xxs | hy4-flash-sq-64-strata | 135 | 107 | 88 | 31 | 12 | 0.0054016 | 0.091827 | no |
| qwen3.8-flash-next-iq3_xxs | inkling-2-mini-sq-20-strata-2gpu | 135 | 107 | 73 | 43 | 9 | 2.0378e-06 | 4.2793e-05 | yes |
| qwen4-35b-radiance-iq8r | qwen4-35b-radiance-iq4r | 135 | 95 | 94 | 13 | 12 | 1 | 1 | no |
| qwen4-35b-radiance-iq8r | qwen4-35b-strata | 135 | 95 | 93 | 17 | 15 | 0.86005 | 1 | no |
| qwen4-35b-radiance-iq8r | qwen4-35b-strata-rdna3-tp2 | 135 | 95 | 90 | 18 | 13 | 0.47313 | 1 | no |
| qwen4-35b-radiance-iq8r | hy4-flash-sq-64-strata | 135 | 95 | 88 | 23 | 16 | 0.33678 | 1 | no |
| qwen4-35b-radiance-iq8r | inkling-2-mini-sq-20-strata-2gpu | 135 | 95 | 73 | 38 | 16 | 0.0038383 | 0.076765 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-strata | 135 | 94 | 93 | 15 | 14 | 1 | 1 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-strata-rdna3-tp2 | 135 | 94 | 90 | 14 | 10 | 0.54126 | 1 | no |
| qwen4-35b-radiance-iq4r | hy4-flash-sq-64-strata | 135 | 94 | 88 | 21 | 15 | 0.40503 | 1 | no |
| qwen4-35b-radiance-iq4r | inkling-2-mini-sq-20-strata-2gpu | 135 | 94 | 73 | 36 | 15 | 0.0046013 | 0.086476 | no |
| qwen4-35b-strata | qwen4-35b-strata-rdna3-tp2 | 135 | 93 | 90 | 13 | 10 | 0.67764 | 1 | no |
| qwen4-35b-strata | hy4-flash-sq-64-strata | 135 | 93 | 88 | 26 | 21 | 0.56006 | 1 | no |
| qwen4-35b-strata | inkling-2-mini-sq-20-strata-2gpu | 135 | 93 | 73 | 38 | 18 | 0.010455 | 0.16728 | no |
| qwen4-35b-strata-rdna3-tp2 | hy4-flash-sq-64-strata | 135 | 90 | 88 | 25 | 23 | 0.88543 | 1 | no |
| qwen4-35b-strata-rdna3-tp2 | inkling-2-mini-sq-20-strata-2gpu | 135 | 90 | 73 | 30 | 13 | 0.013718 | 0.20577 | no |
| hy4-flash-sq-64-strata | inkling-2-mini-sq-20-strata-2gpu | 135 | 88 | 73 | 35 | 20 | 0.058064 | 0.69135 | no |

## Extended ranking: first 144 items

### Complete routes (score order)

| Route | Group | Complete | Correct/scored | Scored/frozen | Score | Wilson 95% | Capped | Malformed | Not run | Ungraded | Used/budget (min) |
|---|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| qwen4-35b-radiance-iq4r | A | yes | 100/144 | 144/144 | 69.4% | 61.5%–76.4% | 2 | 1 | 0 | 0 | 6.99/30 |
| qwen4-35b-radiance-iq8r | A | yes | 100/144 | 144/144 | 69.4% | 61.5%–76.4% | 1 | 1 | 0 | 0 | 11.91/30 |
| qwen4-35b-strata | A | yes | 99/144 | 144/144 | 68.8% | 60.8%–75.8% | 1 | 2 | 0 | 0 | 10.27/30 |
| qwen4-35b-strata-rdna3-tp2 | A | yes | 95/144 | 144/144 | 66.0% | 57.9%–73.2% | 0 | 2 | 0 | 0 | 3.40/30 |
| hy4-flash-sq-64-strata | A B | yes | 91/144 | 144/144 | 63.2% | 55.1%–70.6% | 0 | 9 | 0 | 0 | 16.43/30 |
| inkling-2-mini-sq-20-strata-2gpu | B | yes | 73/144 | 144/144 | 50.7% | 42.6%–58.7% | 6 | 20 | 0 | 0 | 13.94/15 |

### Incomplete routes (unranked)

None.

### Per category (correct/scored; frozen N in header)

| Route | code (N=13) | instruction (N=21) | knowledge (N=38) | math (N=31) | reasoning (N=21) | tools (N=20) |
|---|---:|---:|---:|---:|---:|---:|
| qwen4-35b-radiance-iq4r | 8/13 | 14/21 | 30/38 | 25/31 | 9/21 | 14/20 |
| qwen4-35b-radiance-iq8r | 8/13 | 14/21 | 29/38 | 26/31 | 9/21 | 14/20 |
| qwen4-35b-strata | 9/13 | 11/21 | 31/38 | 27/31 | 9/21 | 12/20 |
| qwen4-35b-strata-rdna3-tp2 | 8/13 | 11/21 | 30/38 | 26/31 | 6/21 | 14/20 |
| hy4-flash-sq-64-strata | 6/13 | 18/21 | 28/38 | 17/31 | 10/21 | 12/20 |
| inkling-2-mini-sq-20-strata-2gpu | 9/13 | 10/21 | 20/38 | 13/31 | 7/21 | 14/20 |

### Exact paired McNemar tests (Holm family: 15)

| A | B | Prefix N | A correct | B correct | A only | B only | Exact p | Holm p | Separated |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| qwen4-35b-radiance-iq4r | qwen4-35b-radiance-iq8r | 144 | 100 | 100 | 14 | 14 | 1 | 1 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-strata | 144 | 100 | 99 | 16 | 15 | 1 | 1 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-strata-rdna3-tp2 | 144 | 100 | 95 | 16 | 11 | 0.44207 | 1 | no |
| qwen4-35b-radiance-iq4r | hy4-flash-sq-64-strata | 144 | 100 | 91 | 24 | 15 | 0.19959 | 1 | no |
| qwen4-35b-radiance-iq4r | inkling-2-mini-sq-20-strata-2gpu | 144 | 100 | 73 | 42 | 15 | 0.00046001 | 0.0069001 | yes |
| qwen4-35b-radiance-iq8r | qwen4-35b-strata | 144 | 100 | 99 | 17 | 16 | 1 | 1 | no |
| qwen4-35b-radiance-iq8r | qwen4-35b-strata-rdna3-tp2 | 144 | 100 | 95 | 19 | 14 | 0.48685 | 1 | no |
| qwen4-35b-radiance-iq8r | hy4-flash-sq-64-strata | 144 | 100 | 91 | 26 | 17 | 0.22205 | 1 | no |
| qwen4-35b-radiance-iq8r | inkling-2-mini-sq-20-strata-2gpu | 144 | 100 | 73 | 43 | 16 | 0.00058436 | 0.0081811 | yes |
| qwen4-35b-strata | qwen4-35b-strata-rdna3-tp2 | 144 | 99 | 95 | 14 | 10 | 0.54126 | 1 | no |
| qwen4-35b-strata | hy4-flash-sq-64-strata | 144 | 99 | 91 | 29 | 21 | 0.32224 | 1 | no |
| qwen4-35b-strata | inkling-2-mini-sq-20-strata-2gpu | 144 | 99 | 73 | 44 | 18 | 0.001299 | 0.016887 | yes |
| qwen4-35b-strata-rdna3-tp2 | hy4-flash-sq-64-strata | 144 | 95 | 91 | 27 | 23 | 0.67181 | 1 | no |
| qwen4-35b-strata-rdna3-tp2 | inkling-2-mini-sq-20-strata-2gpu | 144 | 95 | 73 | 35 | 13 | 0.0020881 | 0.025057 | yes |
| hy4-flash-sq-64-strata | inkling-2-mini-sq-20-strata-2gpu | 144 | 91 | 73 | 38 | 20 | 0.024746 | 0.27221 | no |

## Whole-run coverage (not a ranking)

| Route | Core complete | Full complete | Answered prefix | Scored prefix | Correct/scored | Capped | Malformed | Not run | Ungraded |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | yes | no | 51 | 51 | 40/51 | 0 | 0 | 93 | 0 |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | yes | no | 50 | 50 | 37/50 | 0 | 1 | 94 | 0 |
| glm-5.3-flash-maya | yes | no | 111 | 111 | 65/111 | 0 | 0 | 33 | 0 |
| hy4-flash-sq-64-strata | yes | yes | 144 | 144 | 91/144 | 0 | 9 | 0 | 0 |
| inkling-2-mini-sq-20-strata-2gpu | yes | yes | 144 | 144 | 73/144 | 6 | 20 | 0 | 0 |
| qwen3.8-27b-sglang-dflash2 | yes | no | 134 | 134 | 95/134 | 16 | 0 | 10 | 0 |
| qwen3.8-27b-vllm | yes | no | 123 | 123 | 88/123 | 14 | 1 | 21 | 0 |
| qwen3.8-flash-next-iq3_xxs | yes | no | 137 | 137 | 108/137 | 9 | 0 | 7 | 0 |
| qwen4-35b-radiance-iq4r | yes | yes | 144 | 144 | 100/144 | 2 | 1 | 0 | 0 |
| qwen4-35b-radiance-iq8r | yes | yes | 144 | 144 | 100/144 | 1 | 1 | 0 | 0 |
| qwen4-35b-strata | yes | yes | 144 | 144 | 99/144 | 1 | 2 | 0 | 0 |
| qwen4-35b-strata-rdna3-tp2 | yes | yes | 144 | 144 | 95/144 | 0 | 2 | 0 | 0 |

## Longest shared checkpoint per core-eligible pair (Holm family: 66)

Prefix lengths can differ between rows. These comparisons do not define a fleet ranking.

| A | B | Prefix N | A correct | B correct | A only | B only | Exact p | Holm p | Separated |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | deepseek-v4.1-flash-1017-strata-unsloth-q1 | 45 | 35 | 33 | 3 | 1 | 0.625 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | glm-5.3-flash-maya | 45 | 35 | 22 | 14 | 1 | 0.00097656 | 0.060547 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | hy4-flash-sq-64-strata | 45 | 35 | 28 | 9 | 2 | 0.06543 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | inkling-2-mini-sq-20-strata-2gpu | 45 | 35 | 23 | 13 | 1 | 0.0018311 | 0.10986 | no |
| qwen3.8-27b-sglang-dflash2 | deepseek-v4.1-flash-1017-maya-unsloth-q1 | 45 | 36 | 35 | 4 | 3 | 1 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | qwen3.8-27b-vllm | 45 | 35 | 34 | 4 | 3 | 1 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | deepseek-v4.1-flash-1017-maya-unsloth-q1 | 45 | 37 | 35 | 4 | 2 | 0.6875 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | qwen4-35b-radiance-iq4r | 45 | 35 | 32 | 5 | 2 | 0.45312 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | qwen4-35b-radiance-iq8r | 45 | 35 | 32 | 5 | 2 | 0.45312 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | qwen4-35b-strata | 45 | 35 | 31 | 6 | 2 | 0.28906 | 1 | no |
| deepseek-v4.1-flash-1017-maya-unsloth-q1 | qwen4-35b-strata-rdna3-tp2 | 45 | 35 | 31 | 5 | 1 | 0.21875 | 1 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | glm-5.3-flash-maya | 45 | 33 | 22 | 14 | 3 | 0.012726 | 0.65213 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | hy4-flash-sq-64-strata | 45 | 33 | 28 | 9 | 4 | 0.26685 | 1 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | inkling-2-mini-sq-20-strata-2gpu | 45 | 33 | 23 | 12 | 2 | 0.012939 | 0.65213 | no |
| qwen3.8-27b-sglang-dflash2 | deepseek-v4.1-flash-1017-strata-unsloth-q1 | 45 | 36 | 33 | 6 | 3 | 0.50781 | 1 | no |
| qwen3.8-27b-vllm | deepseek-v4.1-flash-1017-strata-unsloth-q1 | 45 | 34 | 33 | 6 | 5 | 1 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | deepseek-v4.1-flash-1017-strata-unsloth-q1 | 45 | 37 | 33 | 7 | 3 | 0.34375 | 1 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | qwen4-35b-radiance-iq4r | 45 | 33 | 32 | 4 | 3 | 1 | 1 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | qwen4-35b-radiance-iq8r | 45 | 33 | 32 | 5 | 4 | 1 | 1 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | qwen4-35b-strata | 45 | 33 | 31 | 4 | 2 | 0.6875 | 1 | no |
| deepseek-v4.1-flash-1017-strata-unsloth-q1 | qwen4-35b-strata-rdna3-tp2 | 45 | 33 | 31 | 4 | 2 | 0.6875 | 1 | no |
| hy4-flash-sq-64-strata | glm-5.3-flash-maya | 105 | 71 | 61 | 24 | 14 | 0.14331 | 1 | no |
| glm-5.3-flash-maya | inkling-2-mini-sq-20-strata-2gpu | 105 | 61 | 60 | 23 | 22 | 1 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | glm-5.3-flash-maya | 105 | 80 | 61 | 30 | 11 | 0.004324 | 0.24647 | no |
| qwen3.8-27b-vllm | glm-5.3-flash-maya | 105 | 77 | 61 | 25 | 9 | 0.0090412 | 0.47918 | no |
| qwen3.8-flash-next-iq3_xxs | glm-5.3-flash-maya | 105 | 89 | 61 | 36 | 8 | 2.5449e-05 | 0.0016542 | yes |
| qwen4-35b-radiance-iq4r | glm-5.3-flash-maya | 105 | 75 | 61 | 29 | 15 | 0.048767 | 1 | no |
| qwen4-35b-radiance-iq8r | glm-5.3-flash-maya | 105 | 74 | 61 | 27 | 14 | 0.059584 | 1 | no |
| qwen4-35b-strata | glm-5.3-flash-maya | 105 | 73 | 61 | 27 | 15 | 0.08843 | 1 | no |
| qwen4-35b-strata-rdna3-tp2 | glm-5.3-flash-maya | 105 | 72 | 61 | 27 | 16 | 0.12629 | 1 | no |
| hy4-flash-sq-64-strata | inkling-2-mini-sq-20-strata-2gpu | 144 | 91 | 73 | 38 | 20 | 0.024746 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | hy4-flash-sq-64-strata | 120 | 88 | 78 | 23 | 13 | 0.1325 | 1 | no |
| qwen3.8-27b-vllm | hy4-flash-sq-64-strata | 120 | 86 | 78 | 23 | 15 | 0.25588 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | hy4-flash-sq-64-strata | 135 | 107 | 88 | 31 | 12 | 0.0054016 | 0.29709 | no |
| qwen4-35b-radiance-iq4r | hy4-flash-sq-64-strata | 144 | 100 | 91 | 24 | 15 | 0.19959 | 1 | no |
| qwen4-35b-radiance-iq8r | hy4-flash-sq-64-strata | 144 | 100 | 91 | 26 | 17 | 0.22205 | 1 | no |
| qwen4-35b-strata | hy4-flash-sq-64-strata | 144 | 99 | 91 | 29 | 21 | 0.32224 | 1 | no |
| qwen4-35b-strata-rdna3-tp2 | hy4-flash-sq-64-strata | 144 | 95 | 91 | 27 | 23 | 0.67181 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | inkling-2-mini-sq-20-strata-2gpu | 120 | 88 | 67 | 32 | 11 | 0.001914 | 0.11292 | no |
| qwen3.8-27b-vllm | inkling-2-mini-sq-20-strata-2gpu | 120 | 86 | 67 | 33 | 14 | 0.0079427 | 0.42891 | no |
| qwen3.8-flash-next-iq3_xxs | inkling-2-mini-sq-20-strata-2gpu | 135 | 107 | 73 | 43 | 9 | 2.0378e-06 | 0.00013449 | yes |
| qwen4-35b-radiance-iq4r | inkling-2-mini-sq-20-strata-2gpu | 144 | 100 | 73 | 42 | 15 | 0.00046001 | 0.02944 | yes |
| qwen4-35b-radiance-iq8r | inkling-2-mini-sq-20-strata-2gpu | 144 | 100 | 73 | 43 | 16 | 0.00058436 | 0.036815 | yes |
| qwen4-35b-strata | inkling-2-mini-sq-20-strata-2gpu | 144 | 99 | 73 | 44 | 18 | 0.001299 | 0.079239 | no |
| qwen4-35b-strata-rdna3-tp2 | inkling-2-mini-sq-20-strata-2gpu | 144 | 95 | 73 | 35 | 13 | 0.0020881 | 0.12111 | no |
| qwen3.8-27b-sglang-dflash2 | qwen3.8-27b-vllm | 120 | 88 | 86 | 9 | 7 | 0.80362 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen3.8-27b-sglang-dflash2 | 120 | 100 | 88 | 19 | 7 | 0.028959 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-radiance-iq4r | 120 | 88 | 86 | 17 | 15 | 0.86005 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-radiance-iq8r | 120 | 88 | 84 | 21 | 17 | 0.6271 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-strata | 120 | 88 | 84 | 21 | 17 | 0.6271 | 1 | no |
| qwen3.8-27b-sglang-dflash2 | qwen4-35b-strata-rdna3-tp2 | 120 | 88 | 83 | 20 | 15 | 0.49956 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen3.8-27b-vllm | 120 | 100 | 86 | 21 | 7 | 0.012541 | 0.65213 | no |
| qwen3.8-27b-vllm | qwen4-35b-radiance-iq4r | 120 | 86 | 86 | 16 | 16 | 1 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-radiance-iq8r | 120 | 86 | 84 | 19 | 17 | 0.86794 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-strata | 120 | 86 | 84 | 17 | 15 | 0.86005 | 1 | no |
| qwen3.8-27b-vllm | qwen4-35b-strata-rdna3-tp2 | 120 | 86 | 83 | 16 | 13 | 0.71107 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-radiance-iq4r | 135 | 107 | 94 | 19 | 6 | 0.014633 | 0.71703 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-radiance-iq8r | 135 | 107 | 95 | 23 | 11 | 0.057613 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-strata | 135 | 107 | 93 | 26 | 12 | 0.033552 | 1 | no |
| qwen3.8-flash-next-iq3_xxs | qwen4-35b-strata-rdna3-tp2 | 135 | 107 | 90 | 25 | 8 | 0.0045514 | 0.25488 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-radiance-iq8r | 144 | 100 | 100 | 14 | 14 | 1 | 1 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-strata | 144 | 100 | 99 | 16 | 15 | 1 | 1 | no |
| qwen4-35b-radiance-iq4r | qwen4-35b-strata-rdna3-tp2 | 144 | 100 | 95 | 16 | 11 | 0.44207 | 1 | no |
| qwen4-35b-radiance-iq8r | qwen4-35b-strata | 144 | 100 | 99 | 17 | 16 | 1 | 1 | no |
| qwen4-35b-radiance-iq8r | qwen4-35b-strata-rdna3-tp2 | 144 | 100 | 95 | 19 | 14 | 0.48685 | 1 | no |
| qwen4-35b-strata | qwen4-35b-strata-rdna3-tp2 | 144 | 99 | 95 | 14 | 10 | 0.54126 | 1 | no |
