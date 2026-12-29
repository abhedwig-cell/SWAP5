"""Independent exact inventory over natural completion and original native restart."""
import argparse,copy,json,math,struct,sys
from fractions import Fraction as F
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science95.read_actual95 import NAMES,capacities as legacy_capacity,inventory as legacy_inventory
from tests.nomacro_science96.read_actual96 import packet,result,audit,capacity,controls as controls96,EL,ML
from tests.nomacro_science98.read_callback98 import bind,images,stored,origin_gate,prefix_drift_control

def frames(raw,magic):
 offset=0;rows=[]
 while offset<len(raw):
  assert len(raw)-offset>=128;h=struct.unpack_from('<9q7d',raw,offset);assert h[:2]==(magic,34) and h[2]==len(rows)+1 and h[3:9]==(0,0,6,0,3,1)
  n=34;pos=offset+128;v={};loc={}
  for k in NAMES:
   count=n+int(k in ['distance','q']);values=struct.unpack_from('<'+str(count)+'d',raw,pos);assert all(math.isfinite(x) for x in values);v[k]=list(map(F,values));loc[k]=pos;pos+=8*count
  assert pos==offset+144+136*n;rows.append(dict(header=h,scalar=list(map(F,h[-7:])),v=v,loc=loc,offset=offset));offset=pos
 assert offset==len(raw) and 0<len(rows)<=512;return rows

def legacy_check(row):
 v=row['v'];dt=row['scalar'][1];n=34;flux=[F(0)]+[dt*v['conductivity'][i]*(v['T1'][i-1]-v['T1'][i])/v['distance'][i] for i in range(1,n)]+[F(0)]
 residual=[v['dz'][i]*v['capacity'][i]*(v['T1'][i]-v['T0'][i])-(flux[i]-flux[i+1]) for i in range(n)];assert max(map(abs,residual))<=EL and abs(sum(residual))<=EL
 stock=legacy_inventory(v,'water1','T1')-legacy_inventory(v,'water0','T0');q=[F(0)]+v['q'][1:34]+[F(0)];m=[v['dz'][i]*(v['water1'][i]-v['water0'][i])-dt*(q[i+1]-q[i]) for i in range(n)];bound=(F(418,100)-F(1212,10**6))*max(map(abs,v['T0']+v['T1']))*sum(map(abs,m))
 c0,c1=legacy_capacity(v,'water0'),legacy_capacity(v,'water1');assert max(abs(v['capacity'][i]-(c0[i]+c1[i])/2)*v['dz'][i]*max(map(abs,v['T0']+v['T1'])) for i in range(n))<=EL
 return dict(original_conduction_maximum_cell_residual_J_cm2=float(max(map(abs,residual))),unpublished_original_sensible_inventory_change_J_cm2=float(stock),measured_water_error_enthalpy_bound_J_cm2=float(bound),original_full_sensible_inventory_negative=abs(stock)>EL+bound,original_full_sensible_energy_qualified=False)

def native_records(raw):
 records=[];offset=0
 while offset<len(raw):
  assert offset+8<=len(raw);n=struct.unpack_from('<i',raw,offset)[0];assert n>=0 and offset+8+n<=len(raw) and struct.unpack_from('<i',raw,offset+4+n)[0]==n
  records.append(raw[offset+4:offset+4+n]);offset+=8+n
 assert offset==len(raw);return records

def restart(hot_frames,cold_frames,raw,copied):
 assert raw==copied,'NATIVE_RESTART_WHOLE_BYTES_CHANGED'
 rs=native_records(raw);assert [len(x) for x in rs]==[4,4,4,272,8,4,4,8,4,4,272,4,4,8,4,4]
 integer=lambda k:struct.unpack('<i',rs[k])[0]
 real=lambda k:F(struct.unpack('<d',rs[k])[0])
 values=lambda k:list(map(F,struct.unpack('<34d',rs[k])))
 assert [integer(k) for k in [0,1,2,5,8,9,11,12]]==[1,0,34,0,0,1,0,0]
 h,c=hot_frames[-1]['v'],cold_frames[0]['v']
 assert values(3)==h['head'] and real(4)==0 and values(10)==h['T1'],'ORIGINAL_NATIVE_STORED_H_POND_TEMPERATURE'
 assert c['T0']==values(10),'NATIVE_COLD_INITIAL_THERMAL_WORD_CHANGED'
 assert c['head']!=[] and real(13)==cold_frames[0]['scalar'][1],'NATIVE_COLD_DT_NOT_USED'
 for k in ['dz','porosity','quartz','clay','organic']:assert h[k]==c[k]
 # Original cold initialization reconstructs water from serialized pressure.
 mass=10*sum(dz*(b-a) for dz,a,b in zip(h['dz'],h['water1'],c['water0']))
 eh=legacy_inventory(h,'water1','T1');ec=legacy_inventory(c,'water0','T0')
 assert abs(mass)<=ML,'NATIVE_COLD_INITIAL_WATER_STOCK_JUMP'
 assert abs(ec-eh)<=EL,'NATIVE_COLD_INITIAL_ENERGY_STOCK_JUMP'
 return dict(native_whole_file_bytes_exact=True,native_record_sizes=[len(x) for x in rs],original_serialized_pressure_and_temperature_exact_hot_endpoint=True,cold_initial_temperature_words_exact_original_serialized_hot_temperature=True,serialized_last_dt_used_by_first_cold_step=True,maximum_reconstructed_water_fraction_jump=float(max(abs(b-a) for a,b in zip(h['water1'],c['water0']))),restart_mass_stock_jump_kg_m2=float(mass),restart_energy_stock_jump_J_cm2=float(ec-eh),every_private_original_variable_qualified=False)

