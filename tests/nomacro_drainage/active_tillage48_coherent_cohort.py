"""Independent coherent boundary cases; retain all actual refusals and censors."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'tests/nomacro_drainage'))
from active_tillage48_host_science import observe
SHA=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for name in ('inputs','reference-work','build','output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--seed',required=True);p.add_argument('--optimization',choices=('O0','O2'),required=True)
 a=p.parse_args();git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all')
 assert a.build.is_dir() and not list(a.build.iterdir());a.output.mkdir()
 material_raw=(a.inputs/'MATERIALIZATION.json').read_bytes();material=json.loads(material_raw)
 cases=[v for v in material['cases'] if v['seed']==a.seed];assert len(cases)==15
 q=dict(status='RUNNING_COHERENT48_CONTEXTS_NOT_ADMITTED',actual_source=head,controller_sha256=SHA(Path(__file__).read_bytes()),materialization_sha256=SHA(material_raw),optimization=a.optimization,seed=a.seed,contexts=[],commands=[],old_qualified_full_periods_selected=0,canonical_admission=False)
 def save():(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
 def run(cmd,label):
  started=time.perf_counter();record=dict(command=list(map(str,cmd)),actual_source=head,stdout=label+'.stdout',stderr=label+'.stderr')
  try:
   with (a.output/record['stdout']).open('xb') as out,(a.output/record['stderr']).open('xb') as err:
    child=subprocess.run(record['command'],cwd=R,stdout=out,stderr=err,timeout=300)
   record['returncode']=child.returncode
  except subprocess.TimeoutExpired:
   record['censored_seconds']=300;raise
  finally:record['seconds']=time.perf_counter()-started;q['commands'].append(record);save()
  child.check_returncode()
 save()
 for row in cases:
  case=row['case'];inputs=a.inputs/row['relative_input'];record=dict(case=case,selection=row,status='RUNNING_NOT_QUALIFIED');q['contexts'].append(record);save()
  try:
   for name,digest in row['inventory'].items():assert SHA((inputs/name).read_bytes())==digest
   bundle=a.build/case/'bundle';policy=row['water_polish_policy']
   run([sys.executable,'-B',R/'tools/solute/run_water.py','--model','HYBRID_NOMACRO_WATER','--experimental-project',inputs,'--original-output','--experimental-tillage-reference','tillage-saturated-redistribution-reference48-v1','--experimental-time-step-policy','configured-dtmax-physical-growth-v2','--experimental-water-polish-policy',policy,'--reference-work',a.reference_work,'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',bundle],case+'-build')
   record['actual_BUILD_sha256']=SHA((bundle/'BUILD.json').read_bytes());record['actual_binary_producer']=head
   record['profiles']=[]
   for days in (2,35):
    profile=a.output/(case+f'-{days}day')
    run([sys.executable,'-B',R/'tests/nomacro_drainage/active_tillage48_runtime.py','--input',inputs,'--reference-work',a.reference_work,'--bundle',bundle,'--binary-producer',head,'--optimization',a.optimization,'--days',days,'--water-polish-policy',policy,'--output',profile],case+f'-{days}day')
    independent=observe(profile,bundle,inputs);target=profile/'INDEPENDENT.json';target.write_text(json.dumps(independent,indent=2)+'\n')
    record['profiles'].append(dict(days=days,actual_profile=str(profile),actual_RESULT_sha256=SHA((profile/'RESULT.json').read_bytes()),independent_sha256=SHA(target.read_bytes()),native_samples=len(independent['native']),cold_windows=len(independent['cold']),water_prefix_max_cm=independent['every_water_prefix_max_cm']));save()
   record['status']='COHERENT48_ACTUAL_SHORT_FULL_NATIVE_COLD_AND_INDEPENDENT_LAWS_PASS_NOT_ADMITTED'
  except Exception as error:
   record.update(status='REFUSED_OR_CENSORED_COHERENT48_CONTEXT_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc())
  save();print(record['status'],a.optimization,case,flush=True)
 q.update(status='COMPLETED_COHERENT48_CONTEXTS_WITH_EXPLICIT_INDIVIDUAL_VERDICTS_NOT_ADMITTED',passed=sum(v['status'].startswith('COHERENT48_ACTUAL') for v in q['contexts']),refused_or_censored=sum(v['status'].startswith('REFUSED') for v in q['contexts']));save()
 assert len(q['contexts'])==15 and git('rev-parse','HEAD').decode().strip()==head

if __name__=='__main__':main()
