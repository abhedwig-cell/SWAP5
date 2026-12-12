"""One newly selected scalar-domain component; reuse current unchanged scalar objects."""
import argparse,json,os,subprocess,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science81.build_scalar81 import R,scope
def main(output,scalar):
 actor=scope();b=json.loads((scalar/'BUILD.json').read_bytes());assert b['status']=='COLD_SCALAR81_EXECUTED_INDEPENDENT_READ_PENDING'
 assert {p:H(v) for p,v in blobs(actor,b['source_sha256']).items()}==b['source_sha256']
 path='tests/nomacro_science81/scalar_domain_guard81.f90';assert (R/path).read_bytes().replace(b'\r\n',b'\n')==git('show',actor+':'+path)
 assert output.is_dir() and not list(output.iterdir())
 fc=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(fc.read_bytes())==b['compiler_sha256'];flags=b['flags'];objects=[scalar/(str(j)+'.o') for j in range(9)]+[scalar/'scalar81.o']
 assert all(p.is_file() for p in objects)
 report=dict(status='BUILDING_DOMAIN_COMPONENT81',actual_source=actor,optimization=b['optimization'],scalar_producer=b['actual_source'],scalar_build_sha256=H((scalar/'BUILD.json').read_bytes()),scalar_source_sha256=b['source_sha256'],fixture_source_sha256=H(git('show',actor+':'+path)),reused_objects={str(p):H(p.read_bytes()) for p in objects},events=[],compiler_sha256=b['compiler_sha256'],flags=flags,actual_compiles=0,actual_links=0,actual_component_processes=0,actual_water_model_processes=0,actual_soil_heat_model_processes=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def flush():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH','')}
 def run(argv,label):
  event=dict(kind=label,command=list(map(str,argv)));report['events'].append(event);flush();start=time.monotonic()
  p=subprocess.run(event['command'],cwd=output,env=env,capture_output=True,timeout=60)
  (output/(label+'.stdout')).write_bytes(p.stdout);(output/(label+'.stderr')).write_bytes(p.stderr);event.update(returncode=p.returncode,seconds=time.monotonic()-start,stdout_sha256=H(p.stdout),stderr_sha256=H(p.stderr));flush();p.check_returncode()
 obj=output/'domain.o';report['actual_compiles']=1;run([fc,*flags,'-I'+str(scalar),'-J'+str(output),'-c',R/path,'-o',obj],'compile_domain')
 exe=output/'domain81.exe';report['actual_links']=1;run([fc,*flags,*objects,obj,'-o',exe],'link');report['actual_component_processes']=1;run([exe],'component')
 lines=(output/'component.stdout').read_text().splitlines();assert [x.split() for x in lines[:4]]==[['DOMAIN_REFUSAL',str(j),'7111'] for j in range(1,5)]
 assert len(lines)==5 and lines[4].split()[:3]==['DOMAIN_COMPLETE','1','5']
 assert scope()==actor and all(H(p.read_bytes())==report['reused_objects'][str(p)] for p in objects)
 report.update(status='EXACT_INCLUSIVE_COLD_BOUND_AND_NONFINITE_REFUSALS_COMPONENT81_PASS',executable_sha256=H(exe.read_bytes()),component_result=lines);flush();print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_component_processes','actual_water_model_processes','actual_soil_heat_model_processes']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--scalar-build',type=Path,required=True);a=p.parse_args();main(a.output.resolve(),a.scalar_build.resolve())
