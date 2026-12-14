"""Read-only per-host reuse decision before selecting native execution."""
import argparse,json,pathlib,sys,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science112.native_reuse import survey

def main(out):
 assert not out.exists();q=dict(status='BEFORE_NATIVE112_REUSE_SURVEY',actual_reader_source=git('rev-parse','HEAD').decode().strip(),contexts={},compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False)
 try:
  for host in ['Ubuntu','Windows']:q['contexts'][host]=survey(host);print('Surveyed '+host,flush=True)
  q['status']='NATIVE112_BOTH_HOSTS_ORIGINAL_PROVIDER_SOURCE_COMPILER_INPUT_REUSE_SURVEY_PASS'
 except BaseException as e:q.update(status='NATIVE112_ORIGINAL_REUSE_SURVEY_FAILURE_PRESERVED',exception=type(e).__name__,reason=str(e),traceback=traceback.format_exc());raise
 finally:out.write_text(json.dumps(q,indent=2)+'\n')
 print(q['status'])

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();main(a.output)
