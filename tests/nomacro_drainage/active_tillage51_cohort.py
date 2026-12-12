"""Eight original-valid thermal/tillage contexts with independent temperature/native/public checks."""
from pathlib import Path
import argparse,hashlib,json,shutil,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from active_tillage49_host_science import observe
from active_tillage51_temperature_science import observe as thermal
from active_tillage49_compiled_refusals import controls as compiled
from active_tillage49_transactions import controls as transactions
from active_tillage48_public_refusals import controls as early
H=lambda raw:hashlib.sha256(raw).hexdigest()
p=argparse.ArgumentParser()
for name in ('inputs','reference-work','build','output'):p.add_argument('--'+name,type=Path,required=True)
p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--expected-head',required=True);a=p.parse_args()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
head=git('rev-parse','HEAD').decode().strip();assert head==a.expected_head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
assert a.build.is_dir() and not list(a.build.iterdir());a.output.mkdir();source=(a.inputs/'SOURCE.json').read_bytes();fixture=json.loads(source)
assert fixture['status']=='EIGHT_RETAINED_MANAGEMENT_SEEDS_WITH_EXPLICIT_ORIGINAL_VALID_THERMAL_SOFTWARE_COMPOSITIONS'
q=dict(status='RUNNING_EIGHT_THERMAL_TILLAGE51_CONTEXTS_NOT_QUALIFIED',actual_source=head,controller_sha256=H(Path(__file__).read_bytes()),input_SOURCE_sha256=H(source),optimization=a.optimization,contexts=[],commands=[],old_full_periods_reexecuted=0,new_full35day_periods_selected=8,canonical_admission=False)
save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n');save()
def run(command,label):
 item=dict(command=list(map(str,command)),role=label);start=time.perf_counter()
 try:
  with (a.output/(label+'.stdout')).open('xb') as stdout,(a.output/(label+'.stderr')).open('xb') as stderr:child=subprocess.run(item['command'],cwd=R,stdout=stdout,stderr=stderr,timeout=300)
  item['returncode']=child.returncode
 except subprocess.TimeoutExpired:item['censored_seconds']=300;raise
 finally:item['seconds']=time.perf_counter()-start;q['commands'].append(item);save()
 child.check_returncode()
try:
 for row in fixture['rows']:
  label=row['short'];inputs=a.inputs/label;bundle=a.build/label/'b';profile=a.output/(label+'w')
  for name,digest in row['inventory'].items():assert H((inputs/name).read_bytes())==digest
  item=dict(case=row['case'],short=label,status='RUNNING_NOT_QUALIFIED',actual_bundle=str(bundle),actual_profile=str(profile));q['contexts'].append(item);save()
  run([sys.executable,'-B',R/'tools/solute/run_water.py','--model',row['model'],'--experimental-project',inputs,'--original-output','--experimental-tillage-reference','tillage-saturated-redistribution-reference48-v1','--experimental-time-step-policy','configured-dtmax-physical-growth-v2','--experimental-water-polish-policy','strict-water-always-polish-v1','--reference-work',a.reference_work,'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',bundle],label+'-build')
  run([sys.executable,'-B',R/'tests/nomacro_drainage/active_tillage51_runtime.py','--input',inputs,'--reference-work',a.reference_work,'--bundle',bundle,'--binary-producer',head,'--optimization',a.optimization,'--days','35','--output',profile],label+'-prefix')
  science=observe(profile,bundle,inputs);temperature=thermal(profile,inputs);(a.output/(label+'-TEMPERATURE.json')).write_text(json.dumps(temperature,indent=2)+'\n');(a.output/(label+'-INDEPENDENT.json')).write_text(json.dumps(science,indent=2)+'\n')
  guards=compiled(inputs,bundle,a.reference_work,profile,a.output/(label+'n'),1,'strict-water-always-polish-v1')
  public=transactions(inputs,bundle,a.reference_work,profile,a.output/(label+'p'),14)
  refusals=early(inputs,bundle,a.reference_work,Path(public['actual_current_reader_checkpoint']),a.output/(label+'e'),False,15)
  item.update(status='THERMAL_TILLAGE51_PHYSICAL_NATIVE_PUBLIC_AND_EARLY_SEAMS_PASS_NOT_ADMITTED',actual_BUILD_sha256=H((bundle/'BUILD.json').read_bytes()),actual_profile_RESULT_sha256=H((profile/'RESULT.json').read_bytes()),science=science,temperature=temperature,compiled=guards,public=public,early=refusals);save()
  print('CURRENT_INLINE_TILLAGE51_CONTEXT_PASS',a.optimization,row['case'],flush=True)
 q.update(status='EIGHT_CURRENT_THERMAL_TILLAGE51_PERIODS_NATIVE_PUBLIC_EARLY_AND_INDEPENDENT_SCIENCE_PASS_NOT_ADMITTED',actual_primary_days=sum(c['science']['days'] for c in q['contexts']),actual_own_cold_windows=sum(len(c['science']['cold']) for c in q['contexts']),compiled_native_refusals=sum(not v['ready'] for c in q['contexts'] for v in c['compiled']['controls']),compiled_genuine_controls=sum(v['ready'] for c in q['contexts'] for v in c['compiled']['controls']),public_interface_endpoints=sum(c['public']['public_endpoints'] for c in q['contexts']),early_whole_public_refusals=sum(len(c['early']['controls']) for c in q['contexts']))
except Exception as error:q.update(status='FAILED_CURRENT_INLINE_TILLAGE51_CONTEXT_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
finally:save()
print(q['status'],a.optimization,flush=True)
