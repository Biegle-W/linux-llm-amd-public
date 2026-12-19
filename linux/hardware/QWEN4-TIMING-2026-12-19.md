# Qwen4 hub timing artifact

December 19, 2026 · Analysis of saved evidence and a test-harness fix. No route, engine or setting changed, and no GPU work ran.

## Finding

The December 19 engine check reported 230.8 tok/s client decode for `qwen4-35b-strata` in the isolated check and 49.6 tok/s through the hub. The engine was not slower. Its own log for the hub run shows "40 generated in 274 ms (146.2 tok/s)" against "39 generated in 282 ms (138.3 tok/s)" isolated, with the same arguments and request settings.

The time went into the validation proxy itself. For every meaningful streamed delta it stamped the time, then wrote a progress record with two `fsync` calls before forwarding the chunk and reading the next one. Client decode is (output tokens − 1) divided by the time from the first to the last meaningful delta, so a slow system drive was counted as decode time.

## Evidence

The proxy performs three of the same writes before each request is dispatched, with no network involved. That window took 0.018–0.022 s in 24 of 27 saved validation runs from December 14 to 19, and was slow in exactly the runs that measured badly:

| Run | Pre-dispatch writes (s) | Chunks | First-to-last delta (s) | Client decode tok/s |
|---|---:|---:|---:|---:|
| Qwen4 hub, Dec 19 | 0.115 | 22 | 0.83 | 49.6 |
| Flash-Next hub, Dec 17 | 0.079 | 21 | 0.60 | 67.7 |
| GLM hub, Dec 17 | 0.100 | 20 | 1.68 | 14.0 |
| Qwen4 hub, Dec 14–17 | 0.019–0.021 | 21–22 | 0.16–0.18 | 216.4–254.9 |
| Qwen4 isolated, Dec 14–19 | 0.019–0.021 | 21–22 | 0.17–0.19 | 219.9–246.7 |

At about 30 ms per write instead of about 6 ms, the per-chunk cost predicts the extra delivery time in the two affected tool checks closely: 0.66 s predicted against 0.64 s measured, and 0.93 s against 1.0 s. The cause of the slow drive at those moments is not established. The December 17 runs came minutes after runtime copies of about 580 MB were written to the same drive; the December 19 copy was 82 MB.

Ruled out from code and logs: the hub and Strata relays do not pace, buffer or rewrite the stream; engine arguments and request settings matched; network buffering and the router's safety samplers cannot produce delays of this length. The hub reaches Strata routes through `dsh/strata-router.py` on port 30020, which then relays to the engine's control server on 30021.

## Changes

- The private validation harness now hands decode progress to a small background writer, which keeps only the newest record and writes it with the same `durable()` call on its own thread. The watchdog still sees fresh progress; the timed loop no longer waits on disk. The first-delta result save inside the loop was dropped; the result is still saved when each request completes.
- The published `qwen4-35b-strata` speeds now use the December 17 hub check: 5,726 input and 39 output tokens, 4,214.6 tok/s prompt, 1.36 s first token, 216.4 tok/s decode. The December 19 run remains in its [engine report](ENGINE-UPDATE-2026-12-19.md) as measured.
- The December 17 Flash-Next and GLM readings were already superseded by later checks.
