"""A fault hold needs fault evidence; a guard false alarm releases the lock (owner, December 8 2026)."""
from pathlib import Path
import sys, unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'hardware/daily-update'))
from fault_hold_policy import fault_evidence, needs_fault_hold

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

    def test_guard_false_alarms_release(self):
        # December 2 and 8: the sampling race; December 8: the stale stop marker of a reused stage folder.
        for error in ('RuntimeError: Missing memory telemetry outside owned cleanup',
                      'RuntimeError: Independent prevention watchdog unavailable',
                      'RuntimeError: Owned runner has not committed a terminal result',
                      'AssertionError: Earlier watchdog fault in this stage folder; start a new stage',
                      'TimeoutError: Daily updater stage deadline', 'KeyboardInterrupt: ',
                      'JSONDecodeError: Expecting value'):
            with self.subTest(error=error):
                self.assertEqual(fault_evidence(failed(error=error)), [])
                self.assertFalse(needs_fault_hold(failed(error=error), P))

    def test_kernel_fault_watchdog_fault_or_leftover_gpu_client_holds(self):
        for extra in ({'new_kernel_faults': ['amdgpu: GPU reset']}, {'watchdog_fault': {'status': 'latched'}},
                      {'remaining_KFD_clients': ['4242']}):
            with self.subTest(extra=extra):
                self.assertTrue(needs_fault_hold(failed(**extra), P))
                self.assertTrue(needs_fault_hold(dict(failed(**extra), status='passed'), {}))

    def test_real_resource_trip_holds(self):
        for trip in ('Dedicated VRAM spill', 'Owner host reserve below 1 GiB', 'Owner GPU reserve below 128 MiB',
                     'GPU temperature 101 C', 'storage: drive temperature limit'):
            with self.subTest(trip=trip):
                r = failed(error='RuntimeError: ' + trip, resource_trip=trip)
                self.assertTrue(needs_fault_hold(r, P))
                self.assertIn('resource trip: ' + trip, fault_evidence(r))

    def test_unclean_cleanup_holds(self):
        self.assertTrue(needs_fault_hold(failed(owned_cgroups_empty=False), P))
        self.assertTrue(needs_fault_hold(failed(runner_exited=False), P))
        self.assertTrue(needs_fault_hold(failed(cleanup_error='RuntimeError: KFD clients remain'), P))
        self.assertTrue(needs_fault_hold(failed(thaw_error='CalledProcessError'), P))

    def test_the_two_december_8_holds_would_not_latch(self):
        morning = {'status': 'failed', 'samples': 1, 'runner_pid': 121237, 'owned_cgroups_empty': True, 'runner_exited': True,
                   'remaining_KFD_clients': [], 'error': 'RuntimeError: Independent prevention watchdog unavailable'}
        afternoon = {'status': 'failed', 'samples': 677, 'runner_pid': 1, 'max_owned_swap_bytes': 0, 'max_owned_spill_bytes': 0,
                     'owned_cgroups_empty': True, 'runner_exited': True, 'remaining_KFD_clients': [],
                     'error': 'RuntimeError: Missing memory telemetry outside owned cleanup'}
        self.assertFalse(needs_fault_hold(morning, P))
        self.assertFalse(needs_fault_hold(afternoon, P))


if __name__ == '__main__':
    unittest.main()
