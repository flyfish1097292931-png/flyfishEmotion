import json
import unittest
from flyfishemotion import State, ValidationError
try:
    from flyfishemotion import Config, compile_prompt, run, preset
except ImportError:
    Config = compile_prompt = run = preset = None


class CompilerTests(unittest.TestCase):
    def config(self, **kw):
        self.assertIsNotNone(Config, 'Prompt compiler not implemented')
        return Config.from_dict(kw)

    def test_three_domains_two_languages_compile_real_controls(self):
        for domain in ('nonfiction', 'fiction', 'academic'):
            for language in ('en', 'zh'):
                with self.subTest(domain=domain, language=language):
                    cfg = self.config(adapter=domain, language=language,
                                      state={'axes': {'curiosity': 85, 'empathy': 75}})
                    text = compile_prompt(cfg, '解释 / explain $E=mc^2$ [Ref-1]')
                    self.assertIn('alternative hypotheses' if language == 'en' else '替代假设', text)
                    self.assertIn('decision' if language == 'en' else '决策', text)
                    self.assertIn('$E=mc^2$ [Ref-1]', text)
                    if domain == 'academic':
                        for term in (('Strong voice is not strong evidence', 'LaTeX', 'load-bearing conditions') if language == 'en'
                                     else ('强烈语气不等于强证据', 'LaTeX', '承重条件')):
                            self.assertIn(term, text)
                        self.assertNotIn('cliffhanger', text)
                    self.assertEqual(text, compile_prompt(cfg, '解释 / explain $E=mc^2$ [Ref-1]'))

    def test_actual_synchronous_callback_smoke_not_llm_quality(self):
        cfg = self.config(adapter='review', language='zh')
        calls = []
        def host(prompt):
            calls.append(prompt)
            return 'callback executed / 回调已执行'
        self.assertEqual(run(cfg, 'review', host), 'callback executed / 回调已执行')
        self.assertEqual(calls, [compile_prompt(cfg, 'review')])
        with self.assertRaises(ValidationError):
            run(cfg, 'review', lambda p: 3)

    def test_unknown_fields_versions_language_and_adapter_rejected(self):
        for kw in [dict(version=2), dict(version=True), dict(language='de'), dict(adapter='missing'),
                   dict(unknown=1), dict(state={'axes': {'unknown': 3}}), dict(facts=[]), dict(language=['en'])]:
            with self.subTest(kw=kw), self.assertRaises(ValidationError):
                self.config(**kw)

    def test_serialization_unicode_and_presets(self):
        cfg = self.config(language='zh', facts={'会议.地点': '南楼'})
        self.assertEqual(Config.from_dict(json.loads(json.dumps(cfg.to_dict(), ensure_ascii=False))).to_dict(), cfg.to_dict())
        self.assertEqual(preset('neutral').axes, State().axes)
        for name in ('curious', 'warm', 'urgent', 'playful', 'skeptical'):
            self.assertNotEqual(preset(name), State())
        with self.assertRaises(ValidationError):
            preset('missing')

    def test_branch_compile_labels_context_and_validates_fields(self):
        cfg = self.config(adapter='academic', fact_policy={'mode': 'branch', 'scope': 'toy-model',
                         'branch_id': 'toy-1', 'output_label': 'TOY MODEL', 'allowed_fields': ['assumption']},
                         facts={'assumption': 'massless'})
        self.assertIn('TOY MODEL', compile_prompt(cfg, 'Compare assumptions'))
        with self.assertRaises(ValidationError):
            self.config(fact_policy={'locked_fields': ['missing']}, facts={'x': 1})


if __name__ == '__main__':
    unittest.main()
