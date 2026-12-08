"""A fault hold needs fault evidence; a clean failure releases the lock (owner, December 8 2026)."""
from pathlib import Path
import sys, unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'hardware/daily-update'))
from fault_hold_policy import needs_fault_hold

P = {'prevention': True}


def failed(**extra):
    r = {'status': 'failed', 'runner_pid': 1, 'owned_cgroups_empty': True, 'runner_exited': True,
         'remaining_KFD_clients': [], 'error': 'AssertionError: Stage runner exit 1'}
    r.update(extra)
    return r


class FaultHoldPolicy(unittest.TestCase):
    def test_passed_stage_releases(self):
        self.assertFalse(needs_fault_hold({'status': 'passed', 'remaining_KFD_clients': []}, P))

    def test_runner_that_failed_by_itself_releases(self):
        self.assertFalse(needs_fault_hold(failed(), P))

    def test_refusal_before_the_runner_started_releases(self):
        r = failed(error='AssertionError: Unrelated inference active; preserve it'); r.pop('runner_pid')
        self.assertFalse(needs_fault_hold(r, P))
        r = failed(error='AssertionError: Earlier watchdog fault in this stage folder; start a new stage'); r.pop('runner_pid')
        self.assertFalse(needs_fault_hold(r, P))

    def test_kernel_fault_watchdog_fault_or_leftover_gpu_client_holds(self):
        for extra in ({'new_kernel_faults': ['amdgpu: GPU reset']}, {'watchdog_fault': {'status': 'latched'}},
                      {'remaining_KFD_clients': ['4242']}):
            with self.subTest(extra=extra):
                self.assertTrue(needs_fault_hold(failed(**extra), P))
                self.assertTrue(needs_fault_hold(dict(failed(**extra), status='passed'), {}))

    def test_guard_stop_of_a_live_run_holds(self):
        for error in ('RuntimeError: Dedicated VRAM spill', 'RuntimeError: Owner host reserve below 1 GiB',
                      'TimeoutError: Daily updater stage deadline', 'RuntimeError: Independent prevention watchdog unavailable',
                      'KeyboardInterrupt: '):
            with self.subTest(error=error):
                self.assertTrue(needs_fault_hold(failed(error=error), P))

    def test_unclean_cleanup_holds(self):
        self.assertTrue(needs_fault_hold(failed(owned_cgroups_empty=False), P))
        self.assertTrue(needs_fault_hold(failed(runner_exited=False), P))
        self.assertTrue(needs_fault_hold(failed(cleanup_error='RuntimeError: KFD clients remain'), P))
        self.assertTrue(needs_fault_hold(failed(thaw_error='CalledProcessError'), P))
        r = failed(owned_cgroups_empty=False); r.pop('runner_pid')
        self.assertTrue(needs_fault_hold(r, P))

    def test_stage_without_prevention_keeps_its_old_rule(self):
        self.assertFalse(needs_fault_hold(failed(error='RuntimeError: Dedicated VRAM spill'), {}))
        self.assertTrue(needs_fault_hold(failed(error='RuntimeError: Dedicated VRAM spill'), {'resume_fault_hold': True}))


if __name__ == '__main__':
    unittest.main()
