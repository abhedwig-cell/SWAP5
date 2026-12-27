"""Verify exact standalone, native macro and matrix-salt boundary relocation evidence."""
import argparse
import hashlib
import json
from pathlib import Path

BASE='7740662e80dbbd609c53206c3492851f9a2aabeb'
CAND='f4b9526aa7ae19f4ca127ea43ae388df70763e73'
PRIOR='cb9d8dad9db59dcebe2423ead59a5f8a6c81bfb6'
OLD='src/runtime/mod_fmr_serialized_reference_backend.f90'
BOOT='src/runtime/mod_fmr_production_application_bootstrap.f90'
NEW='src/runtime/mod_fmr_salt_boundary_forcing_contract.f90'
TAGS=['baseline-O0','baseline-O2','candidate-O0','candidate-O2']

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def keys(x):return {r['driver']:{k:r[k]for k in ['driver','mode','returncode','censored','stdout','stderr']}for r in x['drivers'] if r['driver']in ['macro','macro_switch_supported']}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();d=a.root.resolve()
 direct=d/'salt-standalone-test/O0/stdout';assert direct.read_bytes()==(d/'salt-standalone-test/O2/stdout').read_bytes()
 assert (d/'salt-standalone-test/O0/stderr').read_bytes()==(d/'salt-standalone-test/O2/stderr').read_bytes()
 assert len(direct.read_text().splitlines())==30 and direct.read_text().splitlines()[-1]=='SALT_BOUNDARY_STANDALONE_OWNER_PASS'
 a7={}; native={}; mixed={}; controls={}; first_a7=None;first_macro=None;first_mixed=None
 # Exact unchanged physical expression behind the original warning. Preserve
 # warning message and count; normalize only the precise actor path/line header.
 for tree,line in [('repo_salt_baseline',601),('repo',602)]:
  assert (d/tree/BOOT).read_text().splitlines()[line-1].strip()=='if (.not. int64_values_unique(config%tiles%tile_id)) return'
 for tag in TAGS:
  role,opt=tag.split('-');baseline=role=='baseline';folder=d/('candidate-'+opt if baseline else 'salt-macro-'+opt)
  r=read(folder/'REPORT.json');assert r['status']=='ALL_PASS' and r['source_head']==(PRIOR if baseline else CAND)
  report=folder/('ADDITIONAL_salt_a7_baseline.json' if baseline else 'ADDITIONAL_salt_a7_candidate.json');q=read(report)
  assert q['source_head']==(BASE if baseline else CAND) and q['link']['returncode']==0 and q['run']['returncode']==0
  assert q['source_dependencies_rechecked']==r['source_sha256'];assert q['object_dependencies_rechecked']==r['object_sha256']
  assert 'PPA_WU05E_FMR_SALT_DISCARD_REPLAY_COMMIT_RESTART=PASS_TEST_ONLY' in q['run']['stdout']
  assert 'PPA_WU05E_SALT_ADAPTIVE_RETRY|TEMP_REJ=3|SOLVER_REJ=0|COMPLETED=T' in q['run']['stdout']
  assert 'PPA_WU05E_FMR_SALT_INTERVAL_RECEIPTS=PASS_TEST_ONLY' in q['run']['stdout']
  if first_a7 is None:first_a7=(q['run']['stdout'],q['run']['stderr'])
  assert (q['run']['stdout'],q['run']['stderr'])==first_a7,tag
  macro=keys(r);assert len(macro)==2 and all(x['returncode']==0 and not x['censored']for x in macro.values())
  if first_macro is None:first_macro=macro
  assert macro==first_macro,tag
  assert (folder/'salt_boundary_compat.stdout').read_bytes()==direct.read_bytes()
  assert (folder/'salt_boundary_compat.stderr').read_bytes()==(d/'salt-standalone-test/O0/stderr').read_bytes()
  a7[tag]={'report_sha256':sha(report),'source_head':q['source_head'],'additional_compiles':len(q['additional_compiles'])}
  native[tag]={'report_sha256':sha(folder/'REPORT.json'),'compiled_sources':r['shared_source_count'],'verified_reused_sources':r.get('reused_shared_compile_count',0),'source_head':r['source_head']}
  c=d/('salt-'+tag+'.json');z=read(c);assert z['status']=='LOCAL_MATRIX_SALT_MIXED_GATES_PASS_NOT_ADMITTED'
  assert z['tested_postimage']==(BASE if baseline else CAND) and '14.2.0' in z['compiler']
  assert z['transport_variant']=='original-upwind' and z['compensation_method']=='jarvis'
  w=z['runs'][opt];raw=w['tests/physics/test_ppa_wu05e_mixed_salt.f90'];header=f'At line {601 if baseline else 602} of file {d/("repo_salt_baseline" if baseline else "repo")/BOOT}'
  count=0; normalized=[]
  for i,s in enumerate(raw):
   if s==header:
    assert raw[i+1]=='Fortran runtime warning: An array temporary was created'
    s='UNCHANGED ARRAY TEMPORARY PROVENANCE: int64_values_unique(config%tiles%tile_id)';count+=1
   normalized.append(s)
  compare={**w,'tests/physics/test_ppa_wu05e_mixed_salt.f90':normalized}
  if first_mixed is None:first_mixed=compare
  assert compare==first_mixed,tag
  mixed[tag]={'report_sha256':sha(c),'physical_sha256':w['fresh_process_physical_sha256'],'array_temporary_provenance_headers':count,'compiled_source_hashes':len(z['source_sha256'])}
  controls[tag]={'compat_stdout_sha256':sha(folder/'salt_boundary_compat.stdout')}
 for opt in ['O0','O2']:
  x=read(d/('candidate-'+opt)/'REPORT.json')['source_sha256'];y=read(d/('salt-macro-'+opt)/'REPORT.json')['source_sha256']
  assert set(y)-set(x)=={NEW} and {k for k in x.keys()&y.keys()if x[k]!=y[k]}=={OLD}
  old=read(d/('salt-baseline-'+opt+'.json'))['source_sha256'];new=read(d/('salt-candidate-'+opt+'.json'))['source_sha256']
  assert set(new)-set(old)=={NEW} and not set(old)-set(new) and {k for k in old if old[k]!=new[k]}=={OLD,BOOT}
 out={'status':'BOUNDED_SALT_BOUNDARY_RELOCATION_EXACT','baseline':BASE,'candidate':CAND,'previous_native_source':PRIOR,
  'standalone_stdout_sha256':sha(direct),'compatibility':controls,'macro':native,'real_macro_salt_a7':a7,
  'a7_stdout_sha256':hashlib.sha256(first_a7[0].encode()).hexdigest(),'matrix_mixed_salt':mixed,
  'scope_note':'Exact native scientific output; ordinary matrix runner raw actor path/line warning headers separately retained, only those precise headers normalized after proving unchanged expression. Actual restart hashes exact. Historical scope HOLD.'}
 a.output.write_text(json.dumps(out,indent=2)+'\n');print(out['status'])
if __name__=='__main__':main()
