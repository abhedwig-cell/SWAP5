"""Discriminating negative controls for inherited qualification scope."""
import unittest
import source

class SourceGuard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old=source.tree(source.BASE);cls.release=source.tree(source.RELEASE);cls.current=source.tree('HEAD')
    def validate(self,current):source.validate(self.old,self.release,current,lambda n:source.blob('HEAD',n))
    def test_exact_composition(self):self.validate(self.current)
    def test_solver_change_refused(self):
        rows=dict(self.current);name=next(n for n in self.old if n.startswith('src/solver/'));rows[name]='modified'
        with self.assertRaises(AssertionError):self.validate(rows)
    def test_qualified_metadata_change_refused(self):
        rows=dict(self.current);rows['app/hybrid_water/fortran_build.py']='modified'
        with self.assertRaises(AssertionError):self.validate(rows)
    def test_raw_evidence_change_refused(self):
        rows=dict(self.current);rows['integration/release-consolidation01/raw/raw-001.zip']='modified'
        with self.assertRaises(AssertionError):self.validate(rows)
    def test_unknown_addition_refused(self):
        rows=dict(self.current);rows['app/hybrid_water/unqualified_new_physics.py']='modified'
        with self.assertRaises(AssertionError):self.validate(rows)

if __name__=='__main__':unittest.main()
