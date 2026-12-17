# AMD runtime guard audit · December 17, 2026

The hub checks GPU reservations before asking an existing Maya, Strata or Radiance router to switch models. Internal workers check again before handover and spawn. Only an explicitly matching task owner may use an existing reservation there. An unreadable reservation blocks admission. Loopback health and unload requests bypass environment proxies.

Comfy Desktop may refocus a running instance when the executable and parent match its reservation. A new instance claims the GPUs before running the two-card Torch probe. Both launchers reject unexpected hub unload errors and clean up a failed write to their own reservation.

Updater safety checks remain active with optimized Python. The supervisor and watchdog persist fault holds with file and directory synchronization. A missing boot ID becomes `unknown`. Stage names accept a single restricted filename and Strata build paths are shell quoted.

Radiance verifies the executable, RDNA3 plugin and kernel bundle. Its minimum lockable memory is 12 GiB, and its readiness deadline matches the 900-second load timeout. Worker configuration writes are atomic. The pin checker detects scratch paths from other checkouts and skips historical evidence fields. It refuses to relocate ambiguous paths. SGLang omits disabled profiles.

## Verification

Run `python3 -B -O -m unittest discover -s hardware -p test_guard_audit.py` for the guard regressions. The full offline run covers hardware, DSH and its separate worker suite, shared routing, the benchmark contract and rank scorer, graphics runtime selection and projected loading. Run graphics CPU tests directly with `python3 -B graphics/test_runtime_selection.py` and `python3 -B graphics/test-h3-projected-loader.py` to avoid importing the live ComfyUI package. No GPU inference, quality runs or benchmarks are needed for these checks.

All nine sealed profiles passed admission, including disabled rollback entries. No seals or weights changed. Strata qualification links point to the [December 17 checks](ENGINE-UPDATE-2026-12-17.md). The [storage inventory](MODEL-STORAGE-INVENTORY.md) separates active DeepSeek 1214 from retained 1017 weights. The [Radiance gather fix](RADIANCE-GATHER-2026-12-17.md) remains in production.

The AMD checkout ran 1,029 unit tests with five skips. The public mirror ran 1,026 with five skips because the three private benchmark contract tests are absent. Both graphics CPU scripts passed directly. The private context tools, AMD shared catalog, runtime pin and generated website checks passed. After the idle hub restarted, its health endpoint reported no loaded model and its catalog returned ten routes.
