"""When a failed guarded stage keeps the GPU lock as a fault hold.

Owner, December 8 2026 ("fix the guard"): until then every failed prevention stage latched a hold, also when
nothing had touched a GPU (a refused start, a runner that ended with its own error). A hold now needs evidence
that the GPU, its driver or the owned workers may be in a bad state; a stage that failed cleanly releases its
lock like a passed one. No GPU or framework imports.
"""
RUNNER_VERDICT = 'AssertionError: Stage runner exit'


def needs_fault_hold(result, spec):
    """True when the stage's lock must stay as a hold for the owner's review."""
    if result.get('new_kernel_faults') or result.get('watchdog_fault') or result.get('remaining_KFD_clients'):
        return True                      # kernel GPU/bus/OOM fault, watchdog stop, or a GPU client left behind
    if result.get('status') == 'passed' or not (spec.get('resume_fault_hold') or spec.get('prevention')):
        return False
    if result.get('cleanup_error') or result.get('thaw_error'):
        return True                      # the owned work could not be cleaned up or restored
    if not (result.get('owned_cgroups_empty') and result.get('runner_exited')):
        return True                      # an owned worker may still be alive
    if 'runner_pid' not in result:
        return False                     # refused before the runner started: nothing ran
    # The runner ended by itself with a non-zero exit: its own verdict (a failed check, a rolled-back candidate).
    # Anything else stopped a live run from outside (memory, temperature, spill, storage, deadline, lost watchdog).
    return not str(result.get('error', '')).startswith(RUNNER_VERDICT)
