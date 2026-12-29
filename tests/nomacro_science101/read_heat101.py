"""Read actual original heat tables, full inventories, native cold and declared rollback."""
import argparse,copy,json,struct,sys
from fractions import Fraction as F
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science95.read_actual95 import NAMES,inventory as legacy_inventory,capacities as legacy_capacity
from tests.nomacro_science99.read_full99 import frames,restart
from tests.nomacro_science100.common100 import input_text
from tests.nomacro_science101.energy_math101 import packet,result,audit,capacity,EL,ML,TL

def stock(v,water,temp):return sum(dz*c*t for dz,c,t in zip(v['dz'],capacity(v,water),temp))
def origin_gate(origin,v,temp,prescribed):
 e=stock(v,'water1',temp)-stock(origin,'water0',origin['T0'])-prescribed;m=10*sum(dz*(b-a) for dz,a,b in zip(v['dz'],origin['water0'],v['water1']))
 assert abs(e)<=EL,'FIXED_ORIGINAL_ORIGIN_PRESCRIBED_HEAT_ENERGY';assert abs(m)<=ML,'FIXED_ORIGINAL_ORIGIN_WATER';return e,m

def bind(frame,p,raw,index,sign):
 n,k,kind,v,_=packet(p);_,r,_=result(raw,n,k,kind);assert k==index and kind==0 and n==34;f=frame['v'];dt=frame['scalar'][1]
 assert frame['scalar'][2:5]==[F(0)]*3 and v['raw_rate']==sign and v['heat_available']==[True,True]
 heat=F(float(float(dt)*(float(sign)*8.64)));assert v['heat']==[heat,F(0)],'ACTUAL_ORIGINAL_PRESCRIBED_HEAT_CONVERSION_AND_SIGN'
 surface=F(float(r['T1'][0])+float(sign)*8.64*.5*float(f['dz'][0])/float(f['conductivity'][0]));assert abs(frame['scalar'][5]-surface)<=TL,'ORIGINAL_TOP_SURFACE_PUBLICATION'
 assert all(x==0 for x in f['root']+f['immobile']+f['irrigation']);assert all(x>0 for x in f['dz']+f['distance']+f['conductivity'])
 assert v['dz']==f['dz'] and v['porosity']==f['porosity'] and v['water0']==f['water0'] and v['water1']==f['water1'] and v['T0']==f['T0'] and r['T1']==f['T1']
 expected=[F(float((fq*2660*800+fc*2650*900+fo*1300*1920)/10**6)) for fq,fc,fo in zip(f['quartz'],f['clay'],f['organic'])];assert v['solid']==expected,'ORIGINAL_RATIONAL_MATERIAL_SOURCE_BINDING'
 g=[F(float(float(dt)*float(f['conductivity'][i]))/float(f['distance'][i])) for i in range(1,n)];assert v['g']==g,'ORIGINAL_ACTUAL_CONDUCTANCE_BINDING'
 water=[F(0)]+[F(float(-dt*f['q'][i])) for i in range(1,n)]+[F(0)];assert v['water']==water and v['gas']==[-x for x in water],'ORIGINAL_WATER_AND_EXPLICIT_FIXED_PORE_GAS_BINDING';return v,r

def legacy_check(row,heat):
 v=row['v'];dt=row['scalar'][1];n=34;flux=[heat]+[dt*v['conductivity'][i]*(v['T1'][i-1]-v['T1'][i])/v['distance'][i] for i in range(1,n)]+[F(0)]
 residual=[v['dz'][i]*v['capacity'][i]*(v['T1'][i]-v['T0'][i])-(flux[i]-flux[i+1]) for i in range(n)];assert max(map(abs,residual))<=EL and abs(sum(residual))<=EL,'ORIGINAL_PRESCRIBED_CONDUCTION_BALANCE'
 change=legacy_inventory(v,'water1','T1')-legacy_inventory(v,'water0','T0');q=[F(0)]+v['q'][1:34]+[F(0)];mass=[v['dz'][i]*(v['water1'][i]-v['water0'][i])-dt*(q[i+1]-q[i]) for i in range(n)];bound=(F(418,100)-F(1212,10**6))*max(map(abs,v['T0']+v['T1']))*sum(map(abs,mass));c0,c1=legacy_capacity(v,'water0'),legacy_capacity(v,'water1');assert max(abs(v['capacity'][i]-(c0[i]+c1[i])/2)*v['dz'][i]*max(map(abs,v['T0']+v['T1'])) for i in range(n))<=EL
 return dict(original_conduction_maximum_cell_residual_J_cm2=float(max(map(abs,residual))),original_inventory_change_J_cm2=float(change),actual_prescribed_exterior_heat_J_cm2=float(heat),original_full_sensible_energy_residual_J_cm2=float(change-heat),water_error_enthalpy_bound_J_cm2=float(bound),original_full_sensible_inventory_negative=abs(change-heat)>EL+bound)

