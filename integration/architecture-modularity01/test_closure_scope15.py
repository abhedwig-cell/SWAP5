"""Actual mutated source maps and byte readers, without compiler/model calls."""
import unittest
import verify_scope as s
import closure_scope15 as c


class Closure15(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.head = s.git('rev-parse', 'HEAD').decode().strip()
        cls.accepted = s.tree(cls.head)

    def read(self, path):
        return s.git('show', self.head + ':' + path)

    def test_exact_persisted_postimage(self):
        s.validate(dict(self.accepted), self.read)

    def test_each_changed_production_or_recipe_refuses_mutation(self):
        for path in sorted(c.MODIFIED | c.NEW | c.QUALIFICATION):
            with self.subTest(path=path):
                body = self.read(path) + b'\nactual unqualified mutation\n'
                candidate = dict(self.accepted)
                candidate[path] = s.entry(body)
                with self.assertRaises(AssertionError):
                    s.validate(candidate, lambda p: body if p == path else self.read(p))

    def test_reader_and_tree_must_both_match(self):
        path = 'src/runtime/mod_fmr_parallel_worker_pool.f90'
        with self.assertRaises(AssertionError):
            s.validate(dict(self.accepted), lambda p: b'wrong loaded bytes' if p == path else self.read(p))

    def test_missing_shared_implementation_refused(self):
        candidate = dict(self.accepted)
        del candidate['src/runtime/mod_fmr_parallel_pool_publication.f90']
        with self.assertRaises(AssertionError):
            s.validate(candidate, self.read)

    def test_unrelated_physical_change_still_refused(self):
        path = 'src/legacy/b1_10_port/headcalc.f90'
        body = self.read(path) + b'\nchanged equation\n'
        candidate = dict(self.accepted)
        candidate[path] = s.entry(body)
        with self.assertRaises(AssertionError):
            s.validate(candidate, lambda p: body if p == path else self.read(p))


if __name__ == '__main__':
    unittest.main()
