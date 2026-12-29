"""Finite16 refusals and actual immutable15 proof; never project current HEAD."""
import unittest
import hashlib
import types
import verify_scope as s
class LiteralScope16(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.head=s.git('rev-parse','HEAD').decode().strip();cls.now=s.tree(cls.head)
 def read(self,path):return s.git('show',self.head+':'+path)
 def refuse(self,path,body=b'changed16\n',missing=False,mode=None):
  forged=dict(self.now)
  if missing:del forged[path]
  else:forged[path]=mode or s.entry(body)
  with self.assertRaises(AssertionError):s.validate16(forged,lambda p:body if p==path else self.read(p))
 def test_actual_current_postimage_and_honest_dependency(self):
  proof=s.validate16(dict(self.now),self.read)
  self.assertEqual(proof['proof_method'],'literal_candidate15_tree_plus_exact16_postimage')
  self.assertEqual(proof['dependency_candidate'],s.DEPENDENCY16)
  self.assertFalse(proof['dependency_canonical_admission_claim'])
  self.assertFalse(proof['historical_inverse_reexecuted']);self.assertFalse(proof['HEAD_projected'])
 def test_live_generic_validate_dispatches16(self):
  proof=s.validate(dict(self.now),self.read)
  self.assertEqual(proof['proof_method'],'literal_candidate15_tree_plus_exact16_postimage')
 def test_actual_immutable15_guard_and_literal_tree(self):
  legacy=s.load_frozen15();baseline=s.tree(s.DEPENDENCY16)
  proof=legacy.validate(baseline,lambda p:s.git('show',s.DEPENDENCY16+':'+p))
  self.assertEqual(proof['proof_method'],'literal_canonical_tree_plus_exact15_postimage')
  self.assertFalse(proof['historical_inverse_reexecuted'])
 def test_every_operational16_body_refused(self):
  owner=s.load_exception_owner16(self.read)
  for path in sorted(owner.MODIFIED|owner.NEW):
   with self.subTest(path=path):self.refuse(path)
 def test_old_closed15_source_and_evidence_refused(self):
  for path in ('app/hybrid_water/compact_module_state14.py','integration/architecture-modularity01/ROOT_OWNER_NEXT15.md','integration/architecture-modularity01/closure_scope15.py','integration/architecture-modularity01/test_literal_scope15.py'):
   with self.subTest(path=path):self.refuse(path)
 def test_unknown_paths_no_prefix_or_extension_waiver(self):
  for path in ('integration/architecture-modularity01/unknown16.py','integration/architecture-modularity01/unknown16.json','integration/architecture-modularity01/unknown16.zip','src/runtime/unknown16.f90'):
   with self.subTest(path=path):self.refuse(path)
 def test_deletion_mode_and_symlink_refused(self):
  path='app/hybrid_water/daily_host.py';self.refuse(path,missing=True)
  blob=self.now[path].split()[-1]
  for mode in ('100755','120000'):self.refuse(path,mode=mode+' blob '+blob)
 def test_owner_and_control_pins_refused(self):
  self.refuse(s.OWNER16);self.refuse(s.TEST16)
 def test_owner_checked_before_execution(self):
  with self.assertRaises(AssertionError):s.load_exception_owner16(lambda p:b'raise RuntimeError("never execute")\n')
 def test_unchanged_tree_altered_operational_reader_refused(self):
  path='app/hybrid_water/private_process_state10.py'
  with self.assertRaises(AssertionError):
   s.validate16(dict(self.now),lambda p:self.read(p)+b'\n# reader drift\n'if p==path else self.read(p))
 def test_inherited15_operational_reader_drift_refused(self):
  for path in ('src/runtime/mod_fmr_parallel_worker_pool.f90',
               'src/legacy/b1_10_port/headcalc.f90',
               'integration/architecture-modularity01/crop15_joint_prepare.py'):
   with self.subTest(path=path),self.assertRaises(AssertionError):
    s.validate(dict(self.now),lambda p:self.read(p)+b'\n! old reader drift\n'if p==path else self.read(p))
 def test_trusted_entrypoint_mode_and_type_remain_literal(self):
  path=s.PREFIX+'verify_scope.py';blob=self.now[path].split()[-1]
  for mode in ('100755','120000'):
   with self.subTest(mode=mode):self.refuse(path,mode=mode+' blob '+blob)
 def test_current_emission_caller_truthful16_method(self):
  import verify_season_emission11 as emission
  changed=s.git('diff','--name-only',emission.BASE,'HEAD','--','app/','src/','tools/solute/run_water.py').decode().splitlines()
  proof=emission.require_emission_scope(changed)
  self.assertEqual(proof['role'],'EXACT_ARCH16_LITERAL_GUARDED_SUCCESSOR')
  self.assertEqual(proof['closed_source']['proof_method'],'literal_candidate15_tree_plus_exact16_postimage')
def load_tests(loader,tests,pattern):
 # Reuse the unchanged actual15 negative-control methods against their actual
 # immutable actor. Explicit actor binding replaces only setUpClass; no Git
 # query, HEAD value, reader result or original success assertion is rewritten.
 body=s.git('show',s.DEPENDENCY16+':'+s.PREFIX+'test_literal_scope15.py')
 assert hashlib.sha256(body).hexdigest()=='0ae845f6df685ffd31e1355121867b39e8c81739cf2bbfacf013af738a27790b'
 old=types.ModuleType('actual_immutable15_control_methods')
 old.__file__=str(s.R/s.PREFIX/'test_literal_scope15.py')
 exec(compile(body,old.__file__,'exec'),old.__dict__)
 old.s=s.load_frozen15()
 class ActualImmutable15Controls(old.LiteralScope15):
  @classmethod
  def setUpClass(cls):
   cls.head=s.DEPENDENCY16;cls.accepted=old.s.tree(cls.head)
 tests.addTests(loader.loadTestsFromTestCase(ActualImmutable15Controls))
 return tests
if __name__=='__main__':unittest.main()
