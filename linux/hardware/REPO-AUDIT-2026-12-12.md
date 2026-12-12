# AMD repository audit — December 12, 2026

## Changes

- Corrected the [handoff](../network/LINUX-LLM-RUNTIME-HANDOFF.md) against pinned runtime locations. Kept stage and rollback references distinct from active paths. No model, runtime, seal, service or weight changed.
- Repaired two truncated JSON strings in the public graphics manifest and one in the public November 7 short-tool results. Only sanitized path delimiters changed. The recorded measurements are unchanged.
- Fixed five broken public links. In the private research snapshot, retained eleven references to excluded raw logs as filenames instead of broken links. The independent public website generator now resolves its own output directory.
- Clarified the owner-request requirement for quality tests, the placement check’s 90% cutoff and the two Qwen4 storage locations. Added Git exclusions for Radiance containers and partial copies.
- Repaired a failing offline admission test. It now selects the enabled DeepSeek Q1 sibling and mocks the guard used by the router. It still requires rejection before the current Strata worker can be stopped.

## Verification

| Check | Result |
|---|---|
| Private hardware unit tests | 736 discovered, 734 passed, 2 skipped |
| Private DSH unit tests | 76 passed |
| Selected public tests | 54 passed across admission, hub, idle, Radiance and DSH configuration |
| Tracked files in both repositories | Python compilation, JSON parsing and Bash syntax checks passed. Checked relative inline Markdown file targets, excluding anchors and external URLs. |
| Git and publication | Connectivity checks passed. Reviewed the public change set against the project privacy filter. Website summary matches both generators. |
| AMD server | Runtime pin and local catalog checks passed. Server-side authenticated loopback, LAN and Tailscale checks each reported 11 models with matching contexts. Missing and incorrect credentials were rejected. |

The cross-server comparison found one remaining difference in `benchmarks/shared/models.json`. AMD lists its two production Radiance routes under `extra`. The NVIDIA checkout was read-only. No inference, GPU benchmark, weight cleanup or external LAN client test was performed.
