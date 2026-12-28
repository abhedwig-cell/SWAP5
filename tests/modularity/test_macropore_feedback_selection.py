"""Local-only architectural feedback checks; no scientific admission is granted."""
import unittest
from unittest.mock import patch

import run_modular_tests as runner


class MacroporeFeedback(unittest.TestCase):
    def test_policy_is_one_production_provider(self):
        self.assertEqual(runner.plan('macropore_policy'), [
            'src/runtime/mod_macropore_runtime_policy.f90',
            'tests/modularity/test_macropore_runtime_policy_independent.f90',
        ])

    def test_core_profile_link_does_not_require_executor_or_solver(self):
        paths = runner.plan('macropore_core_profile')
        self.assertIn('src/runtime/mod_fmr_macropore_core_profile.f90', paths)
        self.assertIn('src/runtime/mod_macropore_runtime_policy.f90', paths)
        self.assertFalse(runner.MACRO_EXECUTION_PROVIDERS.intersection(paths))

    def test_both_cases_remain_opt_in(self):
        self.assertTrue({'macropore_policy', 'macropore_core_profile'}.isdisjoint(runner.DEFAULT_CASES))

    def test_policy_and_core_change_still_require_shared_owner(self):
        for path, cases in (
            ('src/runtime/mod_macropore_runtime_policy.f90', {'macropore_policy', 'macropore_core_profile'}),
            ('src/runtime/mod_fmr_macropore_core_profile.f90', {'macropore_core_profile'}),
        ):
            with self.subTest(path=path):
                selected = runner.select_changes([path])
                self.assertEqual(selected['status'], 'BLOCKED_OWNER_SELECTION')
                self.assertFalse(selected['inherited_pass'])
                self.assertIn(path, selected['unresolved_dependencies'])
                self.assertTrue(cases.issubset(selected['cases']))

    def test_independent_plan_refuses_reintroduced_executor_or_missing_policy(self):
        for case in ('macropore_policy', 'macropore_core_profile'):
            ordered = [runner.ROOT / path for path in runner.plan(case)]
            synthetic_graphs = (
                ordered[:-1] + [runner.ROOT / 'src/runtime/mod_macropore_single_column_runtime.f90', ordered[-1]],
                [p for p in ordered if p.name != 'mod_macropore_runtime_policy.f90'],
            )
            for changed in synthetic_graphs:
                with self.subTest(case=case, changed=changed):
                    with patch.object(runner.DEP, 'strict_closure', return_value=(changed, {})):
                        with self.assertRaises(ValueError):
                            runner.plan(case)


if __name__ == '__main__':
    unittest.main()
