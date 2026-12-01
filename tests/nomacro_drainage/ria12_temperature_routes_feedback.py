"""Predeclared two-day production feedback before any full temperature cohort."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
CASES=[
 'constant-water-d1-b6-mean2-i0-h1-v0',
 'constant-cde-d0-b6-mean6-i1-h1-v1',
 'analytical-water-snow0-mean2-i0-h1-v0',
 'analytical-cde-snow0-mean2-i0-h0-v1',
 'analytical-water-snow1-mean6-i1-h1-v1',
 'analytical-cde-snow1-mean6-i1-h1-v1',
]
SHA=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for name in ['reference-work','input-root','build-root','output','component']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--optimization',choices=['O0','O2'],required=True)
 p.add_argument('--snow-only',action='store_true');a=p.parse_args()
 cases=CASES[-2:] if a.snow_only else CASES
 git=lambda *v:subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*v],cwd=R)
 head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 assert a.build_root.is_dir() and not any(a.build_root.iterdir());a.output.mkdir()
 component=json.loads((a.component/'RESULT.json').read_bytes())
 assert component['status']=='ACTUAL_ORIGINAL_CURRENT_ANALYTICAL_TEMPERATURE_COMPONENT_30_BIT_EXACT_ROWS_PASS_NOT_RUNTIME_ADMITTED'
 assert component['optimization']==a.optimization
 for name,record in component['source_files'].items():
  if name.startswith(('src/','tests/')):assert SHA((R/name).read_bytes())==record['sha256']
 manifest=json.loads((a.input_root/'SOURCE.json').read_bytes());assert len(manifest['records'])==40
 records={v['case']:v for v in manifest['records']};assert set(cases)<=records.keys()
 q=dict(status='RUNNING_ACTUAL_TWO_DAY_TEMPERATURE_FEEDBACK',actual_source=head.decode().strip(),optimization=a.optimization,actual_controller_sha256=SHA(Path(__file__).read_bytes()),selected_cases=cases,original_component_producer=component['actual_source'],original_component_result_sha256=SHA((a.component/'RESULT.json').read_bytes()),contexts=[],planned_primary_days=2*len(cases),full35_model_periods_selected=False,canonical_admission=False)
 save=lambda:(a.output/'FEEDBACK.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());save()
 start=time.perf_counter()
 try:
  for case in cases:
   item=records[case]
   for name,record in item['files'].items():assert SHA((a.input_root/case/name).read_bytes())==record['actual_sha256']
   output=a.output/case
   command=[sys.executable,'-B',str(R/'tests/nomacro_drainage/implicit_ria12_runtime.py'),'--input',str(a.input_root/case),'--reference-work',str(a.reference_work),'--build-root',str(a.build_root/case),'--output',str(output),'--optimization',a.optimization,'--days','2','--time-step-policy',item['declared_time_policy']]
   with (a.output/(case+'.stdout.txt')).open('xb') as stdout,(a.output/(case+'.stderr.txt')).open('xb') as stderr:
    child=subprocess.run(command,cwd=R,stdout=stdout,stderr=stderr,timeout=420)
   q['contexts'].append(dict(case=case,returncode=child.returncode,profile=str(output)));save();child.check_returncode()
   runtime=json.loads((output/'RESULT.json').read_bytes());assert runtime['status']=='ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED'
   assert runtime['days']==2 and len(runtime['cold'])==1 and runtime['actual_source']==head.decode().strip()
   assert git('rev-parse','HEAD')==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
   print('ACTUAL_TWO_DAY_TEMPERATURE_COLD_PASS',a.optimization,case,len(q['contexts']),flush=True)
  q['status']=('TWO_ACTUAL_TWO_DAY_ANALYTICAL_SNOW_COMPOSITIONS_COLD_PASS_NOT_FULL_PERIOD_QUALIFIED' if a.snow_only else 'SIX_ACTUAL_TWO_DAY_TEMPERATURE_COMPOSITIONS_COLD_PASS_NOT_FULL_PERIOD_QUALIFIED')
 except Exception as error:q.update(status='FAILED_ACTUAL_TWO_DAY_TEMPERATURE_FEEDBACK_NOT_QUALIFIED',error=repr(error));raise
 finally:q['seconds']=time.perf_counter()-start;save()
 print(q['status'],a.optimization,q['seconds'],flush=True)


if __name__=='__main__':main()
