"""Independent persistent-stock origin, every physical parent and full cold cache."""
import argparse,copy,hashlib,json,math,pathlib,sys
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy50.source import check,git
from tests.nomacro_energy50.native_words_primary_v2 import owner,coverage,primary_inventory,state_coverage
from tests.nomacro_energy50.reference import EX,LIMIT,MASS,TARGET,S,no_root,water
from tests.nomacro_energy39.reference import stock,exterior,atmosphere,same
from tests.nomacro_energy42.reference import phase_input,atmosphere_input,joint
from tests.nomacro_energy48.reference import cell
from tests.nomacro_energy48.cache_fixture import normalize
from tests.nomacro_energy33.reference import Record,qualify as phase_qualify,inventory,graph,near
from app.soil_energy08.protocol import frames,read_request,read_result
H=lambda b:hashlib.sha256(b).hexdigest()
def scalar_close(actual,wanted):assert abs(EX(actual)-wanted)<=EX(4*math.ulp(actual))+D('1e-20'),(actual,str(wanted))
def read(trial,output):
 scope=check();execution=json.loads((trial/'EXECUTION.json').read_bytes());assert execution['status']=='PERSISTENT_PHASE_PRIMARY_MASS_V2_THREE_INTERVAL_OWNER_REAL_REFUSAL_DIRECT_RETRY_AND_FRESH_COLD_WORDS_PASS_NOT_INDEPENDENTLY_QUALIFIED'
 contract_path='tests/nomacro_energy50/CONSERVATIVE_PRIMARY_MASS_V2_CONTRACT.json';actor=execution['actual_execution_source'];original=git('cat-file','blob',actor+':'+contract_path)
 assert git('cat-file','blob','HEAD:'+contract_path)==original
 variants=[original,original.replace(b'\n',b'\r\n')];matched=[b for b in variants if H(b)==execution['contract_sha256']];assert len(matched)==1;producer_contract=matched[0]
 assert execution['context_identity']==H(producer_contract+git('cat-file','blob',execution['actual_build_source']+':tests/nomacro_energy50/owner_driver_v2.f90'))
 bm=execution['actual_build_source']
 for s in ['src/process/mod_persistent_phase_soil50.f90','app/soil_energy50/owner_v2.f90','app/soil_energy50/codec_v2.f90','app/soil_energy50/phase_codec.f90','tests/nomacro_energy50/owner_driver_v2.f90']:
  assert git('cat-file','blob','HEAD:'+s)==git('cat-file','blob',bm+':'+s)
 schema_coverage=coverage();primary_state_coverage=state_coverage();reports=[];parent_reports=[];maxcell=D(0);maxorigin=D(0);maxinterval=D(0);counts={};calls={};negatives=[]
 with localcontext()as ctx:
  ctx.prec=100
  for mode,expected in [('continuous',[1,2,3,4,5]),('resume',[2,5])]:
   folder=trial/mode;lines=iter((folder/'STDOUT.txt').read_text().splitlines());observations={};bound=None
   for index in expected:
    h=next(lines).split();assert len(h)==10 and h[0]=='OWNER50V2_CALL'and int(h[1])==index
    _,_,step,status,parent,physical,pcalls,produced,clock,dt=h;step,status,parent,physical,pcalls=map(int,[step,status,parent,physical,pcalls]);clock,dt=map(float,[clock,dt]);good=index!=3
    assert(produced=='T')==good and step==({1:1,2:2,3:2,4:2,5:3}[index]);assert status==(0 if good else 5024)and parent==(0 if good else 5005)and physical==0 and pcalls>0 and dt==.001
    prior=owner((folder/f'PRIOR-{index}.bin').read_bytes());assert prior['identity']==execution['context_identity']and prior['steps']==step-1 and prior['clock']==clock
    q=read_request(lines);assert q['temperature0']==prior['temperature']and q['water0']==prior['water']and q['water_face'][0]==0 and q['water1']==q['water0']
    c=json.loads((ROOT/'tests/nomacro_energy50/CASES_PROSPECTIVE_V1.json').read_bytes())['cases'][0]['input'];c.update(liquid=prior['phase'][0],ice=float(prior['phase_mass']-EX(prior['phase'][0])),t=prior['phase'][2],shortwave=10000000 if index==3 else 18000)
    calls[mode,index]=dict(c=c,prior=prior,request=q,parent_calls=pcalls,good=good);observations[index]=calls[mode,index]
    origin=stock(q,prior['water'],prior['temperature'])+primary_inventory(prior)/S
    mass0=10*sum((EX(d)*EX(v)for d,v in zip(q['dz'],prior['water'])),D(0))+prior['phase_mass']
    assert abs(origin-prior['origin']-prior['exterior'])<=D('1e-9')and abs(mass0-prior['water_origin']-prior['water_exterior'])<=MASS
    if not good:continue
    budget=next(lines).split();assert budget[0]=='OWNED_BUDGET'and len(budget)==6;observed=list(map(D,budget[1:]));soil=read_result(lines,2)
    body=(folder/f'CANDIDATE-{index}.bin').read_bytes();candidate=owner(body);cache=candidate['phase_cache'];raw=(folder/f'PHASE-{index}.bin').read_bytes();p=Record(raw).result()
    assert candidate['phase_words']==(folder/f'CACHE-{index}.bin').read_bytes();assert cache['phase']==normalize(p)
    assert candidate['steps']==candidate['phase_steps']==step and candidate['kind']==1 and candidate['clock']==clock+dt
    assert candidate['phase']==p['candidate']and candidate['lastwater']==candidate['water']==q['water1']and candidate['temperature']==soil['temperature']
    assert cache['status']==0 and cache['produced']and not cache['whole_swap_energy_qualified']and cache['no_liquid_export_validated']and not cache['empty_phase_after']and cache['interface_temperature_available']
    cs=cache['soil'];assert cs['status']==0 and cs['produced']and cs['complete_for_soil_contract']and not cs['full_swap_energy_complete']and not cs['top_temperature_constrained']and cs['top_reaction_energy']==0
    for k,other in [('temperature','temperature'),('conductive_energy','conductive'),('water_energy','water'),('gas_energy','gas'),('cell_storage_change','storage'),('cell_external_energy','external'),('cell_residual','residual')]:assert cs[k]==soil[other]
    assert [cs[k]for k in ['storage_change','external_energy','residual']]==soil['balance']
    ts=EX(p['heated'][2]);actual=copy.deepcopy(q);actual['contact'][0]=c['k'];actual['contact_t'][0]=float(ts);actual['contact_available'][0]=True
    maxcell=max(maxcell,cell(actual,soil));assert p['candidate'][1]>0 and p['liquid_export']==p['vapor_export']==0 and p['candidate'][0]>0
    qa,parts=atmosphere(atmosphere_input(c),ts);contact=S*EX(c['k'])*(EX(soil['temperature'][0])-ts)
    bottom=S*exterior(actual,soil['temperature']);outside=(bottom+qa)/S;stock1=stock(q,candidate['water'],candidate['temperature'])+primary_inventory(candidate)/S
    mass1=10*sum((EX(d)*EX(v)for d,v in zip(q['dz'],candidate['water'])),D(0))+candidate['phase_mass']
    interval=stock1-origin-outside;prefix=stock1-prior['origin']-prior['exterior']-outside;mw=mass1-prior['water_origin']-prior['water_exterior']
    assert abs(interval)<=D('1e-9')and abs(prefix)<=D('1e-9')and abs(mw)<=MASS
    assert all(abs(a-b)<D('1e-25')for a,b in zip(observed,[interval,prefix,mw,outside,D(0)]))
    assert candidate['origin']==prior['origin']and candidate['water_origin']==prior['water_origin']and candidate['water_exterior']==prior['water_exterior']==0
    assert abs(candidate['exterior']-prior['exterior']-outside)<D('1e-28')
    sd=S*(stock(q,candidate['water'],candidate['temperature'])-stock(q,prior['water'],prior['temperature']));pd=inventory(p['candidate'],2100)-inventory([c['liquid'],c['ice'],c['t']],2100)
    heat=cache['phase_heat_used_j_m2'];closure=EX(heat)-qa-contact;assert abs(closure)<=TARGET and abs(cache['phase_source_closure_j_m2']-closure)<D('1e-24')
    assert abs(cache['water_residual_kg_m2']-water(actual,c,p))<D('1e-28')
    assert candidate['phase_mass']==prior['phase_mass']==D(10)
    assert abs(candidate['phase_mass']-EX(candidate['phase'][0])-EX(candidate['phase'][1]))<=64*EX(2.220446049250313e-16)*max(D(1),candidate['phase_mass'])
    assert EX(candidate['phase'][0])<=EX(7/93)*(candidate['phase_mass']-EX(candidate['phase'][0]))+MASS
    expected_cache=dict(interface_temperature_c=ts,contact_temperature_used=ts,contact_into_phase_j_m2=contact,contact_law_residual_j_m2=D(0),heat_rounding_residual_j_m2=D(0),incoming_phase_energy_j_m2=D(0),vapor_export_energy_j_m2=D(0),liquid_export_energy_j_m2=D(0),phase_boundary_energy_j_m2=qa,soil_inventory_change_j_m2=sd,phase_inventory_change_j_m2=pd,soil_boundary_energy_j_m2=bottom,external_phase_heat_j_m2=qa,combined_residual_j_m2=sd+pd-bottom-qa,absorbed_shortwave_j_m2=parts[0],absorbed_longwave_j_m2=parts[1],outgoing_longwave_j_m2=parts[2],sensible_air_j_m2=parts[3],atmosphere_law_residual_j_m2=D(0),combined_temperature_law_residual_j_m2=D(0),soil_liquid_receive_energy_j_m2=D(0),combined_exterior_energy_j_m2=bottom+qa)
    for k,v in expected_cache.items():scalar_close(cache[k],v)
    assert cache['internal_mass_residual_kg_m2']==cache['internal_enthalpy_residual_j_m2']==0
    semantic=phase_qualify(dict(name=f'{mode}-{index}-final',status=0,input=phase_input(c,heat)),p);ideal=joint(c,actual,p)
    maxorigin=max(maxorigin,abs(prefix));maxinterval=max(maxinterval,abs(interval));observations[index].update(candidate=candidate,phase_raw=raw,heat=heat,actual=actual,soil=soil)
    reports.append(dict(mode=mode,call=index,step=step,independent_full_origin_J_cm2=str(prefix),physical_primary_mass_kg_m2=str(candidate['phase_mass']),proxy_primary_mass_difference_kg_m2=str(EX(candidate['phase'][0])+EX(candidate['phase'][1])-candidate['phase_mass']),independent_interval_J_cm2=str(interval),independent_mass_kg_m2=str(mw),independent_exterior_J_cm2=str(outside),ideal=ideal,phase=semantic))
   if mode=='continuous':
    for j in range(1,21):
     h=next(lines).split();assert h[0]=='CODEC_NEGATIVE'and int(h[1])==j and int(h[2])!=0;negatives.append(dict(case=j,status=int(h[2])))
   assert next(lines).split()==['PERSISTENT50V2_PRIMARY_MASS_LOCAL_COMPOSITION_PASS_BOUNDED_NOT_GLOBAL']and next(lines,None)is None
   soils={int(n):(q,r)for n,dt,q,r in frames(folder/'SOIL_PARENT.txt')}
   for q,r in soils.values():assert r['produced'];maxcell=max(maxcell,cell(q,r))
   roles=[r.split()for r in(folder/'PARENT_ROLES.txt').read_text().splitlines()];forcings={int(w[1]):w for line in(folder/'OPEN_FORCING.txt').read_text().splitlines()if(w:=line.split())};seen=[];packets=[]
   for row in roles:
    assert len(row)==10;ci,stage,serial,pi,ss,initial_status,ps=map(int,row[:7]);assert ci in expected and stage in [0,1,2,3,4];c=observations[ci]['c']
    if stage==0:
     rec=Record((folder/f'INITIAL49-{ci}.bin').read_bytes());p=rec.phase();assert rec.at==len(rec.body)and p['status']==initial_status==0 and p['candidate_available'];near(p['candidate'],graph(EX(c['liquid'])+EX(c['ice']),inventory([c['liquid'],c['ice'],c['t']],2100),2100,-50,50));continue
    if stage==1:
     assert soils[serial][1]['status']==ss and row[7]=='T';seen.append(serial);continue
    f=forcings[pi];assert list(map(int,f[:3]))==[ci,pi,serial];values=list(map(float,f[3:10]));assert values[:4]==[0,0,-5,15]and values[5:]==[0,7/93]and f[10:]==['T']*3
    raw=(folder/f'OPEN49-{ci}-{pi}.bin').read_bytes();p=Record(raw).result();assert p['status']==ps and p['candidate_available']==(row[9]=='T');heat=values[4]
    semantic=phase_qualify(dict(name=f'{mode}-{ci}-{pi}',status=ps,input=phase_input(c,heat)),p)
    if stage==3:
     assert serial==0 and not p['candidate_available']and ps==3306 and p['parent_status']==3105;sub=p['after_sublimation'];mass=EX(sub[0])+EX(sub[1]);u=inventory(sub,2100)+EX(p['remaining_heat']);assert u<mass*(-333580+2100*EX(-50))or u>mass*4180*EX(50)
    elif stage==4:assert serial==0 and p['candidate_available']and(p['liquid_export']>0 or p['candidate'][1]<=0 or not p['temperature_available'])
    else:
     assert serial>0 and ps==0 and p['candidate'][1]>0 and p['temperature_available']and p['liquid_export']==0;q,r=soils[serial];wanted=copy.deepcopy(observations[ci]['request']);wanted['contact'][0]=1e-5;wanted['contact_t'][0]=p['heated'][2];wanted['contact_available'][0]=True;assert same(q,wanted)
     if ci==3 and bound is None:bound=no_root(c,q,p)
    packets.append((ci,serial,raw,heat));parent_reports.append(dict(mode=mode,call=ci,stage=stage,soil_ordinal=serial,phase_ordinal=pi,semantic=semantic))
   assert seen==list(range(1,len(soils)+1))
   if mode=='continuous':assert bound is not None
   for ci,o in observations.items():
    subset=[r for r in roles if int(r[0])==ci];assert sum(int(r[1])==0 for r in subset)==1
    assert sum(int(r[1])in[1,2,3,4]for r in subset)==o['parent_calls']
    if o['good']:assert any(i==ci and raw==o['phase_raw']and heat==o['heat']and same(soils[serial][0],o['actual'])and same(soils[serial][1],o['soil'])for i,serial,raw,heat in packets if serial)
   counts[mode]=dict(soil_parents=len(soils),phase_parents=len(packets),initial_parents=len(expected),no_root_bound=bound)
  a=trial/'continuous';b=trial/'resume'
  for name in ['STATE1.bin','STATE2.bin','STATE3.bin','FINAL_ROUNDTRIP.bin','CANDIDATE-2.bin','CANDIDATE-5.bin','CACHE-2.bin','CACHE-5.bin','PHASE-2.bin','PHASE-5.bin']:assert(a/name).read_bytes()==(b/name).read_bytes()
  assert(a/'CANDIDATE-2.bin').read_bytes()==(a/'CANDIDATE-4.bin').read_bytes();assert(a/'AFTER_REFUSAL.bin').read_bytes()==(a/'STATE1.bin').read_bytes()==(b/'COLD_IMPORT.bin').read_bytes()
  final=(a/'STATE3.bin').read_bytes();assert final==(trial/'final-cold/FRESH_FINAL.bin').read_bytes();assert len(negatives)==20
  result=dict(status='INDEPENDENT_100_DIGIT_CONSERVATIVE_PRIMARY_MASS_V2_PHASE_ORIGIN_ALL_PARENTS_FULL_CACHE_COLD_REAL_REFUSAL_AND_RETRY_PASS',actual_reader_source=scope['actual_source'],actual_execution_source=execution['actual_execution_source'],actual_build_source=bm,full_schema_coverage=schema_coverage,primary_state_schema_coverage=primary_state_coverage,primary_mass_advanced_by_actual_ports_only=True,full_energy_includes_primary_ice_enthalpy=True,maximum_cell_J_cm2=str(maxcell),maximum_combined_full_origin_J_cm2=str(maxorigin),maximum_interval_J_cm2=str(maxinterval),parent_counts=counts,reports=reports,phase_parents=parent_reports,typed_codec_negatives=negatives,complete_phase_cache_exact_to_actual_GNU_records=True,every_soil_cache_field_exact_to_actual_cells=True,genuine_post_acceptance_refusal=True,valid_retry_without_owned_restore_exact=True,fresh_worker_complete_words_exact=True,fresh_final_codec_words=len(final)//8,fresh_final_worker_model_calls=0,compiler_calls=0,model_calls=0,original_periods_repeated=0,native_four_contexts_qualified=False,actual_original_water_runtime_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+chr(10));print({k:v for k,v in result.items()if k not in ['full_schema_coverage','reports','phase_parents','typed_codec_negatives']});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--trial',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.trial,a.output)
