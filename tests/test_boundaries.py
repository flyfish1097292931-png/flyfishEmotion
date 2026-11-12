import unittest
from flyfishemotion import State, Config, FactPolicy, ValidationError, apply_fact_patch, run, loads


class BoundaryTests(unittest.TestCase):
    def test_direct_state_constructor_does_not_coerce_invalid_shapes(self):
        for bad in ([], [('arousal', 2)], None, 'x'):
            with self.subTest(bad=bad), self.assertRaises(ValidationError):
                State(axes=bad)
        with self.assertRaises(ValidationError):
            State.from_dict({'axes': {'arousal': 10**1000}})

    def test_json_invalid_values_and_duplicates_are_rejected(self):
        for text in ('{"x":1,"x":2}', 'NaN', 'Infinity', 'bad'):
            with self.assertRaises(ValidationError):
                loads(text)
        for facts in ({'x': object()}, {1: 'not a string key'}, {'x': float('inf')}):
            with self.assertRaises(ValidationError):
                apply_fact_patch(facts, {})

    def test_full_branch_schema_negative_matrix(self):
        valid = dict(mode='branch', source_id='source', branch_id='branch', scope='fiction',
                     output_label='ALT', allowed_fields=['x'])
        for change in [dict(output_label=''), dict(scope=''), dict(branch_id=''), dict(allowed_fields=[]),
                       dict(allowed_fields='x'), dict(allowed_fields=['x', 'x']), dict(source_id=''),
                       dict(allowed_fields=['unknown']), dict(locked_fields=['x']), dict(version=True)]:
            with self.subTest(change=change), self.assertRaises(ValidationError):
                p = FactPolicy.from_dict(dict(valid, **change))
                apply_fact_patch({'x': {'nested': [1]}}, {}, p)
        source = {'x': {'nested': [1]}}
        p = FactPolicy.from_dict(valid)
        patch = {'x': {'nested': [2]}}
        result = apply_fact_patch(source, patch, p)
        patch['x']['nested'].append(3)
        self.assertEqual(result['facts']['x']['nested'], [2])
        self.assertEqual(source['x']['nested'], [1])

    def test_async_and_callback_exceptions_fail_loud(self):
        async def asynchronous(prompt):
            return prompt
        with self.assertRaises(ValidationError):
            run(Config(), 'task', asynchronous)
        def broken(prompt):
            raise RuntimeError('host failed')
        with self.assertRaisesRegex(RuntimeError, 'host failed'):
            run(Config(), 'task', broken)

    def test_optional_axes_and_session_isolation(self):
        one = State.from_dict({'session_id': 'one', 'axes': {'playfulness': 80, 'valence': -100}})
        two = State.from_dict({'session_id': 'two'})
        self.assertNotIn('playfulness', two.axes)
        self.assertEqual(one.update({'valence': -5}, decay=0).axes['valence'], -100)
        self.assertEqual(two.axes['valence'], 0)
        self.assertEqual(one.update({}, decay=1).axes['playfulness'], 0)


if __name__ == '__main__':
    unittest.main()
