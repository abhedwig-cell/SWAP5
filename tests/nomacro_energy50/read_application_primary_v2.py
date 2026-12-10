"""Independent actual-water primary phase stock, complete exterior and every parent."""
import argparse,copy,hashlib,json,math,pathlib,struct,sys,time
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy50.source import check
from tests.nomacro_energy50.native_words_primary_v2 import owner,primary_inventory,coverage,state_coverage
from tests.nomacro_energy50.primary_v2_native import native_body,checkpoint
from tests.nomacro_energy50.primary_v2_arithmetic import qualify_phase,graph,cell,statistics,ENC
from tests.nomacro_energy50.reference import EX,S,LIMIT as SI_LIMIT,MASS,TARGET,no_root,water
from tests.nomacro_energy50.read_owned_primary_v2 import scalar_close
from tests.nomacro_energy39.reference import stock,exterior,atmosphere,same
from tests.nomacro_energy42.reference import phase_input,atmosphere_input,joint
from tests.nomacro_energy33.reference import Record,inventory,near
from tests.nomacro_energy48.cache_fixture import normalize
from app.soil_energy08.protocol import frames,read_request,read_result
H=lambda b:hashlib.sha256(b).hexdigest();LIMIT=D('1e-9')
def caloric_case(previous,dt,peva,atmos,k):
 return dict(cp=2100.,tmin=-50.,tmax=50.,phase_known=1,phase_owner=1,liquid=previous['phase'][0],ice=float(previous['phase_mass']-EX(previous['phase'][0])),t=previous['phase'][2],phase_temperature_known=1,snow=0.,rain=0.,snow_t=-5.,rain_t=15.,open_known=1,open_owner=1,snow_t_known=1,rain_t_known=1,sublimation=10*peva*dt,retention=7/93,k=k,**dict(zip(['shortwave','longwave','seconds','albedo','emissivity','sigma','air_contact','air_t'],atmos)))
def cache_soil(cache,r):
 s=cache['soil'];assert s['status']==0 and s['produced']and s['complete_for_soil_contract']and not s['full_swap_energy_complete']and not s['top_temperature_constrained']and s['top_reaction_energy']==0
 for key,other in [('temperature','temperature'),('conductive_energy','conductive'),('water_energy','water'),('gas_energy','gas'),('cell_storage_change','storage'),('cell_external_energy','external'),('cell_residual','residual')]:assert s[key]==r[other]
 assert [s[k]for k in ['storage_change','external_energy','residual']]==r['balance']
