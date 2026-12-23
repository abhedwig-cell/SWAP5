"""Recompute local scientific books from retained Git bytes without execution."""
import argparse,json,pathlib,sys,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science112.inspect import binding,public,rollback

def run(pin,out):
 assert not out.exists(), 'Preserve every original read result; select a fresh path'
 q=dict(status='BEFORE_INDEPENDENT_LOCAL112_RETAINED_SCIENTIFIC_READ',actual_reader_source=git('rev-parse','HEAD').decode().strip(),pin=pin,model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False,contexts={})
 try:
  a=Archive(pin)
  for opt in ['O0','O2']:
   q['contexts'][opt]=dict(binding=binding(a.read,'local/'+opt+'/build','input-cache',opt),public=public(a.read,'local/'+opt+'/public'),rollback=rollback(a.read,'local/'+opt+'/rollback'))
   print('Independently read '+opt,flush=True)
  q.update(status='INDEPENDENT_RETAINED_LOCAL112_PUBLIC_ENERGY_PRIVATE_RESTORE_AND_LITERAL_PRESERVATION_PASS',actual_logical_members_read=len(a.read_rows))
 except BaseException as e:
  q.update(status='INDEPENDENT_LOCAL112_READER_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e),traceback=traceback.format_exc());raise
 finally:out.write_text(json.dumps(q,indent=2)+'\n')
 print(json.dumps({k:v for k,v in q.items() if k not in ['pin','contexts']}));return q

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--pin',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();run(json.loads(a.pin.read_bytes()),a.output)
