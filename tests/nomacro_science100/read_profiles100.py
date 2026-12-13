"""New original initial profiles; all interval/origin/native accounting primitives unchanged."""
import argparse,copy,json,struct,sys
from fractions import Fraction as F
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science95.read_actual95 import NAMES
from tests.nomacro_science96.read_actual96 import packet,result,audit,controls as controls96,EL,ML,TL
from tests.nomacro_science98.read_callback98 import bind,images,stored,origin_gate,prefix_drift_control
from tests.nomacro_science99.read_full99 import frames,legacy_check,native_records,restart
from tests.nomacro_science100.common100 import contract,input_text,program_bytes

def initial_profile(v,case):
 assert case in [0,2];top,bottom=(10,10) if case==0 else (20,5);depth=F(0)
 for dz,temp in zip(v['dz'],v['T0']):assert abs(temp-(top+(bottom-top)*(depth+dz/2)/200))<F(1,10**12),'ORIGINAL100_INITIAL_PROFILE_IDENTITY';depth+=dz
 assert depth==200
def uniform_temperature(values):assert max(abs(t-10) for t in values)<=TL,'ORIGINAL100_CLOSED_UNIFORM_TEMPERATURE_INVARIANT'

def controls100(request,raw,negative_request,negative_raw,frame):
 n,index,kind,v,ploc=packet(request);_,r,rloc=result(raw,n,index,kind);assert kind==0;mutations=[]
 mutations.append(('truncated_output',request,raw[:-1]))
 b=bytearray(raw);i,j=n//2,n//2+1;c1=capacity(v,'water1');delta=F(1,100);struct.pack_into('<d',b,rloc['T1']+i*8,float(r['T1'][i]+delta));struct.pack_into('<d',b,rloc['T1']+j*8,float(r['T1'][j]-delta*v['dz'][i]*c1[i]/(v['dz'][j]*c1[j])));_,rr,_=result(b,n,index,kind);assert abs(sum(v['dz'][k]*c1[k]*(rr['T1'][k]-r['T1'][k]) for k in range(n)))<=EL;mutations.append(('opposite_T_errors_column_inventory_preserved',request,b))
 b=bytearray(request);struct.pack_into('<d',b,ploc['solid'],float(v['solid'][0]+F(1,100)));mutations.append(('foreign_original_material_stock',b,raw))
 b=bytearray(request);fi=n//2;struct.pack_into('<d',b,ploc['water']+fi*8,float(-v['water'][fi]));struct.pack_into('<d',b,ploc['gas']+fi*8,float(v['water'][fi]));mutations.append(('flipped_internal_transport_column_mass_still_cancels',b,raw))
 b=bytearray(request)
 for k in range(n+1):struct.pack_into('<d',b,ploc['gas']+k*8,0.)
 mutations.append(('omitted_compensating_gas',b,raw));b=bytearray(raw);struct.pack_into('<d',b,rloc['global']+8,.001);mutations.append(('fictitious_exterior_book',request,b));b=bytearray(raw);struct.pack_into('<d',b,rloc['T1'],float(r['T1'][0]+1));mutations.append(('foreign_accepted_temperature',request,b))
 b=bytearray(negative_raw);struct.pack_into('<q',b,4*8,0);struct.pack_into('<q',b,5*8,1);mutations.append(('original_water_failure_promoted',negative_request,b));refused=[]
 for name,p,rdata in mutations:
  try:audit(bytes(p),bytes(rdata));bind(frame,bytes(p),bytes(rdata),index)
  except (AssertionError,struct.error) as e:refused.append(dict(name=name,reason=str(e),refused=True))
  else:raise AssertionError(('Accepted invalid96 physical or role control',name))
 assert len(refused)==8;return refused