def images(before,bad_water,bad_heat,retry,first,again,main,frame,previous):
 assert before==bad_water==bad_heat==retry,'REFUSED_TRIAL_OR_RETRY_CHANGED_DECLARED_PUBLIC_IMAGE';assert first==again==main,'DIRECT_RETRY_DIFFERS_FROM_UNPUBLISHED_VALID_CANDIDATE'
 n=34;assert len(before)==8*(10*n+12);v=list(map(F,struct.unpack_from('<'+str(10*n+8)+'d',before)));ints=struct.unpack_from('<4q',before,8*(10*n+8));assert ints[-1]==4;f=frame['v'];p=previous['v']
 assert v[:n]==f['T0'] and v[n:2*n]==p['capacity'] and v[2*n:3*n]==p['conductivity']
 assert v[3*n:4*n]==f['head'] and v[4*n:5*n]==f['water1'] and v[5*n:6*n]==f['water0'] and v[6*n:7*n+1]==f['q']
 assert v[7*n+1:8*n+1]==f['root'] and v[8*n+1:9*n+1]==f['immobile'] and v[9*n+1:10*n+1]==f['irrigation']
 assert v[10*n+1]==previous['scalar'][5] and v[10*n+3:10*n+6]==[F(0)]*3 and v[10*n+6:10*n+8]==frame['scalar'][:2]
 return dict(words=352,accepted_callbacks_before_refusals=4,real_water_refusal_status=2,real_missing_heat_refusal_status=5,refusal_and_direct_retry_images_exact=True,all_valid_candidate_and_direct_retry_result_bytes_exact=True,private_original_variables_not_in_image_qualified=False)

def drift_control(requests,outputs):
 origin=packet(requests[0])[3];column=sum(d*c for d,c in zip(origin['dz'],capacity(origin,'water0')));delta=float(F(4,5)*EL/column);amount=F(0)
 for k,(p,raw) in enumerate(zip(requests,outputs)):
  n,index,kind,v,ploc=packet(p);_,r,rloc=result(raw,n,index,kind);bp=bytearray(p);br=bytearray(raw)
  for j in range(n):struct.pack_into('<d',bp,ploc['T0']+8*j,float(v['T0'][j])+k*delta);struct.pack_into('<d',br,rloc['T1']+8*j,float(r['T1'][j])+(k+1)*delta)
  audit(bytes(bp),bytes(br));amount+=sum(v['heat']);last_v=packet(bp)[3];last=result(br,n,index,kind)[1]['T1']
 try:origin_gate(origin,last_v,last,amount)
 except AssertionError as e:assert str(e)=='FIXED_ORIGINAL_ORIGIN_PRESCRIBED_HEAT_ENERGY';return dict(name='each_interval_within_gate_but_accumulated_fixed_origin_drift',refused=True,all_individual_interval_and_rational_reference_checks_pass=True,origin_energy_residual_J_cm2=float(stock(last_v,'water1',last)-stock(origin,'water0',origin['T0'])-amount))
 raise AssertionError('Accumulated within-interval drift accepted')

