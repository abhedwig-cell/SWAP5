"""Finite reviewed16 overlay on the actual frozen15 dependency candidate.

This verifies source custody, not canonical admission of either candidate.
"""
BASE='4bbb3962eca3918bc0ace509a92831c52436ee42'
BASE_TREE='5980aa3b3d9fda45c6a2fcf8664faef9303da8d7'
IMPLEMENTATION='e3a183d79ffcb05d7e7eaeee12cda7f31a801eb6'
P='integration/architecture-modularity01/'
ENTRY=P+'verify_scope.py';OWNER=P+'closure_scope16.py';TEST=P+'test_literal_scope16.py'
MODIFIED={
 '.github/workflows/joint-rc1-admission.yml',
 'app/hybrid_water/daily_host.py','app/hybrid_water/private_process_state10.py','tools/solute/run_water.py',
 P+'private_external_transactions10.py',P+'run_private_process10.py',P+'verify_season_emission11.py',
 P+'test_season_emission_scope13.py',
}
NEW={P+n for n in (
 'SHARED_SLICE16_CONTRACT.md','SHARED_SLICE16_LINUX_CONTRACT.md','SHARED_SLICE16_CUSTODY.json','SHARED_SLICE16_RAW.json','SHARED_SLICE16_RAW_001.zip','SHARED_SLICE16_STATUS.md',
 'shared_slice16_bind.py','shared_slice16_compare.py','shared_slice16_probe.f90','shared_slice16_probe.py','shared_slice16_probe_cold.f90','shared_slice16_seed.py',
 'shared_slice16_platform.py',
)}
NEW.add('.github/workflows/architecture-shared-slice16.yml')
# Workflow and final evidence paths are added explicitly by the reviewing root;
# this list never permits an arbitrary filename, extension or directory prefix.
def validate(now,read,tree,entry,git,controls,legacy_validate,legacy_operational):
 assert len(IMPLEMENTATION)==40,'Unpinned16 implementation'
 assert git('rev-parse',BASE+'^{tree}').decode().strip()==BASE_TREE
 baseline=tree(BASE)
 inherited=legacy_validate(baseline,lambda p:git('show',BASE+':'+p))
 assert inherited['proof_method']=='literal_canonical_tree_plus_exact15_postimage'
 assert inherited['historical_inverse_reexecuted']is False
 assert set(controls)=={OWNER,TEST}
 assert MODIFIED<=baseline.keys()and not NEW.intersection(baseline)
 assert not(MODIFIED&NEW)
 expected=dict(baseline);accepted=tree(IMPLEMENTATION)
 for path in MODIFIED|NEW:expected[path]=accepted[path]
 expected.update(controls)
 assert set(now)==set(expected),('Uncontracted16 addition/deletion',sorted(set(now)^set(expected)))
 for path,prior in expected.items():
  if path==ENTRY:assert now[path].startswith('100644 blob '),'Invalid trusted16 entrypoint'
  else:assert now[path]==prior,('Changed literal15 dependency or pinned16 postimage',path)
 # Tree inheritance alone must not replace the original operational reader
 # contract: validate the live reader for every authenticated15 operational
 # entry as well, including those unchanged by16.
 assert set(legacy_operational)<=baseline.keys()
 for path in sorted(MODIFIED|NEW|set(controls)|set(legacy_operational)|{ENTRY}):
  assert entry(read(path))==now[path],('Reader/tree16 mismatch',path)
 return dict(status='LITERAL_DEPENDENCY15_AND_FINITE_REVIEWED16_SOURCE_BOUND',proof_method='literal_candidate15_tree_plus_exact16_postimage',dependency_candidate=BASE,dependency_tree=BASE_TREE,dependency_canonical_admission_claim=False,inherited15_proof=inherited,literal_baseline_entries=len(baseline),exact16_postimage=IMPLEMENTATION,changed16_paths=sorted(MODIFIED),new16_paths=sorted(NEW),historical_inverse_reexecuted=False,HEAD_projected=False,compiler_calls_by_source_guard=0,model_calls_by_source_guard=0,canonical_admission_granted_by_this_source_guard=False)
