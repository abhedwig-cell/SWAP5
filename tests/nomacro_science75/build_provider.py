"""Small real fixed-ice seam, exact two-object reuse, no HeadCalc/model period."""
import argparse,json,os,pathlib,re,subprocess,time
R=pathlib.Path(__file__).resolve().parents[2]
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
BASE='2e7197bde90af1c3e4cb6f728d56925e8b313fb5'
PIN=dict(data='845c9c95b3fc2a96533177536412e694e463272d',path='integration/nomacro-science74/RAW/SCIENCE74_LOCAL_MULTISTEP_MATERIAL_ENERGY_V1.zip',sha256='703af998fe398332bc0502d1a64b818a4d6012d3cbfe92ebd21e0edea01afe8f')
def main(output,opt):
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 changed=git('diff','--name-only',BASE,actual).decode().splitlines();assert all(p.startswith(('tests/nomacro_science75/','integration/nomacro-science75/')) or p=='src/solver/mod_frozen_liquid_hydraulics75.f90' for p in changed)
 selection=json.loads(git('show',actual+':tests/nomacro_science75/SELECT_PROVIDER_V1.json'));paths=selection['closure'];assert len(paths)==4
 source=blobs(actual,paths);models={p:H(v) for p,v in source.items()}
 assert all(not re.search(rb'(?i)\bcall\s+headcalc\b',b) for b in source.values())
 ar=RetainedArchive(PIN);prefix='local-'+opt+'/';old=json.loads(ar.read(prefix+'BUILD.json'))
 assert old['status']=='MULTISTEP74_EXECUTED_INDEPENDENT_READ_PENDING' and old['actual_source']=='f53b571332b88d009ec3abbd396d6f2ae1292d32'
 for p in paths[:2]:assert models[p]==old['production_sources'][p]==H(git('show',BASE+':'+p))
 compiler=pathlib.Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(compiler.read_bytes())==old['compiler_sha256']
 runtime={n:H((compiler.parent/n).read_bytes()) for n in old['adjacent_GNU_runtime_files']};assert runtime==old['adjacent_GNU_runtime_files']
 assert not output.exists();output.mkdir()
 flags=[f for f in old['flags'] if not f.startswith(('-J','-I'))]+['-J'+str(output),'-I'+str(output)]
 report=dict(status='BUILDING',actual_source=actual,optimization=opt,closure=paths,source_sha256=models,flags=flags,compiler_sha256=old['compiler_sha256'],adjacent_GNU_runtime_files=runtime,retained_provider=PIN,events=[],reused_objects={},actual_compiles=0,actual_links=0,actual_component_processes=0,actual_Reference_model_steps=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 save()
 for name in ['mod_soil_water_solver_contract.mod','mod_b110_default_mvg_provider.mod','mod_b111_analytical_hydraulic_provider.mod']:(output/name).write_bytes(ar.read(prefix+name))
 objects=[]
 for j,p in enumerate(paths[:2]):
  b=ar.read(prefix+str(j)+'.o');target=output/(str(j)+'.o');target.write_bytes(b);objects.append(target);report['reused_objects'][p]=dict(member=prefix+str(j)+'.o',sha256=H(b))
 env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'}
 def run(argv,kind,limit):
  save();start=time.monotonic()
  try:q=subprocess.run(list(map(str,argv)),cwd=output,env=env,capture_output=True,timeout=limit);out,err=q.stdout,q.stderr;event=dict(returncode=q.returncode)
  except subprocess.TimeoutExpired as e:out,err=e.stdout or b'',e.stderr or b'';event=dict(returncode=None,censored_timeout_seconds=limit)
  (output/(kind+'.stdout')).write_bytes(out);(output/(kind+'.stderr')).write_bytes(err)
  event.update(kind=kind,command=list(map(str,argv)),seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err),actual_source=actual);report['events'].append(event)
  if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+kind
  save();assert event['returncode']==0,event
 for j,p in enumerate(paths[2:],2):
  assert (R/p).read_bytes().replace(b'\r\n',b'\n')==source[p];obj=output/(str(j)+'.o');run([compiler,*flags,'-c',R/p,'-o',obj],'compile'+str(j),60);report['actual_compiles']+=1;objects.append(obj)
 exe=output/'provider75.exe';run([compiler,*flags,*objects,'-o',exe],'link',30);report['actual_links']=1;report['executable_sha256']=H(exe.read_bytes())
 report['actual_component_processes']=1;save();run([exe],'component',30)
 (output/'COMPILER_INPUT_CUSTODY.json').write_text(json.dumps(dict(pin=PIN,exact_read_members=ar.read_rows),indent=2)+'\n')
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 report['status']='FIXED_ICE_PROVIDER_COMPONENT_EXECUTED_INDEPENDENT_READ_PENDING';save();print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_component_processes','actual_Reference_model_steps']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args();main(a.output.resolve(),a.optimization)