def controls(request,raw,bad,heatbad,frame,sign,state_args,previous):
 n,index,kind,v,ploc=packet(request);_,r,rloc=result(raw,n,index,kind);mutations=[('truncated_output',request,raw[:-1])]
 b=bytearray(raw);i,j=n//2,n//2+1;c1=capacity(v,'water1');delta=F(1,100);struct.pack_into('<d',b,rloc['T1']+i*8,float(r['T1'][i]+delta));struct.pack_into('<d',b,rloc['T1']+j*8,float(r['T1'][j]-delta*v['dz'][i]*c1[i]/(v['dz'][j]*c1[j])));_,rr,_=result(b,n,index,kind);assert abs(sum(v['dz'][k]*c1[k]*(rr['T1'][k]-r['T1'][k]) for k in range(n)))<=EL;mutations.append(('opposite_T_errors_column_inventory_preserved',request,b))
 b=bytearray(request);struct.pack_into('<d',b,ploc['solid'],float(v['solid'][0]+F(1,100)));mutations.append(('foreign_original_material_stock',b,raw))
 b=bytearray(request);fi=n//2;struct.pack_into('<d',b,ploc['water']+fi*8,float(-v['water'][fi]));struct.pack_into('<d',b,ploc['gas']+fi*8,float(v['water'][fi]));mutations.append(('flipped_internal_enthalpy_transport',b,raw))
 b=bytearray(request)
 for k in range(n+1):struct.pack_into('<d',b,ploc['gas']+k*8,0.)
 mutations.append(('omitted_compensating_gas',b,raw));b=bytearray(raw);struct.pack_into('<d',b,rloc['global']+8,0.);mutations.append(('prescribed_exterior_heat_omitted_from_book',request,b));b=bytearray(raw);struct.pack_into('<d',b,rloc['T1'],float(r['T1'][0]+1));mutations.append(('foreign_accepted_temperature',request,b))
 for label,value in [('wrong_prescribed_heat_sign',-v['heat'][0]),('missing_prescribed_heat_amount',F(0)),('wrong_W_m2_to_J_cm2_day_conversion',v['heat'][0]/F(8.64))]:
  b=bytearray(request);struct.pack_into('<d',b,ploc['heat'],float(value));mutations.append((label,b,raw))
 b=bytearray(request);struct.pack_into('<d',b,ploc['raw_rate'],-sign);mutations.append(('foreign_original_heat_table_source_binding',b,raw))
 for label,(p,rdata) in [('water_refusal_promoted',bad),('missing_heat_refusal_promoted',heatbad)]:
  b=bytearray(rdata);struct.pack_into('<q',b,4*8,0);struct.pack_into('<q',b,5*8,1);mutations.append((label,p,b))
 refused=[]
 for name,p,rdata in mutations:
  try:
   audit(bytes(p),bytes(rdata))
   if packet(p)[2]==0:bind(frame,bytes(p),bytes(rdata),index,sign)
  except (AssertionError,struct.error) as e:refused.append(dict(name=name,reason=str(e),refused=True))
  else:raise AssertionError(('Accepted invalid101 physical/source/role control',name))
 for slot,label in [(1,'water_refusal_changed_one_public_word'),(2,'heat_refusal_changed_one_public_word'),(5,'direct_retry_changed_one_candidate_word')]:
  values=list(state_args);b=bytearray(values[slot]);b[0]^=1;values[slot]=bytes(b)
  try:images(*values,previous[0],previous[1])
  except AssertionError:refused.append(dict(name=label,refused=True))
  else:raise AssertionError('Accepted forged rollback/retry image')
 return refused

