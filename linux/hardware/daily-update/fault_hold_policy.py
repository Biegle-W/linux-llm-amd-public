"""When a failed guarded stage keeps the GPU lock as a fault hold.

Owner, December 8 2026 ("fix the guard", then "fix the hold"): a hold needs evidence that the GPU, its driver,
the owned workers or the machine's resources are in a bad state. A false alarm of the guard itself (a missing
telemetry reading, a stale marker, a lost or refused watchdog, a deadline, any self-check) stops the run and
releases the lock like a passed stage, as long as the cleanup left nothing behind. No GPU or framework imports.
"""


DEADLINE_REASONS = frozenset({
    'model loading deadline',
    'first output deadline',
    'prefill phase deadline',
    'post-first-output request deadline',
    'request wall deadline',
    'idle inter-request deadline',
})


def fault_evidence(result):
    """The reasons a hold is kept, as short strings; empty when there are none."""
    found = []
    if result.get('new_kernel_faults'):
        found.append('kernel GPU/bus/OOM fault')
    wf = result.get('watchdog_fault')
    if wf:
        reason = wf.get('reason') if isinstance(wf, dict) else None
        cleanup_errors = wf.get('cleanup_errors') if isinstance(wf, dict) else None
        if cleanup_errors or reason not in DEADLINE_REASONS:
            found.append('watchdog fault')
    if result.get('remaining_KFD_clients'):
        found.append('GPU client left behind')
    if result.get('cleanup_error') or result.get('thaw_error'):
        found.append('cleanup or thaw failed')
    if result.get('status') != 'passed' and not (result.get('owned_cgroups_empty') and result.get('runner_exited')):
        found.append('owned worker may still be alive')
    if result.get('resource_trip'):
        found.append('resource trip: ' + str(result['resource_trip']))
    return found


def needs_fault_hold(result, spec=None):
    """True when the stage's lock must stay as a hold for the owner's review."""
    return bool(fault_evidence(result))
