import copy
import tempfile
import unittest
from pathlib import Path
from reuse import ROLES, SEMANTICS, sha, eligible


class ReuseControls(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = Path(self.tmp.name) / 'artifact'
        p.write_bytes(b'actual immutable artifact')
        self.path = p
        self.receipt = dict(status='PASS', candidate='original',
                            artifacts={role: {'actual': dict(path=str(p), sha256=sha(p))}
                                       for role in ROLES})
        self.receipt.update({key: 'explicit' for key in SEMANTICS})
        self.receipt['closure_review'] = 'EXPLICIT_COMPLETE_FOR_NAMED_CLAIM'

    def test_candidate_metadata_may_change(self):
        new = copy.deepcopy(self.receipt)
        new['candidate'] = 'documentation successor'
        self.assertEqual(eligible(self.receipt, new)['new_model_executions'], 0)
        self.assertFalse(eligible(self.receipt, new)['admission_authorized'])

    def test_every_semantic_change_refused(self):
        for key in SEMANTICS:
            with self.subTest(key=key), self.assertRaises(ValueError):
                new = copy.deepcopy(self.receipt)
                new[key] = 'changed'
                eligible(self.receipt, new)

    def test_every_missing_role_refused(self):
        for role in ROLES:
            with self.subTest(role=role), self.assertRaises(ValueError):
                new = copy.deepcopy(self.receipt)
                del new['artifacts'][role]
                eligible(self.receipt, new)

    def test_raw_tamper_refused_even_when_both_receipts_agree(self):
        self.path.write_bytes(b'corrupted executable or raw evidence')
        with self.assertRaises(ValueError):
            eligible(self.receipt, self.receipt)

    def test_unknown_or_failed_status_refused(self):
        for status in ('FAILED', 'UNKNOWN', 'NOT_SELECTED_IMPACT'):
            with self.subTest(status=status), self.assertRaises(ValueError):
                new = copy.deepcopy(self.receipt)
                new['status'] = status
                eligible(self.receipt, new)


if __name__ == '__main__':
    unittest.main()
