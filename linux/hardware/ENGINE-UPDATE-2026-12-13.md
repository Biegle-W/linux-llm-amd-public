# AMD engine update · Maya and llama.cpp on December 13, 2026

[Maya 1.2.16](https://github.com/mw00/project-maya/commit/58ad9406b09306780e809c23f8ec70463f398b73) replaced 1.2.14. The isolated gfx1100 build took 212 seconds and excluded the unused Maya Qwen4 engine. The two active profiles retained their weights, context and runtime settings. All 34 required parity checks passed across two RX 7900 XTX cards. The known optional `hip_prefill_fused_parity` test failed on both cards. GLM keeps `MAYA_GLM_PREFILL_FUSED=0`.

Both routes passed one guarded DSH read-tool round trip, exact follow-up and owned unload. The guard recorded 0 bytes of spill and no remaining KFD clients. The shared client clock excludes load. Earlier Maya records used a different timing method. These short calls do not establish a sustained speed change. Quality rankings were not rerun.

| API ID | Load s | Prompt | Cached | First token s | Prompt / TTFT tok/s | Output | Client decode tok/s | Follow-up TTFT s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `deepseek-v4.1-flash-maya` | 66.98 | 5,720 | 0 | 69.90 | 81.8 | 60 | 6.4 | 5.62 |
| `glm-5.3-flash-maya` | 120.07 | 5,438 | 0 | 23.04 | 236.0 | 23 | 13.2 | 3.81 |

[llama.cpp 261cd49cda06](https://github.com/ggml-org/llama.cpp/commit/261cd49cda06bcecb74380acc9c6565a22fd0a79) replaced 767a4df74d7c. The isolated HIP build and server version check passed. All llama.cpp routes remain disabled, so there was no inference test. The previous builds remain available for rollback.
