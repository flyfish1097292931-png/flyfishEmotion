"""Run with an isolated installed interpreter: python -I tests/installed_smoke.py.

This deliberately does not add the source checkout to sys.path.
"""
import importlib.metadata
from pathlib import Path
import subprocess
import sys
import unittest


class InstalledSmoke(unittest.TestCase):
    def test_installed_wheel_metadata_and_resources(self):
        import flyfishemotion as fm
        self.assertEqual(importlib.metadata.version('flyfishemotion'), '0.1.0')
        self.assertIn('site-packages', str(Path(fm.__file__)))
        self.assertIn('name: flyfishemotion', fm.resource_text('SKILL.md'))
        self.assertIn('Strong voice is not strong evidence', fm.resource_text('PROTOCOL.md'))
        self.assertIn('不确定性', fm.resource_text('PROTOCOL.zh-CN.md'))

    def test_protocols_show_default_source_recorded_in_branch_artifact(self):
        from flyfishemotion import FactPolicy, apply_fact_patch, resource_text
        policy = FactPolicy(mode='branch', branch_id='alt', scope='fiction',
                            output_label='ALT', allowed_fields=('x',))
        artifact = apply_fact_patch({'x': 1}, {'x': 2}, policy)
        source_field = f'"source_id": "{artifact["source_id"]}"'
        for name in ('PROTOCOL.md', 'PROTOCOL.zh-CN.md'):
            with self.subTest(resource=name):
                self.assertIn(source_field, resource_text(name))

    def test_installed_bilingual_compile_and_callback(self):
        from flyfishemotion import Config, compile_prompt, preset, run
        for domain in ('nonfiction', 'fiction', 'academic'):
            for lang in ('en', 'zh'):
                cfg = Config(adapter=domain, language=lang, state=preset('anger'))
                self.assertIn('FEELING:', compile_prompt(cfg, 'Write / 写作'))
        cfg = Config(adapter='academic', language='zh', state=preset('grief'))
        seen = []
        def host(prompt):
            seen.append(prompt)
            return 'executed'
        self.assertEqual(run(cfg, '说明 $x=1$', host), 'executed')
        self.assertEqual(len(seen), 1)
        self.assertIn('承重条件', seen[0])

    def test_installed_entrypoint(self):
        command = Path(sys.executable).parent / 'flyfishemotion'
        result = subprocess.run([str(command), '--version'], text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), '0.1.0')


if __name__ == '__main__':
    unittest.main(verbosity=2)
