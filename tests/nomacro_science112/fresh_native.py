"""Independently recompute complete native112 books from original HTTP bytes."""
import argparse,io,json,pathlib,sys,traceback,zipfile
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science112.inspect import binding,public,rollback,same

def inspect(read,head):
 q=json.loads(read('NATIVE112.json'));assert q['actual_source']==head and q['status']=='NATIVE112_CURRENT_HOST_O0_O2_DECLARED_PUBLIC_ENERGY_NATIVE_LITERAL_PRESERVATION_PRIVATE_B1_EXPORT_OWNER_OLD_CALLER_AND_PENDING_WITNESS_PASS' and q['original_E26_periods_reexecuted']==0
 reports={};controls=[]
 for opt in ['O0','O2']:
  prefix=opt+'/rollback';fresh=dict(binding=binding(read,opt+'/build','input-cache',opt),public=public(read,opt+'/public'),rollback=rollback(read,prefix));assert same(fresh,q['contexts'][opt]) and same(fresh,json.loads(read(opt+'/FRESH_NATIVE112.json'))),('Original native science book changed',opt)
  witness=read(prefix+'/pending-no-restore-witness/refuse-pending-export/PRIVATE_PENDING_AFTER.bin');target=prefix+'/selected-private/refuse-pending-export/PRIVATE_PENDING_AFTER.bin';assert witness!=read(target)
  def without_restore(name):return witness if name==target else read(name)
  try:rollback(without_restore,prefix)
  except AssertionError:controls.append(dict(optimization=opt,role='ACTUAL_TEST_ONLY_OMITTED_RESTORE_PENDING_BYTES_REFUSED_AS_PRODUCTION_PRIVATE_ROLLBACK',actual_witness_sha256=H(witness),rejected=True))
  else:raise AssertionError('Independent private reader accepts real omitted-restore witness as restored production state')
  reports[opt]=fresh
 return dict(actual_original_native_source=head,contexts=reports,actual_omitted_restore_reader_controls=controls,model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False)

def run(http_directory,out):
 assert not out.exists();custody=json.loads((http_directory/'ORIGINAL_HTTP_CUSTODY112.json').read_bytes());head=custody['actual_source'];assert custody['actual_conclusion']=='success' and len(custody['original_HTTPs'])==2
 result=dict(status='BEFORE_INDEPENDENT_ORIGINAL_NATIVE112_SCIENTIFIC_READ',actual_reader_source=git('rev-parse','HEAD').decode().strip(),original_custody=custody,hosts={},model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED')
 try:
  for row in custody['original_HTTPs']:
   body=(http_directory/(str(row['artifact'])+'.zip')).read_bytes();assert len(body)==row['bytes'] and H(body)==row['sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
   index=json.loads((http_directory/(str(row['artifact'])+'-MEMBERS.json')).read_bytes());assert len(index)==row['members']
   for name,expected in index.items():raw=z.read(name);assert len(raw)==expected['bytes'] and H(raw)==expected['sha256']
   host='Windows' if 'windows' in row['name'] else 'Ubuntu';assert host not in result['hosts'];result['hosts'][host]=inspect(z.read,head);print('Independently re-read native112 '+host,flush=True)
  assert set(result['hosts'])=={'Windows','Ubuntu'};result.update(status='INDEPENDENT_ORIGINAL_NATIVE112_FOUR_PROFILE_DECLARED_ENERGY_PRIVATE_B1_EXPORT_OWNER_OLD_CALLER_PENDING_WITNESS_AND_COLD_PASS',actual_profiles=4,actual_omitted_restore_reader_controls=4)
 except BaseException as e:result.update(status='INDEPENDENT_NATIVE112_READER_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e),traceback=traceback.format_exc());raise
 finally:out.write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:v for k,v in result.items() if k not in ['original_custody','hosts']}));return result

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--http-directory',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();run(a.http_directory,a.output)
