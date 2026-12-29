"""Independent exact inventory, original source binding, prefix energy and refusal images."""
import argparse,copy,json,math,struct,sys
from fractions import Fraction as F
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science95.read_actual95 import NAMES,capacities as legacy_capacity,inventory as legacy_inventory
from tests.nomacro_science96.read_actual96 import packet,result,audit,capacity,controls as controls96,EL,ML
def frames(raw,magic):
 offset=0;rows=[]
 while offset<len(raw):
  assert len(raw)-offset>=128;h=struct.unpack_from('<9q7d',raw,offset);assert h[:2]==(magic,34) and h[2]==len(rows)+1 and h[3:9]==(0,0,6,0,3,1)
  n=34;pos=offset+128;v={};loc={}
  for k in NAMES:
   count=n+int(k in ['distance','q']);values=struct.unpack_from('<'+str(count)+'d',raw,pos);assert all(math.isfinite(x) for x in values);v[k]=list(map(F,values));loc[k]=pos;pos+=8*count
  assert pos==offset+144+136*n;rows.append(dict(header=h,scalar=list(map(F,h[-7:])),v=v,loc=loc,offset=offset));offset=pos
 assert offset==len(raw) and len(rows)==10;return rows
def stored(v,water,temp):return sum(dz*c*t for dz,c,t in zip(v['dz'],capacity(v,water),temp))
def origin_gate(origin,v,temp):
 energy=stored(v,'water1',temp)-stored(origin,'water0',origin['T0']);mass=10*sum(dz*(b-a) for dz,a,b in zip(v['dz'],origin['water0'],v['water1']))
 assert abs(energy)<=EL,'FIXED_ORIGIN_FULL_PREFIX_ENERGY';assert abs(mass)<=ML,'FIXED_ORIGIN_FULL_PREFIX_MASS';return energy,mass
def legacy_check(row):
 v=row['v'];dt=row['scalar'][1];n=34;flux=[F(0)]+[dt*v['conductivity'][i]*(v['T1'][i-1]-v['T1'][i])/v['distance'][i] for i in range(1,n)]+[F(0)]
 residual=[v['dz'][i]*v['capacity'][i]*(v['T1'][i]-v['T0'][i])-(flux[i]-flux[i+1]) for i in range(n)];assert max(map(abs,residual))<=EL and abs(sum(residual))<=EL
 stock=legacy_inventory(v,'water1','T1')-legacy_inventory(v,'water0','T0');q=[F(0)]+v['q'][1:34]+[F(0)];m=[v['dz'][i]*(v['water1'][i]-v['water0'][i])-dt*(q[i+1]-q[i]) for i in range(n)];bound=(F(418,100)-F(1212,10**6))*max(map(abs,v['T0']+v['T1']))*sum(map(abs,m));assert abs(stock)>EL+bound,'UNPUBLISHED_ORIGINAL_HEAT_NEGATIVE_CHANGED_ROLE'
 c0,c1=legacy_capacity(v,'water0'),legacy_capacity(v,'water1');assert max(abs(v['capacity'][i]-(c0[i]+c1[i])/2)*v['dz'][i]*max(map(abs,v['T0']+v['T1'])) for i in range(n))<=EL
 return dict(original_conduction_maximum_cell_residual_J_cm2=float(max(map(abs,residual))),unpublished_original_sensible_inventory_change_J_cm2=float(stock),measured_water_error_enthalpy_bound_J_cm2=float(bound),original_full_sensible_energy_qualified=False)
