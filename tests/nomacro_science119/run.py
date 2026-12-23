"""Compile only new119 and its neutral caller against exact retained components."""
import argparse,json,os,shutil,subprocess,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H
from tests.nomacro_science119.inspect import observe
R=Path(__file__).resolve().parents[2]
def run(output,cache,opt):
 assert output.is_dir() and not list(output.iterdir()) and not git('status','--porcelain')
 source=git('rev-parse','HEAD').decode().strip();prepared=json.loads((cache/'PREPARED119.json').read_bytes());compiler=Path(shutil.which('gfortran')).resolve();assert H(compiler.read_bytes())==prepared['compiler']['sha256']
 for n,row in prepared['materialized'].items():assert H((cache/n).read_bytes())==row['sha256']
 flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-march=x86-64','-mtune=generic'];events=[]
 report=dict(status='BEFORE_ACTUAL119_COUPLED_LOCAL_GATE',actual_source=source,opt=opt,compiler=prepared['compiler'],flags=flags,events=events,unchanged_physics_compiles=0,actual_new_unit_compiles=0,actual_caller_compiles=0,actual_links=0,model_periods=0)
 def save():(output/'EXECUTION119.json').write_text(json.dumps(report,indent=2)+'\n')
 def invoke(argv,label,timeout):
  event=dict(argv=list(map(str,argv)),cwd=str(output),label=label,status='BEFORE_PROCESS');events.append(event);save();start=time.monotonic()
  with subprocess.Popen(event['argv'],cwd=output,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as p:
   event['pid']=p.pid;event['status']='STARTED';save()
   try:out,err=p.communicate(timeout=timeout)
   except subprocess.TimeoutExpired:p.kill();out,err=p.communicate();event['timed_out']=True
   event.update(returncode=p.returncode,wall_seconds=time.monotonic()-start,stdout_sha256=H(out),stderr_sha256=H(err),status='TERMINAL');(output/(label+'.stdout')).write_bytes(out);(output/(label+'.stderr')).write_bytes(err);save()
  assert not event.get('timed_out') and event['returncode']==0,(label,event['returncode'],err.decode(errors='replace'));return out
 paths=['src/process/mod_soil_tissue_energy119.f90','tests/nomacro_science119/driver.f90','tests/nomacro_science119/capture119.inc','tests/nomacro_energy20/fixture.f90']
 report['sources']={p:H(git('show',source+':'+p)) for p in paths}
 caller=git('show',source+':tests/nomacro_energy20/fixture.f90')+b'\n'+git('show',source+':tests/nomacro_science119/driver.f90');(output/'caller119.f90').write_bytes(caller)
 inc=['-I',str(cache/opt),'-I',str(R/'tests/nomacro_science119'),'-I',str(output),'-J',str(output)]
 report['actual_new_unit_compiles']+=1;invoke([compiler,*flags,*inc,'-c',R/paths[0],'-o',output/'mod_soil_tissue_energy119.o'],'new119-compile',40)
 report['actual_caller_compiles']+=1;invoke([compiler,*flags,*inc,'-c',output/'caller119.f90','-o',output/'caller119.o'],'caller119-compile',40)
 exe=output/('caller119.exe' if os.name=='nt' else 'caller119');objects=sorted((cache/opt).glob('*.o'))
 assert len(objects)==9;report['actual_links']+=1
 invoke([compiler,*flags,*objects,output/'mod_soil_tissue_energy119.o',output/'caller119.o','-o',exe],'link119',30)
 raw=invoke([exe],'coupled119',20);observations=observe(raw)
 report.update(status='LOCAL119_ACTUAL_SOIL_SKIN_FINITE_TISSUE_AND_FULL_EXTERNAL_ENERGY_PASS_PORTABLE_AND_ADMISSION_PENDING',observations=observations,positive_controls=10,refusal_controls=14,late_refusals_after_actual_soil=9,exact_input_and_tissue_no_mutation_controls=24,full_direct_retry_controls=24,accepted_tissue_candidates=10,duplicate_commit_refusals=10,refused_candidate_commit_refusals=14,whole_SWAP_energy_qualified=False,joint_native_publication_qualified=False,canonical_admitted=False,excluded_pair_actual_selections=0)
 save();print(json.dumps({k:v for k,v in report.items() if k not in ['observations','sources','events']}));return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--cache',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output,a.cache,a.opt)