def inspect(directory,output):
 scope=check();start=time.monotonic();execution=json.loads((directory/'EXECUTION.json').read_bytes());assert execution['status']=='ACTUAL_NEW_PRIMARY_PHASE_MASS_V2_APPLICATION_EXECUTED_INDEPENDENT_QUALIFICATION_PENDING'
 binding=json.loads((directory/'BINDING.json').read_bytes());assert H(ENC(binding))==execution['binding_sha256']
 schema=coverage();primary_schema=state_coverage();records={};days={};maxcell=D(0);maxinterval=D(0);maxorigin=D(0);maxmass=D(0);maxproxy=D(0);rootproof={}
 witness=output.with_name(output.stem+'_PARENT_WITNESS.jsonl');witness.parent.mkdir(parents=True,exist_ok=True)
 with localcontext()as ctx:
  ctx.prec=100;origin=ext=mass_origin=mass_ext=None;previous=None
  if execution['start_day']:
   previous=native_body((directory/'origin/macro.bin').read_bytes());assert previous['identity']==execution['binding_sha256'];origin,ext,mass_origin,mass_ext=[previous[k]for k in ['origin','exterior','water_origin','water_exterior']]
  with (directory/'original/energy50v2-steps.txt').open()as rows:
   for clock,dt,q,r in frames(directory/'original/energy08-trace.txt'):
    h=next(rows).split();assert h[0]=='STEP50V2'and len(h)==7;index,kind,calls,day=map(int,h[1:5]);assert index not in records and kind==1 and list(map(float,h[5:]))==[clock,dt]
    ah=next(rows).split();ph=next(rows).split();oh=next(rows).split();mh=next(rows).split();assert [ah[0],ph[0],oh[0],mh[0]]==['ATMOS50V2','PORTS50V2','ORIGIN50V2','PRIMARY50V2']
    a=list(map(float,ah[1:]));assert a==[18000000*dt,25920000*dt,86400*dt,.15,.98,5.67e-8,432000*dt,15]
    assert q==read_request(rows)and r==read_result(rows,len(q['dz']))and r['produced']
    melt,sub,peva,evap,runoff,ts,planned,planned_vapor=map(float,ph[1:]);assert melt==planned==evap==runoff==0 and peva==.025 and planned_vapor==10*peva*dt
    assert abs(10*EX(sub)*EX(dt)-EX(planned_vapor))<=MASS
    assert q['water_face'][0]==q['gas_face'][0]==q['heat_into'][0]==0 and q['contact'][0]==.01*dt and q['contact_t'][0]==ts and not q['water_boundary_available'][0]and q['water_boundary_t'][0]==0
    body=(directory/f'original/energy50v2-step-{index}.bin').read_bytes();s=owner(body);cache=s['phase_cache'];p=cache['phase'];cache_soil(cache,r)
    assert s['steps']==s['phase_steps']==index and s['kind']==1 and s['clock']==clock+dt and s['identity']==execution['binding_sha256']
    assert s['water']==s['lastwater']==q['water1']and s['temperature']==r['temperature']and s['phase']==[p['candidate']['water'][k]for k in ['liquid','ice','temperature']]
    assert cache['status']==0 and cache['produced']and cache['no_liquid_export_validated']and not cache['empty_phase_after']and cache['interface_temperature_available']and not cache['whole_swap_energy_qualified']
    assert p['candidate_available']and p['export_available']and p['candidate']['temperature_available']and p['liquid_export']==0 and p['vapor_export']==planned_vapor
    if previous is None:previous=dict(water=q['water0'],temperature=q['temperature0'],phase=[0.,2000.,-5.],phase_mass=D(2000),clock=clock)
    elif day not in days and days:
     prior_day=next(reversed(days));assert day==prior_day+1
     closed=checkpoint(directory/f'accepted-column-1-day-{prior_day}.zip');calendar=37385.+prior_day
     expected=bytearray(days[prior_day]['body']);struct.pack_into('<d',expected,17*8,calendar)
     assert closed['payload']==bytes(expected) and closed['clock']==clock==calendar
     previous=closed
    assert(previous['water'],previous['temperature'],previous['clock'])==(q['water0'],q['temperature0'],clock),(index,day,previous['clock'],clock,previous['water']==q['water0'],previous['temperature']==q['temperature0'])
    c=caloric_case(previous,dt,peva,a,q['contact'][0]);ps=[p['candidate']['water'][k]for k in ['liquid','ice','temperature']];assert ps[2]==ts==cache['interface_temperature_c']==p['heated']['temperature']
    assert abs(cache['water_residual_kg_m2']-water(q,c,dict(candidate=ps,vapor_export=p['vapor_export'])))<D('1e-28')
    assert s['phase_mass']>EX(ps[0])and abs(s['phase_mass']-previous['phase_mass']+EX(planned_vapor))<D('1e-28')
    proxy=EX(ps[0])+EX(ps[1])-s['phase_mass'];assert abs(proxy)<=64*EX(2.220446049250313e-16)*max(D(1),s['phase_mass']);maxproxy=max(maxproxy,abs(proxy))
    assert EX(ps[0])<=EX(7/93)*(s['phase_mass']-EX(ps[0]))+MASS
    u0=stock(q,q['water0'],q['temperature0'])+primary_inventory(previous)/S;u1=stock(q,q['water1'],r['temperature'])+primary_inventory(s)/S
    qa,parts=atmosphere(atmosphere_input(c),EX(ts));contact=S*EX(q['contact'][0])*(EX(r['temperature'][0])-EX(ts));vapor=EX(p['vapor_export'])*(2501000+1819*EX(p['vapor_export_t']))
    bottom=S*exterior(q,r['temperature']);outside=(bottom+qa-vapor)/S
    wx=10*(-EX(q['water_face'][-1])+sum((EX(i)-EX(o)for i,o in zip(q['water_in'],q['water_out'])),D(0)))-EX(planned_vapor)
    if origin is None:origin=u0;ext=D(0);mass_origin=10*sum((EX(d)*EX(v)for d,v in zip(q['dz'],q['water0'])),D(0))+D(2000);mass_ext=D(0)
    ext+=outside;mass_ext+=wx;prefix=u1-origin-ext;interval=u1-u0-outside;mg=10*sum((EX(d)*EX(v)for d,v in zip(q['dz'],q['water1'])),D(0))+s['phase_mass']-mass_origin-mass_ext
    true=[u0,u1,outside,interval,origin,ext,prefix,mg,wx];assert len(oh)==10 and all(abs(v-D(w))<D('1e-25')for v,w in zip(true,oh[1:])),(index,true,oh)
    assert max(abs(prefix),abs(interval))<=LIMIT and abs(mg)<=MASS
    assert all(abs(v-D(w))<D('1e-25')for v,w in zip([previous['phase_mass'],s['phase_mass'],EX(previous['phase'][0]),EX(ps[0])],mh[1:]))
    for key,value in [('origin',origin),('exterior',ext),('water_origin',mass_origin),('water_exterior',mass_ext)]:assert abs(s[key]-value)<D('1e-25')
    maxcell=max(maxcell,cell(q,r));maxinterval=max(maxinterval,abs(interval));maxorigin=max(maxorigin,abs(prefix));maxmass=max(maxmass,abs(mg))
    sd=S*(stock(q,q['water1'],r['temperature'])-stock(q,q['water0'],q['temperature0']));pd=inventory(ps,2100)-inventory([c['liquid'],c['ice'],c['t']],2100)
    hused=cache['phase_heat_used_j_m2'];closure=EX(hused)-qa-contact;assert abs(closure)<=TARGET and abs(cache['phase_source_closure_j_m2']-closure)<D('1e-24')
    expected=dict(interface_temperature_c=EX(ts),contact_temperature_used=EX(ts),contact_into_phase_j_m2=contact,contact_law_residual_j_m2=D(0),heat_rounding_residual_j_m2=D(0),incoming_phase_energy_j_m2=D(0),vapor_export_energy_j_m2=vapor,liquid_export_energy_j_m2=D(0),phase_boundary_energy_j_m2=qa-vapor,soil_inventory_change_j_m2=sd,phase_inventory_change_j_m2=pd,soil_boundary_energy_j_m2=bottom,external_phase_heat_j_m2=qa,combined_residual_j_m2=sd+pd-bottom-qa+vapor,absorbed_shortwave_j_m2=parts[0],absorbed_longwave_j_m2=parts[1],outgoing_longwave_j_m2=parts[2],sensible_air_j_m2=parts[3],atmosphere_law_residual_j_m2=D(0),combined_temperature_law_residual_j_m2=D(0),soil_liquid_receive_energy_j_m2=D(0),combined_exterior_energy_j_m2=S*outside)
    for key,v in expected.items():scalar_close(cache[key],v)
    assert cache['internal_mass_residual_kg_m2']==cache['internal_enthalpy_residual_j_m2']==0
    if day not in days:days[day]=dict(start=u0,exterior_start=ext-outside,count=0,elapsed=D(0),first=index)
    days[day].update(count=days[day]['count']+1,elapsed=days[day]['elapsed']+EX(dt),end=u1,exterior=ext,last=index,clock_end=clock+dt,body=body,state=s)
    records[index]=dict(c=q,r=r,clock=clock,dt=dt,calls=calls,day=day,atmos=a,state=s,caloric=c,prior_mass=previous['phase_mass']);previous=s
   assert next(rows,None)is None
  assert len(days)==execution['accepted_days'];groups={};soil_count=phase_count=initial_count=0;soils={};roles={};maxphase=D(0);witness_hash=hashlib.sha256();witness_count=0
  def emit(value,stream):
   nonlocal witness_count
   b=ENC(value)+b'\n';stream.write(b);witness_hash.update(b);witness_count+=1
  with (directory/'original/energy50v2-phase-parents.txt').open()as lines,witness.open('wb')as out:
   for line in lines:
    h=line.split();assert h[0]=='PHASE_PARENT50V2'and len(h)==13;stage,ns,np,ni,ist,ss,ps,step,role=map(int,h[1:10]);flags=h[10:];assert stage in[0,1,2,3,4]and role in[0,1,2,3]and step in records
    ch=next(lines).split();fh=next(lines).split();assert ch[0]=='PHASE_CONTEXT50V2'and fh[0]=='PHASE_FORCING50V2';context=list(map(float,ch[1:]));f=list(map(float,fh[1:]));rec=records[step];c=copy.deepcopy(rec['caloric'])
    expected_atmos=rec['atmos'][:]
    if role==2:assert step==execution['probe_step'];expected_atmos[0]=1000000000.;c['shortwave']=1000000000.
    assert context==[rec['clock'],rec['dt'],rec['c']['contact'][0],*expected_atmos]
    assert f[:4]+f[5:]==[0,0,-5,15,c['sublimation'],7/93,c['liquid'],c['ice'],c['t']]
    key=(step,role);g=groups.setdefault(key,dict(initial=0,soil=0,phase=0,final_matches=0,digest=hashlib.sha256(),no_root_bound=None))
    if stage==0:
     initial_count+=1;assert ni==initial_count and ns==soil_count and np==phase_count and ist==0 and flags[0]=='T';raw=(directory/f'original/energy50v2-initial-phase-{ni}.bin').read_bytes();reader=Record(raw);p=reader.phase();assert reader.at==len(raw)and p['candidate_available']and p['status']==0
     near(p['candidate'],graph(EX(c['liquid'])+EX(c['ice']),inventory([c['liquid'],c['ice'],c['t']],2100),2100,-50,50));g['initial']+=1;g['digest'].update(ENC([stage,context,f])+raw);emit(dict(step=step,role=role,stage=stage,original_body_sha256=H(raw),status=0),out);continue
    if stage==1:
     soil_count+=1;assert ns==soil_count and np==phase_count and ni==initial_count and ss==0 and flags[1]=='T';q=read_request(lines);r=read_result(lines,len(q['dz']));wanted=copy.deepcopy(rec['c']);wanted['contact_t'][0]=q['contact_t'][0];assert q==wanted and r['produced'];error=cell(q,r);maxcell=max(maxcell,error);soils[key]=(ns,q,r);g['soil']+=1;g['digest'].update(ENC([stage,context,f,q,r]));emit(dict(step=step,role=role,stage=stage,soil_ordinal=ns,maximum_cell_J_cm2=str(error),complete_physical_packet_sha256=H(ENC([q,r]))),out);continue
    phase_count+=1;assert np==phase_count and ns==soil_count and ni==initial_count;raw=(directory/f'original/energy50v2-phase-parent-{np}.bin').read_bytes();p=Record(raw).result();assert p['status']==ps and p['candidate_available']==(flags[2]=='T');heat=f[4]
    proof=qualify_phase(dict(name='actual-primary-phase-parent',status=ps,input=phase_input(c,heat)),p);g['phase']+=1;classification=None
    if stage==3:
     assert not p['candidate_available']and ps in[3305,3306]and flags[1]=='F';classification='UNAVAILABLE_PHASE_PARENT_NO_SOIL_CANDIDATE'
     if ps==3306:
      assert p['parent_status']==3105;sub=p['after_sublimation'];mass=EX(sub[0])+EX(sub[1]);u=inventory(sub,2100)+EX(p['remaining_heat']);assert u<mass*(-333580-2100*50)or u>mass*4180*50
     else:
      assert c['sublimation']>0;needed=EX(c['sublimation'])*(2501000+1819*EX(p['mixed'][2])+333580-2100*EX(p['mixed'][2]));assert EX(heat)<needed or c['sublimation']>p['mixed'][1]
    elif stage==4:
     assert ps==0 and p['candidate_available']and flags[1]=='F'and(p['liquid_export']>0 or p['candidate'][1]<=0 or not p['temperature_available']);classification='AVAILABLE_PHASE_OUTSIDE_ZERO_EXPORT_POSITIVE_ICE_DOMAIN'
    else:
     assert ps==0 and p['candidate_available']and p['candidate'][1]>0 and p['temperature_available']and p['liquid_export']==0 and flags[1]=='T';ns0,q,r=soils[key];assert ns==ns0 and q['contact_t'][0]==p['heated'][2]
     qa,_=atmosphere(atmosphere_input(c),EX(p['heated'][2]));closure=EX(heat)-qa-S*EX(c['k'])*(EX(r['temperature'][0])-EX(p['heated'][2]));classification='ACTUAL_PRODUCED_PHASE_SOIL_PARENT'
     if role==2 and g['no_root_bound']is None:g['no_root_bound']=no_root(c,q,p)
     if role!=2 and normalize(p)==rec['state']['phase_cache']['phase']and q==rec['c']and r==rec['r']and heat==rec['state']['phase_cache']['phase_heat_used_j_m2']:
      assert abs(closure)<=TARGET;g['final_matches']+=1
     if 'independent_full_energy_residual_J_m2'in proof:maxphase=max(maxphase,abs(D(proof['independent_full_energy_residual_J_m2'])))
    roles[classification]=roles.get(classification,0)+1;g['digest'].update(ENC([stage,context,f])+raw);emit(dict(step=step,role=role,stage=stage,phase_ordinal=np,soil_ordinal=ns if stage==2 else None,status=ps,classification=classification,original_body_sha256=H(raw),independent_semantic_readback_sha256=H(ENC(proof))),out)
  assert witness_count==initial_count+soil_count+phase_count
  for (step,role),g in groups.items():
   assert g['initial']==1
   if role==2:assert g['no_root_bound']is not None and g['final_matches']==0
   else:
    assert g['final_matches']>=1;cache=records[step]['state']['phase_cache'];assert[cache[k]for k in ['initial_calls','soil_calls','phase_calls']]==[1,g['soil'],g['phase']]
    assert cache['phase_calls']==cache['scalar_iterations']+3 and all(cache[k]==0 for k in ['last_initial_status','last_soil_status','last_phase_status'])
   if role in[0,3]:assert g['soil']+g['phase']==records[step]['calls']
  probe=execution['probe_step'];refusal=None
  if probe:
   direct=groups[probe,1];bad=groups[probe,2];retry=groups[probe,3];assert direct['digest'].digest()==retry['digest'].digest()and direct['soil']==retry['soil']and direct['phase']==retry['phase']
   before=(directory/'original/energy50v2-probe-before.bin').read_bytes();after=(directory/'original/energy50v2-probe-after.bin').read_bytes();assert before==after and len(before)>0
   marker=(directory/'original/energy50v2-probe-result.txt').read_text().split();assert marker==['REAL_REFUSAL_AND_NO_RESTORE_RETRY_EXACT',str(probe),'5024','5005',str(bad['soil']+bad['phase'])]
   refusal=dict(step=probe,genuine_status=5024,genuine_physical_status=5005,parent_calls=bad['soil']+bad['phase'],full_snapshot_bytes=len(before),full_accepted_pending_public_snapshot_sha256=H(before),all_direct_and_no_restore_retry_physical_parents_exact=True,no_root_bound=bad['no_root_bound'])
  daily=[];dense=[]
  for day,d in days.items():
   calendar=37385.+day;assert abs(d['elapsed']-1)<=D(128)*D(2)**-52 and abs(EX(d['clock_end'])-EX(calendar))<=EX((d['count']+1)*math.ulp(calendar));gap=d['end']-d['start']-d['exterior']+d['exterior_start'];assert abs(gap)<=LIMIT
   native=checkpoint(directory/f'accepted-column-1-day-{day}.zip');assert native['days']==day and native['steps']==d['last']and native['clock']==calendar and native['identity']==execution['binding_sha256']
   expected=bytearray(d['body']);struct.pack_into('<d',expected,17*8,calendar);assert bytes(expected)==native['payload']
   end=native['original_end'];assert end['temperature']==native['temperature']and end['ssnow']==float(native['phase_mass']/10)and end['slw']==native['phase'][0]/10
   assert abs(10*EX(end['ssnow'])-native['phase_mass'])<=MASS and abs(10*EX(end['slw'])-EX(native['phase'][0]))<=MASS
   row=(directory/f'original/energy50v2-day-{day}.txt').read_text().split();assert row[:3]==['DAY50V2',str(day),str(d['count'])]and float(row[3])==calendar;assert all(abs(v-D(w))<D('1e-25')for v,w in zip([d['end'],origin,d['exterior'],gap],row[4:8]))and abs(D(row[8]))<=MASS
   for index in sorted({d['first'],d['last']}):
    rec=records[index];p=rec['state']['phase_cache']['phase'];proxy={**p,'candidate':[p['candidate']['water'][k]for k in ['liquid','ice','temperature']],'heated':[p['heated'][k]for k in ['liquid','ice','temperature']],'after_sublimation':[p['after_sublimation'][k]for k in ['liquid','ice','temperature']]}
    dense.append(dict(step=index,independent_dense_proxy_graph=joint(rec['caloric'],rec['c'],proxy)))
   daily.append(dict(day=day,thermal_steps=d['count'],actual_duration_days=str(d['elapsed']),fresh_daily_J_cm2=str(gap),complete_all_native_words_exact_except_explicit_calendar_canonicalization=True,original_end_SNOW_primary_join=True,primary_phase_mass_kg_m2=str(native['phase_mass']),primary_ice_kg_m2=str(native['phase_mass']-EX(native['phase'][0])),liquid_kg_m2=native['phase'][0],native_payload_sha256=H(native['payload'])))
  result=dict(status='INDEPENDENT_100_DIGIT_ACTUAL_ORIGINAL_WATER_PRIMARY_PHASE_MASS_V2_ALL_CELLS_PARENTS_FULL_ORIGIN_AND_NATIVE_PASS',actual_reader_source=scope['actual_source'],actual_execution_source=execution['actual_runtime_source'],actual_build_source=binding['build']['actual_source'],thermal_steps=len(records),maximum_cell_J_cm2=str(maxcell),maximum_interval_J_cm2=str(maxinterval),maximum_combined_full_origin_J_cm2=str(maxorigin),maximum_combined_mass_kg_m2=str(maxmass),maximum_proxy_primary_representation_difference_kg_m2=str(maxproxy),maximum_proxy_parent_full_energy_J_m2=str(maxphase),actual_initial_parents=initial_count,actual_soil_parents=soil_count,actual_phase_parents=phase_count,phase_parent_roles=roles,actual_root_groups=len(groups),all_complete_phase_and_soil_cache_fields_verified=True,all_primary_mass_and_enthalpy_native_words_verified=True,full_schema_coverage=schema,primary_state_schema_coverage=primary_schema,exact_input_arithmetic_reuse=statistics(),parent_witness_path=witness.name,parent_witness_sha256=witness_hash.hexdigest(),parent_witness_records=witness_count,genuine_physical_refusal=refusal,days=daily,dense_samples=dense,read_seconds=time.monotonic()-start,compiler_calls=0,model_calls=0,original_periods_repeated=0,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',universal_private_water_crop_rollback_qualified=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+chr(10));print({k:v for k,v in result.items()if k not in ['full_schema_coverage','primary_state_schema_coverage','dense_samples']});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--run',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();inspect(a.run,a.output)
