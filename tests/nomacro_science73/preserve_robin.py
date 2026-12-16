"""Current73 literal old72 Robin route, one original34 interval per optimization."""
import argparse,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'app/hybrid_water')]
from fortran_build import closure
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science73.source_scope import check,BASE
from tests.nomacro_science73.prepare_material_input import PIN
def main(output,opt):
 actor=check()['actual_head'];selection=json.loads((ROOT/'tests/nomacro_science73/SELECT_PRESERVATION_V1.json').read_bytes())
 pin=selection['compiler_custody'][opt];archive=RetainedArchive(pin);prefix=selection['compiler_member_prefix_by_optimization'][opt]
 old=json.loads(archive.read(prefix+'BUILD.json'))
 driver='tests/nomacro_science72/original_profile_driver72.f90';assert git('show',actor+':'+driver)==git('show',BASE+':'+driver)
 units,_=closure(driver);paths=[p.relative_to(ROOT).as_posix() for p in units];assert len(paths)==44
 models={p:H(v) for p,v in blobs(actor,paths).items()};output.mkdir(exist_ok=False)
 compiler=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(compiler.read_bytes())==old['compiler_sha256']
 flags=[f for f in old['flags'] if not f.startswith(('-J','-I'))]+['-J'+str(output),'-I'+str(output)]
 env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 report=dict(status='BUILDING',actual_source=actor,optimization=opt,model_source_sha256=models,
  compiler_sha256=H(compiler.read_bytes()),flags=flags,events=[],reused_objects={},retained_compiler_custody=pin,
  original_fixture_literal=True,closed72_owners_executed=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 def run(argv,kind,cwd,limit):
  save();start=time.monotonic()
  try:
   q=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,capture_output=True,timeout=limit)
   stdout,stderr=q.stdout,q.stderr;event=dict(returncode=q.returncode)
  except subprocess.TimeoutExpired as e:stdout,stderr=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=limit)
  (output/(kind+'.stdout')).write_bytes(stdout);(output/(kind+'.stderr')).write_bytes(stderr)
  event.update(kind=kind,command=list(map(str,argv)),seconds=time.monotonic()-start,stdout_sha256=H(stdout),stderr_sha256=H(stderr));report['events'].append(event)
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+kind
  save();assert event['returncode']==0 and not stderr,event
  return stdout
 for name in archive.manifest['files']:
  if name.startswith(prefix) and name.endswith(('.mod','.smod')):(output/Path(name).name).write_bytes(archive.read(name))
 objects=[]
 for i,p in enumerate(paths):
  obj=output/(str(i)+'.o')
  if p==driver:run([compiler,*flags,'-c',ROOT/p,'-o',obj],'compile'+str(i),output,60)
  else:
   assert models[p]==old['model_source_sha256'][p]
   name=prefix+str(list(old['model_source_sha256']).index(p))+'.o';body=archive.read(name);obj.write_bytes(body)
   report['reused_objects'][p]=dict(member=name,sha256=H(body))
  objects.append(obj)
 assert len(report['reused_objects'])==43
 exe=output/'preserve_robin73.exe';run([compiler,*flags,*objects,'-o',exe],'link',output,30);report['executable_sha256']=H(exe.read_bytes())
 retained=RetainedArchive(PIN);rp='science72-original-profile513-'+opt+('-v2' if opt=='O0' else '-v1')+'/compiled/'
 prior=json.loads(retained.read(rp+'BUILD.json'));event=next(e for e in prior['events'] if e['kind']=='model_original_cold')
 identities=event['command'][4:7];assert len(identities)==3 and all(len(i)==64 for i in identities)
 original_input=git('show',BASE+':integration/nomacro-science72/INPUTS/profile513-original.bits')
 assert H(original_input)=='9c4992ffbf9093c7a36ea1791258506f2574133bb83544b339c0bdf236978bb1'
 inp=output/'original.bits';inp.write_bytes(original_input)
 before=retained.read(rp+'original/checkpoint.bin');accepted=retained.read(rp+'original/hot/accepted.bin')
 checkpoint=output/'checkpoint.bin';checkpoint.write_bytes(before);terminal=output/'expected-accepted.bin';terminal.write_bytes(accepted)
 case=output/'cold';case.mkdir()
 stdout=run([exe,'cold',inp,checkpoint,*identities,terminal,'none'],'model_original_cold',case,120)
 assert stdout==retained.read(rp+'model_original_cold.stdout'),'old72 complete measured stdout changed'
 assert (case/'before.bin').read_bytes()==before
 assert (case/'accepted.bin').read_bytes()==(case/'terminal-cold.bin').read_bytes()==accepted
 report.update(status='CURRENT73_OLD72_ORIGINAL34_ROBIN_FULL_BYTES_PRESERVED',actual_compiles=1,actual_links=1,
  actual_model_processes=1,original_all_measured_stdout_literal=True,original_full_before_accepted_and_cold_native_literal=True,
  original_before_sha256=H(before),original_accepted_sha256=H(accepted),retained_original_custody=PIN,
  exact_compiler_member_locators=archive.read_rows,exact_original_member_locators=retained.read_rows)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 save();print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_model_processes']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True)
 a=p.parse_args();main(a.output.resolve(),a.optimization)
