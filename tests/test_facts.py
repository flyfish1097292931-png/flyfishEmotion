import copy
import unittest
from flyfishemotion import ValidationError
try:
    from flyfishemotion import FactPolicy, apply_fact_patch
except ImportError:
    FactPolicy = apply_fact_patch = None


class FactTests(unittest.TestCase):
    def setUp(self):
        self.facts = {'meeting.time': '09:00', 'meeting.room': 'C', 'attendance': ['Ada', 'Bo']}

    def policy(self, **kw):
        self.assertIsNotNone(FactPolicy, 'Fact policy not implemented')
        return FactPolicy.from_dict(kw)

    def test_preserve_rejects_world_patch(self):
        p = self.policy()
        with self.assertRaises(ValidationError):
            apply_fact_patch(self.facts, {'meeting.time': '10:00'}, p)
        out = apply_fact_patch(self.facts, {}, p)
        out['facts']['attendance'].append('Cy')
        self.assertEqual(len(self.facts['attendance']), 2)

    def test_subjective_only_changes_attributed_beliefs(self):
        p = self.policy(mode='subjective')
        with self.assertRaises(ValidationError):
            apply_fact_patch(self.facts, {'meeting.time': '10:00'}, p)
        out = apply_fact_patch(self.facts, {}, p, beliefs={'Ada': {'meeting.time': '10:00'}})
        self.assertEqual(out['facts'], self.facts)
        self.assertEqual(out['beliefs']['Ada']['meeting.time'], '10:00')

    def test_branch_is_labeled_scoped_and_source_isolated(self):
        p = self.policy(mode='branch', branch_id='alt-1', scope='counterfactual',
                        output_label='COUNTERFACTUAL', allowed_fields=['meeting.time'], locked_fields=['meeting.room'])
        before = copy.deepcopy(self.facts)
        out = apply_fact_patch(self.facts, {'meeting.time': '10:00'}, p)
        self.assertEqual(out['facts']['meeting.time'], '10:00')
        self.assertEqual(out['output_label'], 'COUNTERFACTUAL')
        self.assertEqual(self.facts, before)
        for key in ['meeting.room', 'unknown', 'attendance']:
            with self.assertRaises(ValidationError):
                apply_fact_patch(self.facts, {key: 'x'}, p)

    def test_invalid_policy_and_payload_rejected(self):
        invalid = [dict(mode='x'), dict(mode='branch'), dict(mode='preserve', allowed_fields=['x']),
                   dict(mode='branch', branch_id='main', scope='fiction', output_label='ALT', allowed_fields=['x']),
                   dict(mode='branch', branch_id='b', scope='real-results', output_label='ALT', allowed_fields=['x']),
                   dict(mode='branch', branch_id='b', scope='fiction', output_label='ALT', allowed_fields=['x'], locked_fields=['x']),
                   dict(unknown=2), dict(version=2)]
        for kw in invalid:
            with self.subTest(kw=kw), self.assertRaises(ValidationError):
                self.policy(**kw)
        p = self.policy()
        with self.assertRaises(ValidationError):
            apply_fact_patch(self.facts, {}, p, beliefs={'Ada': {'meeting.time': '10'}})
        with self.assertRaises(ValidationError):
            apply_fact_patch({'x': float('nan')}, {}, p)


if __name__ == '__main__':
    unittest.main()
