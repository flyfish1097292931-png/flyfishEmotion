import json
import unittest

try:
    from flyfishemotion import State, ValidationError
except ImportError:
    State = None
    ValidationError = ValueError


class StateTests(unittest.TestCase):
    def test_validated_immutable_session_state(self):
        self.assertIsNotNone(State, 'State runtime is not implemented')
        state = State.from_dict({'version': 1, 'session_id': 'demo', 'axes': {'curiosity': 80}})
        self.assertEqual(state.axes['curiosity'], 80)
        self.assertEqual(State.from_dict(json.loads(json.dumps(state.to_dict()))), state)
        with self.assertRaises(TypeError):
            state.axes['curiosity'] = 0

    def test_rejects_invalid_inputs(self):
        self.assertIsNotNone(State, 'State runtime is not implemented')
        for bad in [True, '50', None, float('nan'), float('inf'), -1, 101]:
            with self.subTest(bad=bad), self.assertRaises(ValidationError):
                State.from_dict({'version': 1, 'session_id': 's', 'axes': {'arousal': bad}})
        for data in [ {'version': 2}, {'surprise': 3}, {'axes': {'oops': 1}}, {'version': True}, {'session_id': ''} ]:
            with self.subTest(data=data), self.assertRaises(ValidationError):
                State.from_dict(data)

    def test_update_decay_then_feedback_is_deterministic(self):
        self.assertIsNotNone(State, 'State runtime is not implemented')
        s = State.from_dict({'axes': {'curiosity': 80}, 'baseline': {'curiosity': 20}, 'session_id': 'one'})
        updated = s.update({'curiosity': 10}, decay=0.5)
        self.assertEqual(updated.axes['curiosity'], 60)
        self.assertEqual(s.axes['curiosity'], 80)
        self.assertEqual(updated.session_id, 'one')
        self.assertEqual(s.update({'curiosity': 1000}).axes['curiosity'], 100)
        for delta, decay in [({'oops': 1}, 0), ({'curiosity': True}, 0), ({}, float('nan')), ({}, 2)]:
            with self.assertRaises(ValidationError):
                s.update(delta, decay=decay)


if __name__ == '__main__':
    unittest.main()
