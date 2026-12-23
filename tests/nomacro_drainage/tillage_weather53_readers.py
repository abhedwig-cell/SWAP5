"""One actual-host archive campaign; no compilation or historical model replay."""
from pathlib import Path
import argparse,json,os,subprocess,time,traceback
import tillage_weather53_windows_science as windows
import tillage_weather53_portable_science as ubuntu
import tillage_weather53_original_science as original
import tillage_weather53_ci_custody as ci
from tillage_weather53_source_inheritance import audit as source
from tillage_weather53_parent_admission import parent_admission
from user_scope52_inputs import audit as exclusion
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]


def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 q=dict(status='RUNNING_HOURLY53_CURRENT_ARCHIVE_READER_CAMPAIGN',actual_reader_source=head,actual_platform=os.name,model_executions=0,compiler_executions=0,original_qualified_model_periods_reexecuted=0);start=time.perf_counter()
 try:
  q['reviewed_source_inverse']=source();q['Windows']=windows.audit();q['Ubuntu']=ubuntu.audit()
  proof=GitArchiveSource(R,head);q['original']=original.audit(proof);q['CI']=ci.audit(proof);q['parent52']=parent_admission(head);q['explicit_user_exclusion']=exclusion(proof)
  counts={key:sum(value[key] for value in [q['Windows'],q['Ubuntu']]) for key in ['actual_primary_days','exact_cold_windows','compiled_refusals','genuine_compiled','public_endpoints','early_refusals']}
  assert counts==dict(actual_primary_days=420,exact_cold_windows=96,compiled_refusals=552,genuine_compiled=48,public_endpoints=48,early_refusals=264)
  q.update(status='TWELVE_ACTUAL_HOURLY53_CONTEXTS_DUAL_HOST_ARCHIVES_LAWS_NATIVE_PUBLIC_SOURCE_CI_PARENT_AND_USER_SCOPE_PASS',counts=counts,canonical_admission=False)
 except Exception as error:q.update(status='FAILED_HOURLY53_CURRENT_ARCHIVE_READER_CAMPAIGN',error=repr(error),traceback=traceback.format_exc());raise
 finally:
  q['seconds']=time.perf_counter()-start;assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()==head
  (a.output/'READERS.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'],head,flush=True)


if __name__=='__main__':main()