def read(bundle,output,expected_source='be0a63b77e9af7627a8bac069a978e339e34f579'):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');b=json.loads((bundle/'BUILD101.json').read_bytes());assert b['actual_source']==expected_source and b['status']=='ORIGINAL101_PRESCRIBED_HEAT_FULL_AND_NATIVE_COLD_EXECUTED_INDEPENDENT_ENERGY_READ_PENDING' and b['actual_compiles']==b['actual_links']==1 and b['actual_model_processes']==6
 assert H((bundle/'original_heat_callback101.f90').read_bytes())==b['new_callback_sha256']==H(git('show',expected_source+':tests/nomacro_science101/original_heat_callback101.f90')) and H((bundle/'original101-prescribed-heat.exe').read_bytes())==b['executable_sha256']
 for name,row in b['materialized_original_product_locators'].items():assert H((bundle/name).read_bytes())==row['sha256']
 c=json.loads(git('show',expected_source+':tests/nomacro_science101/PROSPECTIVE_PRESCRIBED_HEAT101_V1.json'));a95=RetainedArchive(c['original95']);profiles=[];allcontrols=[]
 for profile in b['profiles']:
  sign=profile['top_prescribed_flux_W_m2'];assert sign in [1,-1];root=bundle/'results'/profile['label'];cases=[];route_frames={};route_requests={};route_outputs={}
  for case in profile['cases']:
   label=case['route'];d=root/label;assert case['returncode']==100 and case['swap_ok'] and case['swap_error_bytes']==0 and not case['censored']
   for name,row in case['result_files'].items():raw=(d/name).read_bytes();assert len(raw)==row['bytes'] and H(raw)==row['sha256']
   for logical in a95.manifest['files']:
    if not logical.startswith('prepared/cases-v5/case1/'):continue
    name=Path(logical).name;raw=a95.read(logical)
    if name=='swap.swp':assert (d/name).read_text(encoding='cp1252')==input_text(raw,label)
    elif name!='zero95.tgs':assert (d/name).read_bytes()==raw
   table=(d/'zero95.tgs').read_text(encoding='cp1252');rows=[x.split() for x in table.splitlines() if x.strip() and not x.lstrip().startswith('*')];assert rows==[['DATET','TGTOP']]+[['2002-05-'+str(day).zfill(2),str(sign)+'.0'] for day in [9,10,11]],'EXPLICIT_ORIGINAL_PRESCRIBED_TABLE_BINDING'
   current=frames((d/'accepted-conservative-water-heat101.bin').read_bytes(),10101);old=frames((d/'unpublished-legacy-conduction101.bin').read_bytes(),10100);assert len(current)==len(old)==case['accepted_callbacks'];clock=F(37386 if label=='cold-day2' else 37385);elapsed=F(0);amount=F(0);origin=None;previous=None;requests=[];outputs=[];reports=[];legacy=[]
   for k,(f,l) in enumerate(zip(current,old)):
    assert f['header'][1:9]==l['header'][1:9] and f['scalar'][:5]==l['scalar'][:5] and all(f['v'][name]==l['v'][name] for name in NAMES if name!='T1');assert abs(f['scalar'][0]-(clock+elapsed))<F(1,10**8);elapsed+=f['scalar'][1]
    p=(d/('e08-request101-'+str(k).zfill(3)+'.bin')).read_bytes();raw=(d/('e08-result101-'+str(k).zfill(3)+'.bin')).read_bytes();v,r=bind(f,p,raw,k,sign);a=audit(p,raw);amount+=sum(v['heat']);legacy.append(legacy_check(l,sum(v['heat'])))
    if origin is None:
     origin=v
     if label!='cold-day2':
      depth=F(0)
      for dz,t in zip(v['dz'],v['T0']):assert abs(t-(5+15*(depth+dz/2)/200))<F(1,10**12);depth+=dz
      assert depth==200
    else:assert v['T0']==previous['T1'] and v['water0']==previous['water1'] and all(v[name]==origin[name] for name in ['dz','porosity','solid'])
    e,m=origin_gate(origin,v,r['T1'],amount);a.update(fixed_original_origin_energy_residual_J_cm2=float(e),fixed_original_origin_mass_residual_kg_m2=float(m));reports.append(a);requests.append(p);outputs.append(raw);previous=dict(T1=r['T1'],water1=v['water1'])
   days=2 if label=='full-two-day' else 1;assert abs(elapsed-days)<F(1,10**12),'ORIGINAL_CONFIGURED_FULL_PERIOD_CLOCK';assert abs(amount-sign*F(8.64)*elapsed)<=F(1,10**12)
   bad=tuple((d/n).read_bytes() for n in ['late101_BAD_REQUEST.bin','late101_BAD_RESULT.bin']);heatbad=tuple((d/n).read_bytes() for n in ['late101_HEAT_BAD_REQUEST.bin','late101_HEAT_BAD_RESULT.bin']);assert audit(*bad)['actual_E08_status']==2 and audit(*heatbad)['actual_E08_status']==5
   valid=packet(requests[4])[3];invalid=packet(heatbad[0])[3];assert invalid['heat_available']==[False,True] and all(invalid[n]==valid[n] for n in valid if n!='heat_available')
   invalid=packet(bad[0])[3];assert all(invalid[n]==valid[n] for n in valid if n not in ['water','gas']);expected=list(valid['water']);expected[16]=F(float(expected[16])+1e-4);assert invalid['water']==expected and invalid['gas']==[-x for x in expected]
   args=[(d/n).read_bytes() for n in ['late101_BEFORE.bin','late101_AFTER_BAD.bin','late101_AFTER_HEAT_BAD.bin','late101_AFTER_RETRY.bin','late101_VALID_CANDIDATE.bin','late101_RETRY_CANDIDATE.bin','e08-result101-004.bin']];state=images(*args,current[4],current[3]);ctrl=controls(requests[0],outputs[0],bad,heatbad,current[0],sign,args,(current[4],current[3]));ctrl.append(drift_control(requests,outputs));allcontrols.extend(dict(profile=profile['label'],route=label,**x) for x in ctrl)
   cases.append(dict(route=label,accepted_callbacks=len(current),completed_days=days,actual_prescribed_total_heat_J_cm2=float(amount),maximum_cell_energy_residual_J_cm2=max(x['maximum_independent_cell_energy_residual_J_cm2'] for x in reports),maximum_fixed_origin_energy_residual_J_cm2=max(abs(x['fixed_original_origin_energy_residual_J_cm2']) for x in reports),maximum_cell_mass_residual_kg_m2=max(x['maximum_water_residual_kg_m2'] for x in reports),maximum_fixed_origin_mass_residual_kg_m2=max(abs(x['fixed_original_origin_mass_residual_kg_m2']) for x in reports),maximum_rational_temperature_difference_C=max(x['maximum_rational_temperature_difference_C'] for x in reports),original_unpublished_inventory_negatives=sum(x['original_full_sensible_inventory_negative'] for x in legacy),legacy=legacy,scoped_state=state,reports=reports,physical_controls_refused=ctrl));route_frames[label]=current;route_requests[label]=requests;route_outputs[label]=outputs
  hot=route_frames['hot-day1'];cold=route_frames['cold-day2'];raw=(root/'hot-day1/result.end').read_bytes();native=restart(hot,cold,raw,(root/'cold-day2/restart.end').read_bytes());origin=packet(route_requests['hot-day1'][0])[3];amount=F(0);combined=[]
  for label in ['hot-day1','cold-day2']:
   for p,raw in zip(route_requests[label],route_outputs[label]):n,k,kind,v,_=packet(p);_,rr,_=result(raw,n,k,kind);amount+=sum(v['heat']);e,m=origin_gate(origin,v,rr['T1'],amount);combined.append(dict(route=label,energy_residual_J_cm2=float(e),mass_residual_kg_m2=float(m)))
  for field,delta in [('T0',F(1,1000)),('water0',F(1,10000))]:
   changed=copy.deepcopy(cold);changed[0]['v'][field][0]+=delta
   try:restart(hot,changed,(root/'hot-day1/result.end').read_bytes(),(root/'cold-day2/restart.end').read_bytes())
   except AssertionError:allcontrols.append(dict(profile=profile['label'],name='native_cold_'+field+'_stock_jump',refused=True))
   else:raise AssertionError('Accepted cold stock jump')
  changed=copy.deepcopy(v);wrong_amount=-amount
  try:origin_gate(origin,changed,rr['T1'],wrong_amount)
  except AssertionError:allcontrols.append(dict(profile=profile['label'],name='wrong_cumulative_hot_cold_prescribed_heat_sign',refused=True))
  else:raise AssertionError('Accepted wrong cumulative exterior heat')
  end_full=route_frames['full-two-day'][-1]['v'];end_cold=cold[-1]['v'];assert all(end_full[k]==end_cold[k] for k in NAMES);assert (root/'full-two-day/result.end').read_bytes()==(root/'cold-day2/result.end').read_bytes()
  profiles.append(dict(profile=profile['label'],top_prescribed_flux_W_m2=sign,cases=cases,native_restart=native,combined_hot_cold_origin=combined,maximum_combined_hot_cold_energy_residual_J_cm2=max(abs(x['energy_residual_J_cm2']) for x in combined),maximum_combined_hot_cold_mass_residual_kg_m2=max(abs(x['mass_residual_kg_m2']) for x in combined),whole_original_native_endpoint_bytes_exact=True,all_selected_native_endpoint_fields_exact=True))
 report=dict(status='INDEPENDENT101_ORIGINAL_PRESCRIBED_HEAT_FULL_SENSIBLE_ENERGY_NATIVE_CONTINUATION_AND_TWO_REAL_REFUSALS_PASS',actual_independent_reader_source=actor,actual_model_source=expected_source,optimization=b['optimization'],profiles=profiles,accepted_callbacks=b['accepted_callbacks'],physical_controls_refused=allcontrols,count=len(allcontrols),actual_real_water_refusals=6,actual_real_heat_refusals=6,scoped_state_words=352,whole_SWAP_energy_qualified=False,production_default_B1_patch_selected=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:report[k] for k in ['status','optimization','accepted_callbacks','count','actual_real_heat_refusals']}));return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();read(a.bundle,a.output)
