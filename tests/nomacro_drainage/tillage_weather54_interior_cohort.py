"""Dependency-ordered wider34 cohort, preserving failures and continuing peers.

Every selected period has changed inputs. No earlier qualified period is replayed.
The original-only witnesses are required before compiling a current context.
"""
from pathlib import Path
import argparse,hashlib,json,os,shutil,subprocess,sys,time,traceback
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


def main():
 p=argparse.ArgumentParser()
 for name in ['inputs','original-probes','reference-work','build','output']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--expected-head',required=True)
 p.add_argument('--family',choices=['named','inline','optional'],required=True)
 p.add_argument('--cases',help='Comma-separated exact cases; default is the entire34-input batch')
 p.add_argument('--prior-cohort',type=Path,help='Retry only prior pre-build failures; retain actual successful and other failed periods without replay')
 a=p.parse_args();git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert head==a.expected_head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 assert a.build.is_dir() and not list(a.build.iterdir());a.output.mkdir()
 fixture=json.loads((a.inputs/'SOURCE.json').read_bytes());assert len(fixture['rows'])==(9 if a.family=='optional' else 2)
 original_raw=a.original_probes.read_bytes();original=json.loads(original_raw)
 assert original['actual_observer_source']==('bc062f45a3ffa8b6e8de66e8348fea46b13e4c23' if a.family=='inline' else '6aaaca5121a4d6208abdf0f0e554665d22615459')
 assert original['status']=={'named':'FOUR_ORIGINAL54_INTERIOR_C2_READSWAP_TILLAGE_INPUT_PROBES_TERMINAL_NO_DYNAMIC_QUALIFICATION','inline':'FOUR_ORIGINAL54_INLINE_INTERIOR_READSWAP_TILLAGE_INPUT_PROBES_TERMINAL_NO_DYNAMIC_QUALIFICATION','optional':'18_ORIGINAL54_EFFECTIVE_WEATHER_INPUT_PROBES_TERMINAL_NO_DYNAMIC_QUALIFICATION'}[a.family]
 assert original['accepted_original_component_initializations']==4 and original['original_density_observations']==140
 assert original['original_dynamic_model_days']==0 and original['full_crop_RDSDOR_reader_exercised'] is False
 cases=a.cases.split(',') if a.cases else (['etref-missing-detail','hourly-missing-rain'] if a.family=='optional' else [v['case'] for v in fixture['rows']])
 days=3 if a.family=='optional' else 35
 origin_day=1 if days==3 else 14
 inherited=[];retained_failures=[];prior_binding=None
 if a.prior_cohort:
  raw=a.prior_cohort.read_bytes();prior=json.loads(raw)
  assert prior['status']=='INTERIOR54_SELECTED_COHORT_TERMINAL_WITH_UNQUALIFIED_CONTEXTS' and prior['optimization']==a.optimization
  commands={v['role']:v for v in prior['commands']};eligible=[]
  for previous in prior['contexts']:
   if previous['status']=='INTERIOR54_CONTEXT_PHYSICAL_ROOT_NATIVE_PUBLIC_FOCUSED_PASS_NOT_ADMITTED':
    original_profile=Path(previous['actual_profile']);record=(original_profile/'RESULT.json').read_bytes();value=json.loads(record)
    selected=next(v for v in fixture['rows'] if v['case']==previous['case'])
    assert dict(value['input_inventory'])==selected['inventory'] and H(record)==previous['actual_profile_RESULT_sha256']
    assert H((Path(previous['actual_bundle'])/'BUILD.json').read_bytes())==previous['actual_BUILD_sha256']
    inherited.append(dict(case=previous['case'],actual_original_source=prior['actual_source'],actual_BUILD_sha256=previous['actual_BUILD_sha256'],actual_profile_RESULT_sha256=H(record),original_identities_rebound=False,full_period_reexecuted=False))
   elif commands.get(previous['case']+'-build',{}).get('returncode')!=0:eligible.append(previous['case'])
   else:retained_failures.append(dict(case=previous['case'],actual_original_source=prior['actual_source'],actual_profile=previous['actual_profile'],error=previous['error'],role='PRIOR_PHYSICAL_FAILURE_RETAINED_NOT_REPLAYED_WITHOUT_CHANGED_CAUSE'))
  if a.cases:assert set(cases)<=set(eligible),'Cannot replay a successful or unchanged physical-failure period'
  else:cases=eligible
  prior_binding=dict(actual_source=prior['actual_source'],actual_result_sha256=H(raw),inherited_actual_passed_contexts=inherited,retained_actual_physical_failures=retained_failures)
 assert cases and len(set(cases))==len(cases) and set(cases)<={v['case'] for v in fixture['rows']}
 q=dict(status='RUNNING_INTERIOR54_WEATHER_BOUNDARY54_COHORT_NOT_ADMITTED',actual_source=head,optimization=a.optimization,selected_cases=cases,original_component_probes_sha256=H(original_raw),commands=[],contexts=[],old_qualified_full_periods_reexecuted=0,new_full35day_periods_selected=(len(cases) if days==35 else 0),new_short_days_selected=(len(cases)*3 if days==3 else 0),excluded_tillage9_model_periods=0,canonical_admission=False)
 if prior_binding:q['prior_actual_cohort_custody']=prior_binding
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
 def run(command,label):
  item=dict(command=list(map(str,command)),role=label);start=time.perf_counter()
  try:
   with (a.output/(label+'.stdout')).open('xb') as stdout,(a.output/(label+'.stderr')).open('xb') as stderr:
    result=subprocess.run(item['command'],cwd=R,stdout=stdout,stderr=stderr,timeout=300)
   item['returncode']=result.returncode
  finally:item['seconds']=time.perf_counter()-start;q['commands'].append(item);save()
  result.check_returncode()
 save()
 for case in cases:
  row=dict(next(v for v in fixture['rows'] if v['case']==case));inputs=a.inputs/case
  if a.family=='optional':
   from experimental_project import switches
   selectors=switches((inputs/'swap.swp').read_text(encoding='cp1252'));assert selectors['SWHEA']==0
   row.update(mode='constant',bottom=selectors['SWBOTB'])
  if row['bottom']==3:policy='tillage-cauchy-strict-water-1e-12-pond-jacobian48-v3'
  elif row['bottom'] in (2,4,6,7):policy=POLICY
  else:
   assert row['bottom'] in (1,5,8)
   policy='strict-water-always-polish-v1'
  item=dict(case=case,mode=row['mode'],water_polish_policy=policy,status='RUNNING_NOT_QUALIFIED',actual_bundle=str(a.build/case/'b'),actual_profile=str(a.output/(case+'-profile')))
  q['contexts'].append(item);save();started=time.perf_counter()
  try:
   free=shutil.disk_usage(a.build).free;item['free_before_bytes']=free
   required_capacity=(50 if os.name=='nt' else 10)*1024**3
   item['required_capacity_bytes']=required_capacity
   if free<required_capacity:raise OSError('Below explicit runner capacity; preserve existing results and stop new periods')
   assert head==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
   for name,digest in row['inventory'].items():assert H((inputs/name).read_bytes())==digest
   witnesses=[v for v in original['records'] if v['mode']==case]
   assert len(witnesses)==2 and {v['optimization'] for v in witnesses}=={'O0','O2'}
   assert all(v['original_reader_accepted'] and v['original_density_observations']==35 and v['input_inventory']==row['inventory'] for v in witnesses)
   bundle=Path(item['actual_bundle']);profile=Path(item['actual_profile'])
   run([sys.executable,'-B',R/'tools/solute/run_water.py','--model',MODEL,'--experimental-project',inputs,'--original-output','--experimental-tillage-reference','tillage-saturated-redistribution-reference48-v1','--experimental-time-step-policy','configured-dtmax-physical-growth-v2','--experimental-water-polish-policy',policy,'--reference-work',a.reference_work,'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',bundle],case+'-build')
   run([sys.executable,'-B',R/'tests/nomacro_drainage/active_tillage51_runtime.py','--input',inputs,'--reference-work',a.reference_work,'--bundle',bundle,'--binary-producer',head,'--optimization',a.optimization,'--days',str(days),'--water-polish-policy',policy,'--output',profile],case+'-period')
   item['tillage']=observe(profile,bundle,inputs);item['root']=root(profile,inputs,bundle);save()
   if row['mode']!='numerical':item['temperature']=thermal(profile,inputs)
   else:item['temperature']=dict(scope='INHERITED_ORIGINAL_NUMERICAL_HEAT_PROCESS_AND_EXACT_COMPLETE_NATIVE_COLD_IDENTITY',independent_constant_or_analytical_law_selected=False,complete_native_and_user_output_cold_identity=True,new_heat_equation=False)
   item['compiled']=[]
   for day in ([1,14] if days==35 else [1]):item['compiled'].append(compiled(inputs,bundle,a.reference_work,profile,a.output/(case+'-native-'+str(day)),day,policy));save()
   item['public']=transactions(inputs,bundle,a.reference_work,profile,a.output/(case+'-public'),origin_day,policy);save()
   item['early']=[]
   for origin,target,adopt,day in [(Path(item['public']['actual_current_reader_checkpoint']),a.output/(case+'-early-public'),False,origin_day+1),(profile/('trajectory/accepted-column-1-day-'+str(origin_day)+'.zip'),a.output/(case+'-early-adopt'),True,origin_day)]:
    item['early'].append(early(inputs,bundle,a.reference_work,origin,target,adopt,day,policy));save()
   item.update(status='INTERIOR54_CONTEXT_PHYSICAL_ROOT_NATIVE_PUBLIC_FOCUSED_PASS_NOT_ADMITTED',actual_BUILD_sha256=H((bundle/'BUILD.json').read_bytes()),actual_profile_RESULT_sha256=H((profile/'RESULT.json').read_bytes()))
  except Exception as error:
   item.update(status='FAILED_INTERIOR54_CONTEXT_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc())
   if isinstance(error,OSError) and 'runner capacity' in str(error):q['capacity_stop']=True;break
  finally:item['seconds']=time.perf_counter()-started;save()
  print(item['status'],a.optimization,case,item.get('error',''),flush=True)
  assert head==git('rev-parse','HEAD').decode().strip()
 passed=[v for v in q['contexts'] if v['status']=='INTERIOR54_CONTEXT_PHYSICAL_ROOT_NATIVE_PUBLIC_FOCUSED_PASS_NOT_ADMITTED']
 q.update(status=('INTERIOR54_SELECTED_COHORT_FOCUSED_PASS_NOT_ADMITTED' if len(passed)==len(cases) else 'INTERIOR54_SELECTED_COHORT_TERMINAL_WITH_UNQUALIFIED_CONTEXTS'),passed_contexts=len(passed),attempted_contexts=len(q['contexts']),unattempted_cases=[c for c in cases if c not in {v['case'] for v in q['contexts']}],actual_primary_passed_days=sum(v['root']['primary_days'] for v in passed),actual_passed_cold_windows=sum(v['root']['own_cold_windows'] for v in passed))
 save();print(q['status'],a.optimization,len(passed),len(cases),flush=True)
 if len(passed)!=len(cases):raise SystemExit(1)


if __name__=='__main__':main()
