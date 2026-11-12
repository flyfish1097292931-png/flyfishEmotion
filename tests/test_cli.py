import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class CLITests(unittest.TestCase):
    def call(self, *args):
        return subprocess.run([sys.executable, '-m', 'flyfishemotion', *args], cwd=ROOT,
                              capture_output=True, text=True)

    def test_cli_help_and_version(self):
        r = self.call('--help')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('compile', r.stdout)
        self.assertIn('0.1.0', self.call('--version').stdout)

    def test_cli_validate_compile_update_patch(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            tmp = Path(tmp)
            config = tmp / 'config.json'
            config.write_text(json.dumps({'adapter': 'academic', 'language': 'en',
                'state': {'axes': {'curiosity': 80}}}), encoding='utf-8')
            r = self.call('validate', str(config))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(json.loads(r.stdout)['valid'])
            r = self.call('compile', str(config), '--task', 'Explain $x=1$ [A]', '--language', 'zh')
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('承重条件', r.stdout)
            self.assertIn('$x=1$ [A]', r.stdout)
            state = tmp / 'state.json'
            state.write_text(self.call('preset', 'anger', '--session-id', 's').stdout, encoding='utf-8')
            delta = tmp / 'delta.json'
            delta.write_text('{"curiosity":10}', encoding='utf-8')
            r = self.call('update', str(state), '--deltas', str(delta), '--decay', '0.5')
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(r.stdout)['axes']['curiosity'], 60)
            config.write_text(json.dumps({'facts': {'x': 1}, 'fact_policy': {
                'mode': 'branch', 'scope': 'toy-model', 'branch_id': 'alt', 'output_label': 'TOY', 'allowed_fields': ['x']}}))
            patch = tmp / 'patch.json'
            patch.write_text('{"x":2}')
            r = self.call('facts', str(config), '--patch', str(patch))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(r.stdout)['facts']['x'], 2)
            self.assertEqual(json.loads(config.read_text())['facts']['x'], 1)

    def test_negative_cli_rejects_unknown_nan_duplicate_language(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            path = Path(tmp) / 'bad.json'
            for text in ['{"wat":1}', '{"state":{"axes":{"arousal":NaN}}}',
                         '{"language":"en","language":"zh"}', '{"state":{"axes":{"arousal":true}}}']:
                path.write_text(text)
                r = self.call('validate', str(path))
                self.assertEqual(r.returncode, 2, (text, r.stdout, r.stderr))
                self.assertIn('error:', r.stderr)
            self.assertEqual(self.call('compile', str(path), '--task', 'x', '--language', 'de').returncode, 2)

    def test_installed_resource_api_reads_bundled_skill_and_protocol(self):
        try:
            from flyfishemotion import resource_text
        except ImportError:
            self.fail('Packaged resource API missing')
        self.assertIn('name: flyfishemotion', resource_text('SKILL.md'))
        self.assertIn('preserve', resource_text('PROTOCOL.md'))
        self.assertIn('不确定性', resource_text('PROTOCOL.zh-CN.md'))
        with self.assertRaises(ValueError):
            resource_text('../README.md')


if __name__ == '__main__':
    unittest.main()
