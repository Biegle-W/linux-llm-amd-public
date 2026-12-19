"""CPU-only coverage for per-prompt memory policy and cleanup."""
import unittest
from types import SimpleNamespace

from test_rewrite import glue


class MemoryScope(unittest.IsolatedAsyncioTestCase):
    async def test_prompt_scope(self):
        mm = SimpleNamespace(vram_state="normal", VRAMState=SimpleNamespace(NO_VRAM="offload"),
                             DISABLE_SMART_MEMORY=False, EXTRA_RESERVED_VRAM=123)
        def state():
            return mm.vram_state, mm.DISABLE_SMART_MEMORY, mm.EXTRA_RESERVED_VRAM

        class Executor:
            async def execute_async(self, prompt, prompt_id, *, fail=False):
                if fail:
                    raise RuntimeError("test failure")
                return prompt_id, state()

        normal = state()
        glue._scope_tp2_memory(Executor, mm)
        run = Executor().execute_async
        tp = {"1": {"class_type": "H3TP2UNetLoader"}}
        self.assertEqual(await run(tp, 1), (1, ("offload", True, 4 * 1024**3)))
        self.assertEqual(state(), normal)
        with self.assertRaisesRegex(RuntimeError, "test failure"):
            await run(tp, 2, fail=True)
        self.assertEqual(state(), normal)
        for name in ("H3StagedUNetLoader", "UNETLoader"):
            self.assertEqual(await run({"1": {"class_type": name}}, 3), (3, normal))


if __name__ == "__main__":
    unittest.main()
