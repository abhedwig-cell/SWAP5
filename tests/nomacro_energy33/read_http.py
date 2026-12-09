"""Original HTTP/source/object custody and fresh independent open-volume readback."""
import argparse,hashlib,io,json,pathlib,stat,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy33.run import SOURCES,read_output
from tests.nomacro_energy33.source import BASE,tree
H=lambda b:hashlib.sha256(b).hexdigest()
PINS={'863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'}
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def read(path,sha,producer,artifact,output):
 body=path.read_bytes();assert H(body)==sha;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
 assert len(z.namelist())==len(set(z.namelist()))
 source=json.loads(z.read('SOURCE.json'));assert source['actual_head']==producer and source['baseline']==BASE and source['old_entries_preserved']==22106
 assert not source['old_owners_executed'] and not source['old_owner_HEAD_projected'] and source['excluded_pair_actual_selections']==0
 old,produced=tree(BASE),tree(producer)
 for name,row in old.items():assert produced.get(name)==row,name
 output.mkdir(exist_ok=False,parents=True);output=output.resolve()
 for item in z.infolist():
  name=item.filename;assert '\\' not in name and ':' not in name and not name.startswith('/') and '..' not in pathlib.PurePosixPath(name).parts
  assert not stat.S_ISLNK(item.external_attr>>16)
  if name=='SOURCE.json' or item.is_dir():continue
  assert name.startswith('energy33/');target=output/pathlib.PurePosixPath(name);assert target.resolve().is_relative_to(output)
  target.parent.mkdir(exist_ok=True,parents=True);assert not target.exists();target.write_bytes(z.read(name))
 folder=output/'energy33';build=json.loads((folder/'BUILD.json').read_bytes());original=json.loads((folder/'RESULT.json').read_bytes())
 assert build['actual_source']==original['actual_source']==producer and build['optimization']==original['optimization']
 pin=build['compiler_sha256'];opt=build['optimization'];assert pin in PINS and opt in ['O0','O2'] and '15.2.0' in build['compiler_version']
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fcheck=all','-fno-fast-math','-ffpe-trap=zero,overflow'];assert build['flags']==flags
 assert list(build['sources'])==SOURCES and len(build['invocations'])==5 and set(build['objects'])=={str(i)+'.o' for i in range(4)}
 for name,p in {**build['sources'],**build['methods']}.items():
  b=git('cat-file','blob',producer+':'+name);assert H(b)==p or H(b.replace(b'\n',b'\r\n'))==p,name
  assert b==git('cat-file','blob','HEAD:'+name),name
 for name in SOURCES[:2]+['tests/nomacro_energy13/oracle.py']:assert git('cat-file','blob',BASE+':'+name)==git('cat-file','blob',producer+':'+name)==git('cat-file','blob','HEAD:'+name)
 assert json.loads((folder/'BEFORE_COMPILE.json').read_bytes())=={k:v for k,v in build.items() if k not in ['objects','executable_sha256','invocations','compile_link_seconds']}
 assert json.loads((folder/'INVOCATIONS.json').read_bytes())==build['invocations']
 for i,(name,record) in enumerate(zip(SOURCES,build['invocations'][:4])):
  args=record['argv'];assert record['returncode']==0 and args[1:1+len(flags)]==flags
  at=args.index('-c');assert args[at+1].replace('\\','/').endswith('/'+name) and args[-2]=='-o' and args[-1].replace('\\','/').endswith('/'+str(i)+'.o')
  assert H((folder/(str(i)+'.o')).read_bytes())==build['objects'][str(i)+'.o']
  assert (folder/(str(i)+'.stderr')).read_bytes()==(folder/(str(i)+'.stdout')).read_bytes()==b''
 link=build['invocations'][4];assert link['returncode']==0 and link['argv'][1:1+len(flags)]==flags
 assert [x.replace('\\','/').rsplit('/',1)[-1] for x in link['argv'][1+len(flags):-2]]==[str(i)+'.o' for i in range(4)] and link['argv'][-2]=='-o'
 assert (folder/'link.stderr').read_bytes()==(folder/'link.stdout').read_bytes()==b''
 executable='phase33.exe' if pin.startswith('8635') else 'phase33';assert H((folder/executable).read_bytes())==build['executable_sha256']
 assert json.loads((folder/'EXECUTION.json').read_bytes())['returncode']==0
 # The parser covers all public fields/allocation shapes. Recompute originals
 # without writing any RESULT or executing the retained binary.
 inventory={p.relative_to(folder).as_posix():H(p.read_bytes()) for p in folder.rglob('*') if p.is_file()}
 actual=read_output(folder);actual.update(actual_source=producer,compiler_sha256=pin,optimization=opt)
 assert actual==original and actual['positive_cases']==25 and actual['negative_cases']==26
 assert inventory=={p.relative_to(folder).as_posix():H(p.read_bytes()) for p in folder.rglob('*') if p.is_file()}
 result=dict(status='ORIGINAL_NATIVE_HTTP_OPEN_PHASE_EVERY_PARENT_FULL_ENERGY_INPUT_AND_COMPLETE_RETRY_CUSTODY_PASS',actual_reader_source=git('rev-parse','HEAD').decode().strip(),actual_scientific_source=producer,artifact=str(artifact),archive_sha256=sha,compiler_sha256=pin,optimization=opt,positive_cases=25,negative_cases=26,maximum_full_energy_J_m2=actual['maximum_full_energy_J_m2'],all_original_raw_bytes_unchanged=True,complete_semantic_result_and_input_retry_bytes_exact=True,original_numerical_parent_units_literal=True,application_native_qualified=False,whole_original_snow_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,production_model_executions=0,old_model_periods_repeated=0,excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--path',type=pathlib.Path,required=True);p.add_argument('--sha',required=True);p.add_argument('--producer',required=True);p.add_argument('--artifact',required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.path,a.sha,a.producer,a.artifact,a.output)
