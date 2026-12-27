"""Verify exact matrix-zone native view, A7 and A8 mechanical relocation evidence."""
import argparse
import hashlib
import json
from pathlib import Path
BASE='d1662146c30913a5d80854abdca4a162e45a5677'
BASE_SOURCE='f4b9526aa7ae19f4ca127ea43ae388df70763e73'
CAND='b892c8252f7c869ddb07b5d47fcea2c424ea2fa8'
NEW='src/runtime/mod_macropore_matrix_zone_view.f90'
CHANGED={'src/runtime/mod_macropore_standard_rate_adapter.f90','src/runtime/mod_ppa_wu05a16_inner_macropore_provider.f90','src/runtime/mod_macropore_single_column_runtime.f90'}
TAGS=['baseline-O0','baseline-O2','candidate-O0','candidate-O2']

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def keys(x):return [{k:r[k]for k in ['driver','mode','returncode','censored','stdout','stderr']}for r in x['drivers']]
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();d=a.root.resolve()
 direct=d/'zone-standalone-test/O0/stdout';stderr=d/'zone-standalone-test/O0/stderr';assert direct.read_bytes()==(d/'zone-standalone-test/O2/stdout').read_bytes() and stderr.read_bytes()==(d/'zone-standalone-test/O2/stderr').read_bytes()
 lines=direct.read_text().splitlines();assert len(lines)==67 and sum(x.startswith('PASS ')for x in lines)==51 and sum(x.startswith('SAT ')for x in lines)==9 and sum(x.startswith('PERCH ')for x in lines)==6 and lines[-1]=='MATRIX_ZONE_VIEW_STANDALONE_OWNER_PASS'
 a7={}; native={};compat={};first_a7=None;first_macro=None
 for tag in TAGS:
  role,opt=tag.split('-');baseline=role=='baseline';folder=d/('salt-macro-'+opt if baseline else 'zone-macro-'+opt)
  r=read(folder/'REPORT.json');assert r['status']=='ALL_PASS' and r['source_head']==(BASE_SOURCE if baseline else CAND)
  assert 'GNU Fortran (Debian 14.2.0-19) 14.2.0' in r['compiler_version']
  report=folder/('ADDITIONAL_salt_a7_candidate.json' if baseline else 'ADDITIONAL_zone_a7_candidate.json');q=read(report)
  assert q['source_head']==(BASE_SOURCE if baseline else CAND) and q['link']['returncode']==0 and q['run']['returncode']==0
  assert q['source_dependencies_rechecked']==r['source_sha256'];assert q['object_dependencies_rechecked']==r['object_sha256']
  assert 'PPA_WU05E_FMR_SALT_DISCARD_REPLAY_COMMIT_RESTART=PASS_TEST_ONLY' in q['run']['stdout']
  assert 'PPA_WU05E_SALT_ADAPTIVE_RETRY|TEMP_REJ=3|SOLVER_REJ=0|COMPLETED=T' in q['run']['stdout']
  assert 'PPA_WU05A7_REAL_RICHARDS_RUNTIME=PASS' in q['run']['stdout']
  if first_a7 is None:first_a7=(q['run']['stdout'],q['run']['stderr'])
  assert (q['run']['stdout'],q['run']['stderr'])==first_a7,tag
  macro=keys(r);assert len(macro)==2 and all(x['returncode']==0 and not x['censored']for x in macro)
  if first_macro is None:first_macro=macro
  assert macro==first_macro,tag
  assert (folder/'zone_view_compat.stdout').read_bytes()==direct.read_bytes()
  assert (folder/'zone_view_compat.stderr').read_bytes()==stderr.read_bytes()
  a7[tag]={'report_sha256':sha(report),'source_head':q['source_head'],'additional_compiles':len(q['additional_compiles'])}
  native[tag]={'report_sha256':sha(folder/'REPORT.json'),'compiled_sources':r['shared_source_count'],'verified_reused_sources':r.get('reused_shared_compile_count',0),'source_head':r['source_head']}
  compat[tag]={'stdout_sha256':sha(folder/'zone_view_compat.stdout')}
  if not baseline:
   assert r['shared_source_count']==182 and r['reused_shared_compile_count']==178
   actual={e['label'].split(':',1)[1]for e in r['events']if e['label'].startswith('compile:')}
   assert actual=={Path(x).name for x in CHANGED|{NEW}}
 for opt in ['O0','O2']:
  old=read(d/('salt-macro-'+opt)/'REPORT.json')['source_sha256'];new=read(d/('zone-macro-'+opt)/'REPORT.json')['source_sha256']
  assert set(new)-set(old)=={NEW} and not set(old)-set(new) and {k for k in old if old[k]!=new[k]}==CHANGED
 out={'status':'BOUNDED_MATRIX_ZONE_RELOCATION_EXACT','baseline':BASE,'baseline_native_source':BASE_SOURCE,'candidate':CAND,
      'standalone_stdout_sha256':sha(direct),'standalone_assertions':51,'sat_rows':9,'perched_rows':6,'compatibility':compat,'macro':native,'real_macro_salt_a7':a7,
      'a7_stdout_sha256':hashlib.sha256(first_a7[0].encode()).hexdigest(),'a7_stdout_bytes':len(first_a7[0].encode()),
      'scope_note':'Retained source-identical prior baseline A7/A8 native evidence; fresh candidate A7/A8 native runs, exact raw stdout/stderr. Existing macro rate equations and tolerances unchanged. Historical scope HOLD.'}
 a.output.write_text(json.dumps(out,indent=2)+'\n');print(out['status'])
if __name__=='__main__':main()
