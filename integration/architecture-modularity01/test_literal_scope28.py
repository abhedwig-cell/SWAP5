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


if __name__ == '__main__':
    unittest.main()