def bind(frame,request,raw,index):
 n,k,kind,v,_=packet(request);_,r,_=result(raw,n,k,kind);assert k==index and kind==0 and n==34;f=frame['v'];dt=frame['scalar'][1]
 assert frame['scalar'][2:5]==[F(0)]*3 and frame['scalar'][5]==f['T1'][0]
 assert all(x==0 for x in f['root']+f['immobile']+f['irrigation']);assert all(x>0 for x in f['dz']+f['distance']+f['conductivity'])
 assert v['dz']==f['dz'] and v['porosity']==f['porosity'] and v['water0']==f['water0'] and v['water1']==f['water1'] and v['T0']==f['T0'] and r['T1']==f['T1']
 expected=[F(float((fq*2660*800+fc*2650*900+fo*1300*1920)/10**6)) for fq,fc,fo in zip(f['quartz'],f['clay'],f['organic'])];assert v['solid']==expected,'ORIGINAL_EXACT_RATIONAL_MATERIAL_BINDING'
 conductance=[F(float(float(dt)*float(f['conductivity'][i]))/float(f['distance'][i])) for i in range(1,n)];assert v['g']==conductance,'ORIGINAL_ACTUAL_BINARY64_CONDUCTANCE_BINDING'
 water=[F(0)]+[F(float(-dt*f['q'][i])) for i in range(1,n)]+[F(0)];assert v['water']==water and v['gas']==[-x for x in water],'ORIGINAL_INTERCELL_WATER_AND_DECLARED_GAS_BINDING'
 return v,r
def images(before,bad,retry,first,again,main,frame,previous):
 assert before==bad==retry,'REFUSED_TRIAL_OR_RETRY_CHANGED_DECLARED_PUBLIC_WATER_THERMAL_IMAGE';assert first==again==main,'DIRECT_RETRY_DIFFERS_FROM_UNPUBLISHED_VALID_CANDIDATE'
 n=34;assert len(before)==8*(10*n+12);v=list(map(F,struct.unpack_from('<'+str(10*n+8)+'d',before)));ints=struct.unpack_from('<4q',before,8*(10*n+8));assert ints[-1]==4
 f=frame['v'];p=previous['v'];assert v[:n]==f['T0'] and v[n:2*n]==p['capacity'] and v[2*n:3*n]==p['conductivity']
 assert v[3*n:4*n]==f['head'] and v[4*n:5*n]==f['water1'] and v[5*n:6*n]==f['water0'] and v[6*n:7*n+1]==f['q']
 assert v[7*n+1:8*n+1]==f['root'] and v[8*n+1:9*n+1]==f['immobile'] and v[9*n+1:10*n+1]==f['irrigation']
 assert v[10*n+1]==p['T1'][0] and v[10*n+3:10*n+6]==[F(0)]*3 and v[10*n+6:10*n+8]==frame['scalar'][:2]
 return dict(words=10*n+12,all_declared_thermal_and_observed_original_water_fields_bound_to_actual_callbacks=True,accepted_callbacks_before_refusal=4,refusal_and_direct_retry_images_exact=True,all_valid_candidate_and_direct_retry_result_bytes_exact=True,private_original_variables_not_in_declared_image_qualified=False)
def prefix_drift_control(requests,results):
 # An interval residual below EL must not hide accumulated fixed-origin drift.
 origin=packet(requests[0])[3];column=sum(dz*c for dz,c in zip(origin['dz'],capacity(origin,'water0')));delta=float(F(4,5)*EL/column);last=None;last_v=None
 for k,(p,raw) in enumerate(zip(requests,results)):
  n,index,kind,v,ploc=packet(p);_,r,rloc=result(raw,n,index,kind);bp=bytearray(p);br=bytearray(raw)
  for j in range(n):struct.pack_into('<d',bp,ploc['T0']+8*j,float(v['T0'][j])+k*delta);struct.pack_into('<d',br,rloc['T1']+8*j,float(r['T1'][j])+(k+1)*delta)
  audit(bytes(bp),bytes(br));last_v=packet(bp)[3];last=result(br,n,index,kind)[1]['T1']
 try:origin_gate(origin,last_v,last)
 except AssertionError as e:assert str(e)=='FIXED_ORIGIN_FULL_PREFIX_ENERGY';return dict(name='each_interval_within_gate_but_accumulated_fixed_origin_energy_drift',refused=True,all_ten_individual_cell_column_and_reference_checks_pass=True,origin_energy_J_cm2=float(stored(last_v,'water1',last)-stored(origin,'water0',origin['T0'])))
 raise AssertionError('Accumulated within-interval drift accepted as full-origin closure')
