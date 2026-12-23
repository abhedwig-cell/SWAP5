"""Real closed-source eligibility and negative controls for annual emission."""
import subprocess
import unittest
import verify_season_emission11 as emission
import verify_scope


class EmissionScope13(unittest.TestCase):
    def test_exact_current_successor(self):
        changed=subprocess.check_output(['git','diff','--name-only',emission.BASE,'HEAD','--','app/','src/','tools/solute/run_water.py'],cwd=emission.R,text=True).splitlines()
        proof=emission.require_emission_scope(changed)
        self.assertEqual(proof['role'],'EXACT_ARCH16_LITERAL_GUARDED_SUCCESSOR')
        self.assertFalse(proof['historical_inverse_reexecuted'])
        self.assertEqual(proof['closed_source']['proof_method'],'literal_candidate15_tree_plus_exact16_postimage')
        self.assertEqual(proof['closed_source']['dependency_candidate'],verify_scope.DEPENDENCY16)
        self.assertTrue(proof['literal_emitted_source_object_flag_module_library_checks_unchanged'])

    def test_extra_missing_and_duplicate_paths_refused(self):
        paths=sorted({emission.OWNER}|emission.NORMALIZED13_PRODUCTION|emission.COMPACT14_PRODUCTION|emission.ARCH15_PRODUCTION)
        for bad in [sorted(paths+['src/solver/unknown.f90']),paths[:-1],sorted(paths+[paths[0]]),sorted(set(paths)-emission.ARCH15_PRODUCTION)]:
            with self.assertRaises(AssertionError):emission.require_emission_scope(bad)

    def test_every_successor_production_body_remains_closed(self):
        head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=emission.R,text=True).strip()
        now=verify_scope.tree(head)
        read=lambda p:verify_scope.git('show',head+':'+p)
        for path in sorted({emission.OWNER}|emission.NORMALIZED13_PRODUCTION|emission.COMPACT14_PRODUCTION|emission.ARCH15_PRODUCTION):
            with self.subTest(path=path):
                forged=dict(now);body=read(path)+b'\n! altered emitter dependency\n';forged[path]=verify_scope.entry(body)
                with self.assertRaises(AssertionError):
                    verify_scope.validate(forged,lambda p:body if p==path else read(p))


if __name__=='__main__':unittest.main()
