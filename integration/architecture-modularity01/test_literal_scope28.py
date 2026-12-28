"""Reuse ARCH15 rejection controls on the live tree and verify its actual lineage."""
import unittest
import test_literal_scope15 as original
import verify_scope as s


class CurrentLiteralControls(original.LiteralScope15):
    def test_exact_persisted_postimage_and_honest_method(self):
        live = s.validate(dict(self.accepted), self.read)
        self.assertEqual(live['status'], 'DRAINAGE30_AND_OWNER28_SOURCE_BOUND')
        self.assertFalse(live['canonical_admission_granted_by_this_source_guard'])
        proof = live['owner28']['inherited28_proof']['inherited29_proof']['executor28']
        prior = proof['inherited27_proof']['inherited16_proof']['inherited15_proof']
        # Check the nested proof against the original algorithm on its own tree.
        historical = s.load_frozen15().validate(s.tree(s.DEPENDENCY16),
            lambda path: s.git('show', s.DEPENDENCY16 + ':' + path))
        self.assertEqual(prior, historical)
        self.assertEqual(prior['proof_method'], 'literal_canonical_tree_plus_exact15_postimage')
        self.assertFalse(prior['historical_inverse_reexecuted'])

    def test_current_controls_and_workflow_refuse_changes(self):
        for path in s.LITERAL28:
            with self.subTest(path=path):
                self.refuse(path)
                with self.assertRaises(AssertionError):
                    s.validate(dict(self.accepted),
                               lambda p: self.read(p) + (b'!' if p == path else b''))

    def test_legacy_drainage_recipes_include_the_dramet3_provider(self):
        import re
        import subprocess
        import sys
        provider = 'src/process/mod_drainage_dramet3_response.f90'
        binding = 'src/runtime/mod_fmr_drainage_response_binding.f90'
        for gate in ('a9_top_input', '_perch20_transaction_continuation'):
            with self.subTest(gate=gate):
                path = 'tests/fpm/run_ppa_wu05' + gate + '.sh'
                recipe = self.read(path).decode()
                inputs = re.search(r'MODULE_SRC=\((.*?)\n\)', recipe, re.S).group(1).split()
                self.assertIn(binding, inputs)
                for args in (inputs, [provider, *inputs]):
                    plan = subprocess.check_output(
                        [sys.executable, '-B', s.DEP_HELPER28, *args], cwd=s.R, text=True
                    ).splitlines()
                    self.assertEqual(plan.count(provider), 1)
                    self.assertLess(plan.index(provider), plan.index(binding))
                    self.assertEqual(len(plan), len(set(plan)))
                    self.assertIn('src/runtime/mod_macropore_single_column_runtime.f90', plan)

    def test_drainage_helper_refuses_reader_and_tree_drift(self):
        self.refuse(s.DEP_HELPER28)
        with self.assertRaises(AssertionError):
            s.validate(dict(self.accepted), lambda p:
                       self.read(p) + (b'!' if p == s.DEP_HELPER28 else b''))

if __name__ == '__main__':
    unittest.main()