def read(bundle,output,expected_producer='68259efeda17cee06d9924415d616ffd4484d6b8',expected_compiles=1,expected_links=1):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');b=json.loads((bundle/'BUILD_EXECUTION98.json').read_bytes());source=b['actual_source'];assert source==expected_producer and b['status']=='BOUNDED98_ORIGINAL_CONSERVATIVE_CALLBACK_AND_LATE_REFUSAL_RETRY_EXECUTED_INDEPENDENT_BALANCE_READ_PENDING'
 assert b['actual_compiles']==expected_compiles and b['actual_links']==expected_links and b['actual_model_processes']==1 and b['events'][-1]['returncode']==98 and all(e['returncode']==0 for e in b['events'][:-1]) and sum('-c' in e['argv'] for e in b['events'])==expected_compiles and b['accepted_corrected_callbacks']==10 and b['actual_E08_trial_calls']==12 and b['actual_real_E08_water_refusals']==1
 assert H(git('show',source+':tests/nomacro_science98/original_warm_callback98.f90'))==b['new_callback_source_sha256']==H((bundle/'original_warm_callback98.f90').read_bytes()) and H((bundle/'original98-corrected-prefix.exe').read_bytes())==b['executable_sha256']
 d=bundle/'results'
 for name,p in b['result_files'].items():raw=(d/name).read_bytes();assert len(raw)==p['bytes'] and H(raw)==p['sha256']
 current=frames((d/'accepted-conservative-water-heat98.bin').read_bytes(),9801);legacy=frames((d/'unpublished-legacy-conduction98.bin').read_bytes(),9800);requests=[];outputs=[];reports=[];old_reports=[];origin=None;previous=None;maximum_origin_energy=maximum_origin_mass=F(0)
 for k,(f,l) in enumerate(zip(current,legacy)):
  assert f['header'][1:9]==l['header'][1:9] and f['scalar'][:5]==l['scalar'][:5] and f['scalar'][6]==l['scalar'][6]
  assert all(f['v'][name]==l['v'][name] for name in NAMES if name!='T1');old_reports.append(legacy_check(l))
  p=(d/('e08-request98-'+str(k).zfill(3)+'.bin')).read_bytes();raw=(d/('e08-result98-'+str(k).zfill(3)+'.bin')).read_bytes();v,r=bind(f,p,raw,k);a=audit(p,raw)
  if origin is None:
   origin=v;depth=F(0)
   for dz,temp in zip(v['dz'],v['T0']):assert abs(temp-(5+15*(depth+dz/2)/200))<F(1,10**12);depth+=dz
   assert depth==200
  else:
   assert v['T0']==previous['T1'] and v['water0']==previous['water1']
   for name in ['dz','porosity','solid']:assert v[name]==origin[name]
  e,m=origin_gate(origin,v,r['T1']);maximum_origin_energy=max(maximum_origin_energy,abs(e));maximum_origin_mass=max(maximum_origin_mass,abs(m));a.update(actual_callback=k+1,fixed_origin_energy_residual_J_cm2=float(e),fixed_origin_mass_residual_kg_m2=float(m));reports.append(a);previous=dict(T1=r['T1'],water1=v['water1']);requests.append(p);outputs.append(raw)
 bad_request=(d/'late98_BAD_REQUEST.bin').read_bytes();bad_result=(d/'late98_BAD_RESULT.bin').read_bytes();negative=audit(bad_request,bad_result);assert negative['actual_E08_status']==2 and not negative['produced']
 _,_,_,valid,_=packet(requests[4]);_,_,_,invalid,_=packet(bad_request)
 for name in valid:
  if name not in ['water','gas']:assert valid[name]==invalid[name]
 expected=list(valid['water']);expected[16]=F(float(expected[16])+1e-4);assert invalid['water']==expected and invalid['gas']==[-x for x in expected]
 args=[(d/n).read_bytes() for n in ['late98_BEFORE.bin','late98_AFTER_BAD.bin','late98_AFTER_RETRY.bin','late98_VALID_CANDIDATE.bin','late98_RETRY_CANDIDATE.bin','e08-result98-004.bin']];state=images(*args,current[4],current[3]);ctrl=controls96(requests[0],outputs[0],bad_request,bad_result)
 corrupt=bytearray(args[1]);corrupt[0]^=1
 try:images(args[0],bytes(corrupt),*args[2:],current[4],current[3])
 except AssertionError:ctrl.append(dict(name='refused_trial_altered_one_declared_public_word',refused=True))
 else:raise AssertionError('Accepted changed late refusal public state')
 corrupt=bytearray(args[4]);corrupt[64]^=1
 try:images(*args[:4],bytes(corrupt),args[5],current[4],current[3])
 except AssertionError:ctrl.append(dict(name='valid_direct_retry_one_word_differs',refused=True))
 else:raise AssertionError('Accepted changed direct retry result')
 raw=bytearray(outputs[0]);n,index,kind,v,_=packet(requests[0]);_,rr,loc=result(raw,n,index,kind)
 for j,t in enumerate(legacy[0]['v']['T1']):struct.pack_into('<d',raw,loc['T1']+8*j,float(t))
 try:audit(requests[0],bytes(raw))
 except AssertionError:ctrl.append(dict(name='unpublished_legacy_conduction_candidate_promoted_to_conservative_acceptance',refused=True))
 else:raise AssertionError('Accepted original heat inventory negative as corrected state')
 ctrl.append(prefix_drift_control(requests,outputs));assert len(ctrl)==12
 r=dict(status='INDEPENDENT98_ACTUAL_ORIGINAL_CORRECTED_CALLBACK_EVERY_CELL_FULL_PREFIX_ENERGY_STRICT_WATER_AND_LATE_REFUSAL_DIRECT_RETRY_PASS',actual_independent_reader_source=actor,actual_model_producer=source,optimization=b['optimization'],accepted_corrected_callbacks=10,actual_original_thermal_calls=10,actual_E08_trial_calls=12,actual_E08_positive_calls=11,actual_real_E08_water_refusals=1,actual_original_frame_bindings_rederived=10,maximum_cell_energy_residual_J_cm2=max(x['maximum_independent_cell_energy_residual_J_cm2'] for x in reports),maximum_fixed_origin_energy_residual_J_cm2=float(maximum_origin_energy),maximum_cell_mass_residual_kg_m2=max(x['maximum_water_residual_kg_m2'] for x in reports),maximum_fixed_origin_mass_residual_kg_m2=float(maximum_origin_mass),maximum_rational_reference_temperature_difference_C=max(x['maximum_rational_temperature_difference_C'] for x in reports),reports=reports,unpublished_original_conductive_candidates=old_reports,original_heat_inventory_negatives_preserved=10,scoped_state=state,negative_actual_E08_mass_trial=negative,physical_controls=ctrl,count=len(ctrl),all_original_energy_and_mass_limits_unchanged=True,all_original_source_frame_request_result_and_scoped_image_bytes_preserved=True,full_CLI_period_censored=True,completed_calendar_days=0,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,universal_private_rollback_qualified=False,production_default_B1_patch_selected=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:r[k] for k in ['status','optimization','count','maximum_cell_energy_residual_J_cm2','maximum_fixed_origin_energy_residual_J_cm2','maximum_cell_mass_residual_kg_m2','maximum_fixed_origin_mass_residual_kg_m2','maximum_rational_reference_temperature_difference_C']}));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();read(a.bundle,a.output)
