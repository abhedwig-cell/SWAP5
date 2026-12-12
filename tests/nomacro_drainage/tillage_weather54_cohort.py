"""Selected new pulsed/boundary tillage temperature contexts; never repeat an existing cohort."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from tillage_weather54_host_science import observe
from active_tillage51_temperature_science import observe as thermal
from tillage_weather54_root_science import observe as root
from tillage_weather54_compiled_refusals import controls as compiled
from tillage_weather54_transactions import controls as transactions
from tillage_weather54_public_refusals import controls as early
from active_tillage48_pond_polish import POLICY
from experimental_project import MODEL
H=lambda raw:hashlib.sha256(raw).hexdigest()
p=argparse.ArgumentParser()
for name in ['inputs','reference-work','build','output']:p.add_argument('--'+name,type=Path,required=True)
p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--expected-head',required=True);p.add_argument('--modes',default='constant,analytical,numerical');a=p.parse_args()
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert head==a.expected_head and not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
modes=a.modes.split(',');assert modes and len(set(modes))==len(modes) and set(modes)<={'constant','analytical','numerical'}
assert a.build.is_dir() and not list(a.build.iterdir());a.output.mkdir();fixture=json.loads((a.inputs/'SOURCE.json').read_bytes());assert fixture['root_drought_control'] and fixture['calendar_start']=='2002-05-01'
q=dict(status='RUNNING_SELECTED_WEATHER_BOUNDARY54_TEMPERATURE_CONTEXTS_NOT_ADMITTED',actual_source=head,optimization=a.optimization,selected_modes=modes,commands=[],contexts=[],old_qualified_full_periods_reexecuted=0,new_full35day_periods_selected=len(modes),canonical_admission=False)
save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
def run(command,label):
 item=dict(command=list(map(str,command)),role=label);start=time.perf_counter()
 try:
  with (a.output/(label+'.stdout')).open('xb') as stdout,(a.output/(label+'.stderr')).open('xb') as stderr:r=subprocess.run(item['command'],cwd=R,stdout=stdout,stderr=stderr,timeout=300)
  item['returncode']=r.returncode
 finally:item['seconds']=time.perf_counter()-start;q['commands'].append(item);save()
 r.check_returncode()
try:
 for mode in modes:
  row=next(v for v in fixture['rows'] if v['mode']==mode);inputs=a.inputs/mode
  for name,digest in row['inventory'].items():assert H((inputs/name).read_bytes())==digest
  bundle=a.build/mode/'b';profile=a.output/(mode+'-profile');item=dict(mode=mode,status='RUNNING_NOT_QUALIFIED',actual_bundle=str(bundle),actual_profile=str(profile));q['contexts'].append(item);save()
  run([sys.executable,'-B',R/'tools/solute/run_water.py','--model',MODEL,'--experimental-project',inputs,'--original-output','--experimental-tillage-reference','tillage-saturated-redistribution-reference48-v1','--experimental-time-step-policy','configured-dtmax-physical-growth-v2','--experimental-water-polish-policy',POLICY,'--reference-work',a.reference_work,'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',bundle],mode+'-build')
  run([sys.executable,'-B',R/'tests/nomacro_drainage/active_tillage51_runtime.py','--input',inputs,'--reference-work',a.reference_work,'--bundle',bundle,'--binary-producer',head,'--optimization',a.optimization,'--days','35','--water-polish-policy',POLICY,'--output',profile],mode+'-period')
  item['tillage']=observe(profile,bundle,inputs);save()
  if mode!='numerical':item['temperature']=thermal(profile,inputs)
  else:item['temperature']=dict(scope='INHERITED_ORIGINAL_NUMERICAL_HEAT_PROCESS_AND_EXACT_COMPLETE_NATIVE_COLD_IDENTITY',independent_constant_or_analytical_law_selected=False,complete_native_and_user_output_cold_identity=True,new_heat_equation=False)
  item['root']=root(profile,inputs,bundle);save()
  item['compiled']=[compiled(inputs,bundle,a.reference_work,profile,a.output/(mode+'-native-'+str(day)),day,POLICY) for day in [1,14]];save()
  item['public']=transactions(inputs,bundle,a.reference_work,profile,a.output/(mode+'-public'),14,POLICY);save()
  item['early']=[early(inputs,bundle,a.reference_work,Path(item['public']['actual_current_reader_checkpoint']),a.output/(mode+'-early-public'),False,15,POLICY),early(inputs,bundle,a.reference_work,profile/'trajectory/accepted-column-1-day-14.zip',a.output/(mode+'-early-adopt'),True,14,POLICY)]
  item.update(status='SELECTED_WEATHER_BOUNDARY54_TEMPERATURE_CONTEXT_LAWS_NONZERO_ROOT_NATIVE_PUBLIC_PASS_NOT_ADMITTED',actual_BUILD_sha256=H((bundle/'BUILD.json').read_bytes()),actual_profile_RESULT_sha256=H((profile/'RESULT.json').read_bytes()));save();print('WEATHER_BOUNDARY54_CONTEXT_PASS',a.optimization,mode,flush=True)
 q.update(status='SELECTED_WEATHER_BOUNDARY54_TEMPERATURE_COHORT_LAWS_NONZERO_ROOT_NATIVE_PUBLIC_PASS_NOT_ADMITTED',actual_primary_days=sum(v['root']['primary_days'] for v in q['contexts']),actual_cold_windows=sum(v['root']['own_cold_windows'] for v in q['contexts']),compiled_refusals=sum(not x['ready'] for v in q['contexts'] for c in v['compiled'] for x in c['controls']),genuine_compiled=sum(x['ready'] for v in q['contexts'] for c in v['compiled'] for x in c['controls']),public_endpoints=sum(v['public']['public_endpoints'] for v in q['contexts']),early_refusals=sum(len(c['controls']) for v in q['contexts'] for c in v['early']))
except Exception as error:q.update(status='FAILED_SELECTED_WEATHER_BOUNDARY54_TEMPERATURE_COHORT_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
finally:save()
print(q['status'],a.optimization,flush=True)
