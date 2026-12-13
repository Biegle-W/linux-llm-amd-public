"""Guard explicit VRAM-only defaults without admitting CPU-backed models as GPU-only."""
import copy,importlib.util,json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import Mock,patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'dsh'),str(ROOT/'hardware')]
import moe_memory
import resource_policy
GIB=1024**3
# Owner headroom policy (99ec1b1, hardware/RESOURCE-GUARDS-2026-11-03.md): worker scopes are recomputed
# as MemoryHigh=max / MemoryMax=MemTotal-1GiB / SwapMax=SwapTotal; RAM floor 1 GiB, VRAM floor 128 MiB.
POLICY_LIMITS={'memory.high':'max','memory.max':63*GIB,'memory.swap.max':36000755712}
# No enabled VRAM-only llama.cpp preset remains since Kolibri 1.1 was retired on December 5 (owner);
# the guard tests use its preset, plan and catalog row as a fixture under a fixture id.
FIXTURE=json.loads((ROOT/'hardware/fixtures/vram-only-preset.json').read_text())
IDS=(FIXTURE['id'],)
def fixture_dir(tmp):
    # Live dsh files plus the fixture row, plan and preset section.
    p=Path(tmp);rows=json.loads((ROOT/'dsh/models.json').read_text())+[FIXTURE['catalog']]
    plans=json.loads((ROOT/'dsh/moe-offload.json').read_text())
    plans['models'][FIXTURE['id']]=FIXTURE['plan']
    (p/'models.json').write_text(json.dumps(rows));(p/'moe-offload.json').write_text(json.dumps(plans))
    (p/'models-hip.ini').write_text((ROOT/'dsh/models-hip.ini').read_text().rstrip('\n')+'\n\n['+FIXTURE['id']+']'+FIXTURE['preset_section'])
    return p
def enabled_catalog(ident,root=ROOT/'dsh'):
    # Retired presets are skipped at launch (owner retired Empero and Inkling Q8 on November 23); the guard
    # tests re-enable their subject in a temporary copy so the VRAM-only checks themselves stay covered.
    rows=json.loads((Path(root)/'models.json').read_text())
    for r in rows:
        if r['id']==ident:
            for k in ('enabled','disabled_reason','resume_requires_owner_instruction'):r.pop(k,None)
    return json.dumps(rows)

def preset_parts(base,ident):
    head,section=base.split('['+ident+']');section,_,rest=section.partition('\n[')
    return head,section,'\n['+rest if rest else ''

