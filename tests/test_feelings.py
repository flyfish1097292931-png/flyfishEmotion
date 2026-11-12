import unittest
from flyfishemotion import State, Config, compile_prompt, preset, ValidationError
try:
    from flyfishemotion import list_presets
except ImportError:
    list_presets = None

NEGATIVES = ('anger', 'sadness', 'fear', 'anxiety', 'disgust', 'shame', 'guilt', 'envy',
             'jealousy', 'loneliness', 'grief', 'bitterness', 'resentment')


class FeelingTests(unittest.TestCase):
    def test_named_registry_and_distinct_localized_guidance(self):
        self.assertIsNotNone(list_presets, 'Named feelings not implemented')
        self.assertTrue(set(NEGATIVES) <= set(list_presets()))
        for lang in ('en', 'zh'):
            prompts = []
            for name in NEGATIVES:
                s = preset(name, session_id='s')
                self.assertEqual(s.feeling, name)
                self.assertEqual(State.from_dict(s.to_dict()), s)
                self.assertEqual(s.update().feeling, name)
                text = compile_prompt(Config(state=s, language=lang, adapter='academic'), 'Write limitations')
                self.assertIn('uncertainty' if lang == 'en' else '不确定性', text)
                self.assertIn('load-bearing conditions' if lang == 'en' else '承重条件', text)
                prompts.append(text.split('FEELING: ')[1].split('\n')[0])
            self.assertEqual(len(set(prompts)), len(NEGATIVES))
        self.assertEqual(preset().feeling, 'neutral')

    def test_invalid_feeling_rejected(self):
        with self.assertRaises(ValidationError):
            State.from_dict({'feeling': 'diagnosis'})


if __name__ == '__main__':
    unittest.main()