def read_profile(bundle,output,expected_driver_source='b0ce091d622d0f7ff5d0538d99ee9122ef852e5d'):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');b=json.loads((bundle/'BUILD_EXECUTION100.json').read_bytes());source=b['actual_execution_driver_source100'];assert source==expected_driver_source and b['status']=='ORIGINAL100_NEW_PROFILE_FULL_TWO_DAY_AND_NATIVE_SPLIT_CONTINUATION_NORMAL_COMPLETION_INDEPENDENT_ENERGY_READ_PENDING'
 proof=json.loads((bundle/'PROGRAM_PROVIDER100.json').read_bytes());c=contract();original95=RetainedArchive(c['original95']);case_id=b['original95_case'];assert case_id in [0,2] and str(case_id) in c['profiles']
 assert b['actual_program_source99']==proof['actual_program_source99'] and b['program_executable_sha256']==proof['executable_sha256']==H(program_bytes(proof))
 old=proof['qualified_original99_build'];assert old['actual_source']==proof['actual_program_source99'] and old['optimization']==b['optimization'] and H(git('show',old['actual_source']+':tests/nomacro_science99/original_warm_callback99.f90'))==old['new_callback_source_sha256']
 assert b['new_compiles']==b['new_links']==0 and b['actual_model_processes']==len(b['events'])==3 and all(e['returncode']==100 and not e['censored'] for e in b['events'])
 all_frames={};all_requests={};all_outputs={};case_reports=[];all_controls=[]
 for case in b['cases']:
  label=case['label'];d=bundle/'results'/label;assert case['returncode']==100 and case['swap_ok'] and case['swap_error_bytes']==0 and not case['original_full_CLI_period_censored']
  for name,p in case['result_files'].items():raw=(d/name).read_bytes();assert len(raw)==p['bytes'] and H(raw)==p['sha256']
  assert 'simulation succesfully terminated' in (d/'swap.ok').read_text()
  expected=c['profiles'][str(case_id)]['files']
  for name,row in expected.items():
   source_input=original95.read(row['logical_member']);assert len(source_input)==row['bytes'] and H(source_input)==row['sha256']
   if name=='swap.swp':assert (d/name).read_text(encoding='cp1252').replace('\r\n','\n').replace('\r','\n')==input_text(source_input,label),'ORIGINAL100_DECLARED_SWP_INPUT_BINDING'
   else:assert (d/name).read_bytes()==source_input,('ORIGINAL100_LITERAL_INPUT',name)

  current=frames((d/'accepted-conservative-water-heat99.bin').read_bytes(),9901);legacy=frames((d/'unpublished-legacy-conduction99.bin').read_bytes(),9900)
  assert len(current)==len(legacy)==case['accepted_corrected_callbacks']
  days=2 if label=='full-two-day' else 1;clock=F(37386 if label=='cold-day2' else 37385);elapsed=F(0)
  requests=[];outputs=[];reports=[];old_reports=[];origin=None;previous=None;maximum_origin_energy=maximum_origin_mass=F(0)
  for k,(f,l) in enumerate(zip(current,legacy)):
   assert f['header'][1:9]==l['header'][1:9] and f['scalar'][:5]==l['scalar'][:5] and f['scalar'][6]==l['scalar'][6]
   assert abs(f['scalar'][0]-(clock+elapsed))<F(1,10**8),'ORIGINAL_FULL_CALENDAR_CLOCK';elapsed+=f['scalar'][1]
   assert all(f['v'][name]==l['v'][name] for name in NAMES if name!='T1');old_reports.append(legacy_check(l))
   p=(d/('e08-request99-'+str(k).zfill(3)+'.bin')).read_bytes();raw=(d/('e08-result99-'+str(k).zfill(3)+'.bin')).read_bytes();v,r=bind(f,p,raw,k);a=audit(p,raw)
   if case_id==0:uniform_temperature(v['T0']);uniform_temperature(r['T1'])
   if origin is None:
    origin=v
    if label!='cold-day2':
     initial_profile(v,case_id)
   else:
    assert v['T0']==previous['T1'] and v['water0']==previous['water1']
    for name in ['dz','porosity','solid']:assert v[name]==origin[name]
   e,m=origin_gate(origin,v,r['T1']);maximum_origin_energy=max(maximum_origin_energy,abs(e));maximum_origin_mass=max(maximum_origin_mass,abs(m));a.update(actual_callback=k+1,fixed_origin_energy_residual_J_cm2=float(e),fixed_origin_mass_residual_kg_m2=float(m));reports.append(a);previous=dict(T1=r['T1'],water1=v['water1']);requests.append(p);outputs.append(raw)
  assert abs(elapsed-days)<F(1,10**12),'ORIGINAL_CONFIGURED_FULL_PERIOD_NOT_COMPLETED'
  bad_request=(d/'late99_BAD_REQUEST.bin').read_bytes();bad_result=(d/'late99_BAD_RESULT.bin').read_bytes();negative=audit(bad_request,bad_result);assert negative['actual_E08_status']==2 and not negative['produced']
  _,_,_,valid,_=packet(requests[4]);_,_,_,invalid,_=packet(bad_request)
  for name in valid:
   if name not in ['water','gas']:assert valid[name]==invalid[name]
  expected=list(valid['water']);expected[16]=F(float(expected[16])+1e-4);assert invalid['water']==expected and invalid['gas']==[-x for x in expected]
  args=[(d/n).read_bytes() for n in ['late99_BEFORE.bin','late99_AFTER_BAD.bin','late99_AFTER_RETRY.bin','late99_VALID_CANDIDATE.bin','late99_RETRY_CANDIDATE.bin','e08-result99-004.bin']];state=images(*args,current[4],current[3]);ctrl=controls100(requests[0],outputs[0],bad_request,bad_result,current[0])
  corrupt=bytearray(args[1]);corrupt[0]^=1
  try:images(args[0],bytes(corrupt),*args[2:],current[4],current[3])
  except AssertionError:ctrl.append(dict(name='refused_trial_altered_one_declared_public_word',refused=True))
  else:raise AssertionError('Accepted changed late refusal public state')
  corrupt=bytearray(args[4]);corrupt[64]^=1
  try:images(*args[:4],bytes(corrupt),args[5],current[4],current[3])
  except AssertionError:ctrl.append(dict(name='valid_direct_retry_one_word_differs',refused=True))
  else:raise AssertionError('Accepted changed direct retry result')
  if case_id==2:
   corrupt=bytearray(outputs[0]);n,index,kind,v,_=packet(requests[0]);_,rr,loc=result(corrupt,n,index,kind)
   for j,t in enumerate(legacy[0]['v']['T1']):struct.pack_into('<d',corrupt,loc['T1']+8*j,float(t))
   try:audit(requests[0],bytes(corrupt))
   except AssertionError:ctrl.append(dict(name='unpublished_legacy_candidate_promoted',refused=True))
   else:raise AssertionError('Accepted unpublished original inventory negative')
  else:
   n,index,kind,v,_=packet(requests[0]);_,rr,_=result(outputs[0],n,index,kind);changed=list(rr['T1']);changed[0]+=F(1,1000)
   try:uniform_temperature(changed)
   except AssertionError:ctrl.append(dict(name='uniform_closed_analytic_temperature_one_cell_changed',refused=True))
   else:raise AssertionError('Accepted changed uniform analytic temperature')
  drift=prefix_drift_control(requests,outputs);drift['all_actual_intervals_cell_column_and_reference_checks_pass']=drift.pop('all_ten_individual_cell_column_and_reference_checks_pass');ctrl.append(drift);assert len(ctrl)==12
  all_controls.extend(dict(case=label,**x) for x in ctrl);all_frames[label]=current;all_requests[label]=requests;all_outputs[label]=outputs
  case_reports.append(dict(label=label,accepted_corrected_callbacks=len(current),completed_calendar_days=days,exact_sum_actual_dt_days=float(elapsed),all_original_conduction_candidates_preserved=len(old_reports),original_unpublished_inventory_negatives=sum(x['original_full_sensible_inventory_negative'] for x in old_reports),unpublished_original_conductive_candidates=old_reports,maximum_fixed_origin_energy_residual_J_cm2=float(maximum_origin_energy),maximum_fixed_origin_mass_residual_kg_m2=float(maximum_origin_mass),maximum_cell_energy_residual_J_cm2=max(x['maximum_independent_cell_energy_residual_J_cm2'] for x in reports),maximum_cell_mass_residual_kg_m2=max(x['maximum_water_residual_kg_m2'] for x in reports),maximum_rational_reference_temperature_difference_C=max(x['maximum_rational_temperature_difference_C'] for x in reports),scoped_state=state,reports=reports,negative_actual_E08_mass_trial=negative))
 initial=packet(all_requests['full-two-day'][0])[3]
 try:initial_profile(initial,2 if case_id==0 else 0)
 except AssertionError:all_controls.append(dict(name='wrong_original_initial_profile_identity',refused=True))
 else:raise AssertionError('Accepted a false original initial profile identity')
 hot=all_frames['hot-day1'];cold=all_frames['cold-day2'];raw=(bundle/'results/hot-day1/result.end').read_bytes();copied=(bundle/'results/cold-day2/restart.end').read_bytes();native=restart(hot,cold,raw,copied)
 origin=packet(all_requests['hot-day1'][0])[3];combined=[]
 for label in ['hot-day1','cold-day2']:
  for p,out in zip(all_requests[label],all_outputs[label]):
   n,k,kind,v,_=packet(p);_,rr,_=result(out,n,k,kind);e,m=origin_gate(origin,v,rr['T1']);combined.append(dict(case=label,callback=k+1,fixed_original_hot_origin_energy_residual_J_cm2=float(e),fixed_original_hot_origin_mass_residual_kg_m2=float(m)))
 changed=copy.deepcopy(cold);changed[0]['v']['T0'][0]+=F(1,1000)
 try:restart(hot,changed,raw,copied)
 except AssertionError as e:assert str(e)=='NATIVE_COLD_INITIAL_THERMAL_WORD_CHANGED';all_controls.append(dict(name='native_cold_initial_thermal_word_changed',refused=True))
 else:raise AssertionError('Accepted changed cold thermal state')
 changed=copy.deepcopy(cold);changed[0]['v']['water0'][0]+=F(1,10000)
 try:restart(hot,changed,raw,copied)
 except AssertionError as e:assert str(e)=='NATIVE_COLD_INITIAL_WATER_STOCK_JUMP';all_controls.append(dict(name='native_cold_initial_water_stock_jump',refused=True))
 else:raise AssertionError('Accepted cold water stock jump')
 full=all_frames['full-two-day'];f,c=full[-1]['v'],cold[-1]['v'];comparison={name:dict(words=len(f[name]),exact=f[name]==c[name],maximum_absolute_difference=float(max(abs(a-b) for a,b in zip(f[name],c[name])))) for name in NAMES}
 assert len(all_controls)==39
 report=dict(status='INDEPENDENT100_NEW_ORIGINAL_UNIFORM_OR_REVERSE_FULL_SENSIBLE_ENERGY_AND_NATIVE_CONTINUATION_PASS',actual_independent_reader_source=actor,actual_model_execution_source100=source,actual_program_source99=proof['actual_program_source99'],original95_case=case_id,qualified99_whole_program_reused=True,optimization=b['optimization'],cases=case_reports,accepted_corrected_callbacks=sum(x['accepted_corrected_callbacks'] for x in case_reports),original_configured_CLI_periods_normally_completed=3,completed_calendar_days=4,distinct_simulated_calendar_days=2,full_CLI_periods_censored=0,native_restart=native,combined_hot_cold_same_original_origin=combined,maximum_combined_hot_cold_fixed_original_energy_residual_J_cm2=max(abs(x['fixed_original_hot_origin_energy_residual_J_cm2']) for x in combined),maximum_combined_hot_cold_fixed_original_mass_residual_kg_m2=max(abs(x['fixed_original_hot_origin_mass_residual_kg_m2']) for x in combined),uninterrupted_vs_native_cold_endpoint=comparison,actual_real_E08_water_refusals=3,scoped_state_words=352,scoped_direct_retry_cases=3,physical_controls=all_controls,count=len(all_controls),all_original_energy_and_mass_limits_unchanged=True,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,universal_private_rollback_qualified=False,production_default_B1_patch_selected=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0,compiler_executions=0,model_executions=0)
 output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:report[k] for k in ['status','optimization','accepted_corrected_callbacks','original_configured_CLI_periods_normally_completed','count','maximum_combined_hot_cold_fixed_original_energy_residual_J_cm2','maximum_combined_hot_cold_fixed_original_mass_residual_kg_m2']}));return report

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();read_profile(a.bundle,a.output)