class VramDefaults(unittest.TestCase):
    def setUp(self):
        self.fixture=tempfile.TemporaryDirectory();self.addCleanup(self.fixture.cleanup)
        self.dsh=fixture_dir(self.fixture.name)
        self.plans=json.loads((self.dsh/'moe-offload.json').read_text())['models']
        self.plan=copy.deepcopy(self.plans[IDS[0]])
        patcher=patch.object(moe_memory,'profiles',return_value=copy.deepcopy(self.plans))
        patcher.start();self.addCleanup(patcher.stop)
        # Hermetic: never derive scope limits from this host's /proc/meminfo.
        patcher=patch.object(resource_policy,'scope_limits',return_value=dict(POLICY_LIMITS))
        patcher.start();self.addCleanup(patcher.stop)

    def test_installed_profiles_explicitly_validate_and_other_moe_stays_cpu_backed(self):
        moe_memory.validate_profiles(ROOT/'dsh')
        moe_memory.validate_profiles(self.dsh)
        for ident in IDS:self.assertEqual(self.plans[ident]['memory_placement'],'vram_only')
        for ident in ['nemotron-3.5-super-iq3']:
            self.assertTrue(self.plans[ident]['cpu_expert_layers'])
            self.assertGreater(self.plans[ident]['host_expert_bytes'],0)

    def test_gpu_weights_still_need_physical_staging_headroom(self):
        self.assertIsNone(moe_memory.memory_reason(self.plan,14*GIB,7*GIB))
        self.assertIsNone(moe_memory.memory_reason(self.plan,14*GIB,GIB))
        self.assertIn('staging',moe_memory.memory_reason(self.plan,14*GIB,GIB-1))
        self.assertIn('OS-visible',moe_memory.memory_reason(self.plan,10*GIB,8*GIB))
        self.assertIsNone(moe_memory.memory_reason(self.plan,14*GIB,GIB,True))
        self.assertIsNotNone(moe_memory.memory_reason(self.plan,14*GIB,GIB-1,True))

    def test_vram_label_cannot_relax_cgroup_cpu_weight_or_vram_guards(self):
        changes=[{'host_expert_bytes':GIB},{'cpu_expert_layers':[0]},
                 {'gpu_expert_cache_mib':1},{'minimum_available_ram_gib':0.5},
                 {'memory_placement':'unknown'},
                 {'min_free_vram_gib':0},{'min_free_vram_gib':0.1},{'min_start_vram_gib':0}]
        for changeset in changes:
            with self.subTest(changeset=changeset),self.assertRaises(RuntimeError):
                moe_memory.vram_worker_limits({**self.plan,**changeset})
        # A profile label cannot set its own cgroup: the policy-derived scope always wins.
        for limits in ({'memory.high':4*GIB,'memory.max':0,'memory.swap.max':0},{}):
            with self.subTest(worker_memory_limits=limits):
                self.assertEqual(moe_memory.vram_worker_limits({**self.plan,'worker_memory_limits':limits}),POLICY_LIMITS)

    def test_preset_mutations_reject_before_launch(self):
        # The VRAM-only fixture preset (the former Kolibri 1.1 preset; Kolibri was retired on December 5).
        ident=IDS[0];base=(self.dsh/'models-hip.ini').read_text();head,section,rest=preset_parts(base,ident)
        for old,new in [('token_embd.*=ROCm0','token_embd.*=CPU'),
                        ('moe-cache-mib = 0','moe-cache-mib = 4096'),
                        ('load-mode = dio','load-mode = mmap'),
                        ('n-cpu-moe = 0','n-cpu-moe = 8'),
                        ('ctx-size = 262144','ctx-size = 32768'),
                        ('device = ROCm1,ROCm0','device = ROCm0')]:
            with self.subTest(setting=old),tempfile.TemporaryDirectory() as tmp:
                p=Path(tmp);self.assertEqual(section.count(old),1)
                (p/'moe-offload.json').write_bytes((self.dsh/'moe-offload.json').read_bytes());(p/'models.json').write_text(enabled_catalog(ident,self.dsh))
                (p/'models-hip.ini').write_text(head+'['+ident+']'+section.replace(old,new)+rest)
                with self.assertRaisesRegex(RuntimeError,'VRAM-only preset'):
                    moe_memory.validate_profiles(p)

    def test_plan_declared_layout_is_enforced(self):
        ident=IDS[0];plan=self.plans[ident];base=(self.dsh/'models-hip.ini').read_text()
        self.assertEqual(plan['memory_placement'],'vram_only');self.assertNotIn('CPU',plan['override_tensor'])
        def check(ini=base,change=None):
            with tempfile.TemporaryDirectory() as tmp:
                p=Path(tmp);plans=copy.deepcopy(self.plans)
                if change:plans[ident].update(change)
                (p/'models.json').write_text(enabled_catalog(ident,self.dsh))
                (p/'moe-offload.json').write_text(json.dumps({'models':plans}))
                (p/'models-hip.ini').write_text(ini)
                moe_memory.validate_profiles(p)
        check()
        for old,new in [('tensor-split = 1,1','tensor-split = 3,1'),('device = ROCm1,ROCm0','device = ROCm1'),
                        ('token_embd.*=ROCm0','token_embd.*=CPU'),('ubatch-size = 512','ubatch-size = 128'),
                        ('ctx-size = 262144','ctx-size = 131072')]:
            with self.subTest(setting=old):
                head,section,rest=preset_parts(base,ident)
                self.assertEqual(section.count(old),1)
                with self.assertRaisesRegex(RuntimeError,'VRAM-only preset'):check(head+'['+ident+']'+section.replace(old,new)+rest)
        for change in [{'device':'ROCm1'},{'device':'ROCm1,ROCm1'},{'override_tensor':'^output[.]weight$=CPU'}]:
            with self.subTest(plan=change),self.assertRaisesRegex(RuntimeError,'both cards'):check(change=change)

    def router(self):
        spec=importlib.util.spec_from_file_location('vram_router_test',ROOT/'dsh/llama-router.py')
        m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
        m.swap_guard=Mock();m.require_amd_headroom=Mock();m.watch_worker=Mock();m.ready=Mock();m.stop_process=Mock()
        # Guard tests use an isolated identity, independent of installed source paths.
        m.runtime_identity=Mock(return_value=('hip-amd','/fake/qualified-source','a'*40))
        return m

    def test_cpu_target_refuses_before_replacing_working_gpu_worker(self):
        m=self.router();m.native=Mock();m.native.poll.return_value=None;m.active_mode='hip-amd';m.active_limits=moe_memory.vram_worker_limits(self.plan)
        with patch.object(moe_memory,'host_memory',return_value=(14*GIB,8*GIB)):
            with self.assertRaisesRegex(RuntimeError,'OS-visible'):
                m.activate_native.__wrapped__('hip-amd',model='nemotron-3.5-super-iq3')
        m.stop_process.assert_not_called();m.swap_guard.spawn.assert_not_called()
        with patch.object(moe_memory,'host_memory',return_value=(14*GIB,8*GIB)):
            with self.assertRaisesRegex(RuntimeError,'require HIP AMD'):
                m.activate_native.__wrapped__('vulkan-amd',model=IDS[0])
        m.stop_process.assert_not_called();m.swap_guard.spawn.assert_not_called()

    def test_compatible_gpu_switch_keeps_bounded_worker(self):
        m=self.router();m.native=Mock();m.native.poll.return_value=None;m.active_mode='hip-amd';m.active_limits=moe_memory.vram_worker_limits(self.plan)
        m.active_runtime=m.runtime_identity('hip-amd',IDS[0])
        with patch.object(moe_memory,'host_memory',return_value=(14*GIB,8*GIB)):
            m.activate_native.__wrapped__('hip-amd',model=IDS[0])
        m.stop_process.assert_not_called();m.swap_guard.spawn.assert_not_called()

    def test_gpu_spawn_carries_and_requires_exact_limits(self):
        m=self.router();m.native=None;proc=Mock();proc.poll.return_value=None;m.swap_guard.spawn.return_value=proc
        with patch.object(moe_memory,'host_memory',return_value=(14*GIB,8*GIB)):
            m.activate_native.__wrapped__('hip-amd',(Path('/fake/binary'),Path('/fake/preset'),{},set(IDS)),model=IDS[0])
        args=m.swap_guard.spawn.call_args.args[0];kwargs=m.swap_guard.spawn.call_args.kwargs
        self.assertIn('--property=MemoryHigh=max',args)
        self.assertIn('--property=MemoryMax='+str(63*GIB),args)
        self.assertIn('--property=MemorySwapMax=infinity',args)
        self.assertEqual(kwargs['expected_memory_limits'],POLICY_LIMITS)
        self.assertEqual(kwargs['expected_memory_limits'],moe_memory.vram_worker_limits(self.plan))

if __name__=='__main__':unittest.main()
