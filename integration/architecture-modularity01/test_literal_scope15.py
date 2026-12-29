"""Literal canonical inheritance: actual map/reader refusals, no models."""
import unittest
import verify_scope as s


class LiteralScope15(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.head = s.git('rev-parse', 'HEAD').decode().strip()
        cls.accepted = s.tree(cls.head)

    def read(self, path):
        return s.git('show', self.head + ':' + path)

    def refuse(self, path, body=b'actual changed entry\n', mode=None, missing=False):
        candidate = dict(self.accepted)
        if missing:
            del candidate[path]
        else:
            candidate[path] = mode or s.entry(body)
        with self.assertRaises(AssertionError):
            s.validate(candidate, lambda p: body if p == path else self.read(p))

    def test_exact_persisted_postimage_and_honest_method(self):
        result = s.validate(dict(self.accepted), self.read)
        self.assertEqual(result['proof_method'], 'literal_canonical_tree_plus_exact15_postimage')
        self.assertFalse(result['historical_inverse_reexecuted'])
        for obsolete in ('all_registered_dispatch_groups_complete_inverse',
                         'all_prior_builder_bytes_recovered_by_exact_inverse',
                         'closure15_all_other_owners_checked_by_unchanged_chain'):
            self.assertNotIn(obsolete, result)

    def test_old_integration_driver_and_receipt_are_literal(self):
        for path in ('integration/architecture-modularity01/hydraulic_probe.f90',
                     'integration/architecture-modularity01/COMPACT_RUNTIME_INVERSE14.json'):
            with self.subTest(path=path):
                self.refuse(path)

    def test_unknown_integration_executable_and_data_refused(self):
        for name in ('unqualified15.py', 'unqualified15.json', 'unqualified15.zip'):
            with self.subTest(name=name):
                self.refuse('integration/architecture-modularity01/' + name)

    def test_nonphysical_source_exceptions_are_pinned(self):
        for name in ('archive_compact14.py', 'audit_compact14.py'):
            with self.subTest(name=name):
                self.refuse('integration/architecture-modularity01/' + name)

    def test_deletion_mode_and_symlink_refused(self):
        path = 'integration/architecture-modularity01/hydraulic_probe.f90'
        self.refuse(path, missing=True)
        blob = self.accepted[path].split()[-1]
        self.refuse(path, mode='100755 blob ' + blob)
        self.refuse(path, mode='120000 blob ' + blob)

    def test_exception_owner_and_test_controls_are_pinned(self):
        for name in ('closure_scope15.py', 'test_literal_scope15.py'):
            with self.subTest(name=name):
                self.refuse('integration/architecture-modularity01/' + name)

    def test_owner_bytes_checked_before_execution(self):
        with self.assertRaises(AssertionError):
            s.load_exception_owner(lambda p: b'raise RuntimeError("must not execute")\n')


if __name__ == '__main__':
    unittest.main()