def read(bundle,output,expected_producer='d6736f9fe89c933bbaa048efa566df0a32f85f25',expected_compiles=1,expected_links=1):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');b=json.loads((bundle/'BUILD_EXECUTION99.json').read_bytes());source=b['actual_source'];assert source==expected_producer and b['status']=='ORIGINAL99_FULL_TWO_DAY_AND_NATIVE_SPLIT_CONTINUATION_NORMAL_COMPLETION_INDEPENDENT_ENERGY_READ_PENDING'
 assert b['actual_compiles']==expected_compiles and b['actual_links']==expected_links and b['actual_model_processes']==3 and sum('-c' in e['argv'] for e in b['events'])==expected_compiles
 assert all(e['returncode']==0 for e in b['events'][:-3]) and all(e['returncode']==100 for e in b['events'][-3:])
 assert H(git('show',source+':tests/nomacro_science99/original_warm_callback99.f90'))==b['new_callback_source_sha256']==H((bundle/'original_warm_callback99.f90').read_bytes()) and H((bundle/'original99-corrected-full.exe').read_bytes())==b['executable_sha256']
 all_frames={};all_requests={};all_outputs={};case_reports=[];all_controls=[]
 for case in b['cases']:
  label=case['label'];d=bundle/'results'/label;assert case['returncode']==100 and case['swap_ok'] and case['swap_error_bytes']==0 and not case['original_full_CLI_period_censored']
  for name,p in case['result_files'].items():raw=(d/name).read_bytes();assert len(raw)==p['bytes'] and H(raw)==p['sha256']
  assert 'simulation succesfully terminated' in (d/'swap.ok').read_text()
  current=frames((d/'accepted-conservative-water-heat99.bin').read_bytes(),9901);legacy=frames((d/'unpublished-legacy-conduction99.bin').read_bytes(),9900)
  assert len(current)==len(legacy)==case['accepted_corrected_callbacks']
  days=2 if label=='full-two-day' else 1;clock=F(37386 if label=='cold-day2' else 37385);elapsed=F(0)
  requests=[];outputs=[];reports=[];old_reports=[];origin=None;previous=None;maximum_origin_energy=maximum_origin_mass=F(0)
  for k,(f,l) in enumerate(zip(current,legacy)):
   assert f['header'][1:9]==l['header'][1:9] and f['scalar'][:5]==l['scalar'][:5] and f['scalar'][6]==l['scalar'][6]
   assert abs(f['scalar'][0]-(clock+elapsed))<F(1,10**8),'ORIGINAL_FULL_CALENDAR_CLOCK';elapsed+=f['scalar'][1]
   assert all(f['v'][name]==l['v'][name] for name in NAMES if name!='T1');old_reports.append(legacy_check(l))
   p=(d/('e08-request99-'+str(k).zfill(3)+'.bin')).read_bytes();raw=(d/('e08-result99-'+str(k).zfill(3)+'.bin')).read_bytes();v,r=bind(f,p,raw,k);a=audit(p,raw)
   if origin is None:
    origin=v
    if label!='cold-day2':
     depth=F(0)
     for dz,temp in zip(v['dz'],v['T0']):assert abs(temp-(5+15*(depth+dz/2)/200))<F(1,10**12);depth+=dz
     assert depth==200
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
  args=[(d/n).read_bytes() for n in ['late99_BEFORE.bin','late99_AFTER_BAD.bin','late99_AFTER_RETRY.bin','late99_VALID_CANDIDATE.bin','late99_RETRY_CANDIDATE.bin','e08-result99-004.bin']];state=images(*args,current[4],current[3]);ctrl=controls96(requests[0],outputs[0],bad_request,bad_result)
  corrupt=bytearray(args[1]);corrupt[0]^=1
  try:images(args[0],bytes(corrupt),*args[2:],current[4],current[3])
  except AssertionError:ctrl.append(dict(name='refused_trial_altered_one_declared_public_word',refused=True))
  else:raise AssertionError('Accepted changed late refusal public state')
  corrupt=bytearray(args[4]);corrupt[64]^=1
  try:images(*args[:4],bytes(corrupt),args[5],current[4],current[3])
  except AssertionError:ctrl.append(dict(name='valid_direct_retry_one_word_differs',refused=True))
  else:raise AssertionError('Accepted changed direct retry result')
  corrupt=bytearray(outputs[0]);n,index,kind,v,_=packet(requests[0]);_,rr,loc=result(corrupt,n,index,kind)
  for j,t in enumerate(legacy[0]['v']['T1']):struct.pack_into('<d',corrupt,loc['T1']+8*j,float(t))
  try:audit(requests[0],bytes(corrupt))
  except AssertionError:ctrl.append(dict(name='unpublished_legacy_candidate_promoted',refused=True))
  else:raise AssertionError('Accepted unpublished original inventory negative')
  drift=prefix_drift_control(requests,outputs);drift['all_actual_intervals_cell_column_and_reference_checks_pass']=drift.pop('all_ten_individual_cell_column_and_reference_checks_pass');ctrl.append(drift);assert len(ctrl)==12
  all_controls.extend(dict(case=label,**x) for x in ctrl);all_frames[label]=current;all_requests[label]=requests;all_outputs[label]=outputs
  case_reports.append(dict(label=label,accepted_corrected_callbacks=len(current),completed_calendar_days=days,exact_sum_actual_dt_days=float(elapsed),all_original_conduction_candidates_preserved=len(old_reports),original_unpublished_inventory_negatives=sum(x['original_full_sensible_inventory_negative'] for x in old_reports),unpublished_original_conductive_candidates=old_reports,maximum_fixed_origin_energy_residual_J_cm2=float(maximum_origin_energy),maximum_fixed_origin_mass_residual_kg_m2=float(maximum_origin_mass),maximum_cell_energy_residual_J_cm2=max(x['maximum_independent_cell_energy_residual_J_cm2'] for x in reports),maximum_cell_mass_residual_kg_m2=max(x['maximum_water_residual_kg_m2'] for x in reports),maximum_rational_reference_temperature_difference_C=max(x['maximum_rational_temperature_difference_C'] for x in reports),scoped_state=state,reports=reports,negative_actual_E08_mass_trial=negative))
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
 assert len(all_controls)==38
 report=dict(status='INDEPENDENT99_COMPLETE_ORIGINAL_TWO_DAY_SENSIBLE_ENERGY_AND_NATIVE_HOT_COLD_CONTINUATION_PASS',actual_independent_reader_source=actor,actual_model_producer=source,optimization=b['optimization'],cases=case_reports,accepted_corrected_callbacks=sum(x['accepted_corrected_callbacks'] for x in case_reports),original_configured_CLI_periods_normally_completed=3,completed_calendar_days=4,distinct_simulated_calendar_days=2,full_CLI_periods_censored=0,native_restart=native,combined_hot_cold_same_original_origin=combined,maximum_combined_hot_cold_fixed_original_energy_residual_J_cm2=max(abs(x['fixed_original_hot_origin_energy_residual_J_cm2']) for x in combined),maximum_combined_hot_cold_fixed_original_mass_residual_kg_m2=max(abs(x['fixed_original_hot_origin_mass_residual_kg_m2']) for x in combined),uninterrupted_vs_native_cold_endpoint=comparison,actual_real_E08_water_refusals=3,scoped_state_words=352,scoped_direct_retry_cases=3,physical_controls=all_controls,count=len(all_controls),all_original_energy_and_mass_limits_unchanged=True,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,universal_private_rollback_qualified=False,production_default_B1_patch_selected=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0,compiler_executions=0,model_executions=0)
 output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:report[k] for k in ['status','optimization','accepted_corrected_callbacks','original_configured_CLI_periods_normally_completed','count','maximum_combined_hot_cold_fixed_original_energy_residual_J_cm2','maximum_combined_hot_cold_fixed_original_mass_residual_kg_m2']}));return report

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();read(a.bundle,a.output)
