"""Fresh native60 original-data observer, physical assertions literal from local.
Only explicit actor/compiler/source I/O differs; no closed owner rebound to HEAD.
"""
import json
from pathlib import Path
from decimal import Decimal as D
from tests.nomacro_science60.read import H,EX,ML,EL,state,observation,packet_check,caloric,atmospheric,hl,hi,hv,surface_stock,total_physical_stock,total_physical_mass,thermal_packet,true_exterior,git,ROOT
from tests.nomacro_science58.read import phase,stock
from tests.nomacro_science57.packet import packet_from_bytes
from tests.nomacro_energy13.run import parse
SCI='d83e1721f8cd3c3cfbfabd25a49b647370066450'
COMPILERS={'863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'}
REQUIRED={'src/process/'+name for name in ('mod_linear_mixture_sensible_storage.f90','mod_soil_energy08.f90','mod_phase_energy13.f90','mod_pure_water_phase31.f90','mod_open_water_phase33.f90','mod_atmosphere_phase_soil39.f90','mod_soil_phase_inventory_binding56.f90','mod_closed_soil_freezing57.f90','mod_open_soil_energy58.f90','mod_coupled_soil_energy59.f90','mod_surface_frozen_energy60.f90')}|{'src/solver/mod_reference_linear_solver.f90'}
def validate_native_sources(directory,build):
 seen=set()
 for path,pin in build['source_sha256'].items():
  normalized=path.replace('\\','/');name=normalized.rsplit('/',1)[-1];raw=(directory/'source'/name).read_bytes();assert H(raw)==pin
  if name=='driver60.f90':assert (directory/'driver60.f90').read_bytes()==raw
  else:
   matches=[p for p in REQUIRED if normalized.endswith('/'+p)];assert len(matches)==1,(normalized,matches)
   rel=matches[0];b=directory.rootzip.read('SOURCE_SNAPSHOT/'+rel);assert pin in(H(b),H(b.replace(b'\n',b'\r\n')));seen.add(rel)
 assert seen==REQUIRED
 b=directory.rootzip.read('SOURCE_SNAPSHOT/tests/nomacro_science60/driver60.py');assert build['driver_generator_sha256']in(H(b),H(b.replace(b'\n',b'\r\n')))
 b=directory.rootzip.read('SOURCE_SNAPSHOT/integration/nomacro-science60/CONTRACT.json');assert build['contract_sha256']==H(b.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n'))

def read_native_variant(directory,contract,roots):
 build=json.loads((directory/'BUILD.json').read_bytes());producer=json.loads((directory/'RESULT.json').read_bytes());bnd=json.loads((directory/'BINDING.json').read_bytes());forcing=json.loads((directory/'FORCING.json').read_bytes())
 assert build['actual_source']==producer['actual_source']==SCI and build['exit_code']==0
 assert build['compiler_sha256']in COMPILERS
 assert H((directory/'surface-frozen60.exe').read_bytes())==producer['executable_sha256']
 assert producer['original_model_periods']==producer['excluded_pair_actual_selections']==0 and not producer['implementation_qualified']and not producer['whole_SWAP_energy_qualified']
 validate_native_sources(directory,build)
 assert (directory/'driver60.f90').read_bytes()==(directory/'source/driver60.f90').read_bytes()
 payload={k:v for k,v in bnd.items()if k not in('context','soil_context','cell_contexts')};identity=H(json.dumps(payload,sort_keys=True,separators=(',',':')).encode());assert identity==bnd['context']==producer['context']
 assert bnd['soil_context']==H(json.dumps(dict(parent=identity,role='soil59'),sort_keys=True,separators=(',',':')).encode())
 assert bnd['cell_contexts']==[H(json.dumps(dict(parent=identity,role='soil58',cell=j+1),sort_keys=True,separators=(',',':')).encode())for j in range(2)]
 raw=git('show',SCI+':integration/nomacro-science60/CONTRACT.json');assert bnd['contract_sha256']in(H(raw),H(raw.replace(b'\n',b'\r\n')))
 p=bnd['material'];properties=bnd['properties'];assert p==contract['material']and bnd['initial_soil']==contract['initial_soil']and bnd['initial_surface']==contract['initial_surface']
 assert forcing['times']==contract['times']and forcing['soil']==contract['soil_forcing']and forcing['surface']==contract['surface_forcing']and forcing['known_bottom_conduction']==[0.]*5
 assert properties['surface_conductance']==contract['surface_contact_W_m2_K']and properties['soil_conductance']==contract['soil_interface_W_m2_K']and properties['seconds_per_time_unit']==contract['time_unit_seconds']and properties['retention']==contract['retention']
 assert {k:properties[k]for k in('albedo','emissivity','sigma')}=={k:contract['atmosphere_parameters'][v]for k,v in [('albedo','albedo'),('emissivity','emissivity'),('sigma','sigma_W_m2_K4')]}
 assert properties['air_contact_W_m2_K']*10==contract['atmosphere_parameters']['air_contact_J_m2_K']
 assert (directory/'cold/initial.bin').read_bytes()==(directory/'hot/checkpoint.bin').read_bytes()==(directory/'hot/step-2-committed.bin').read_bytes()
 initial=state((directory/'hot/initial.bin').read_bytes());assert initial['surface']==[1.,1.,0.]and initial['generation']==1 and initial['time']==contract['initial_soil']['time']and initial['exterior']==initial['water']==0
 assert [c['temperature']for c in initial['soil']['children']]==contract['initial_soil']['temperature_C']and [c['mass']for c in initial['soil']['children']]==contract['initial_soil']['total_water_kg_m2']
 assert abs(initial['origin']-total_physical_stock(p,initial))<=EL/16 and abs(initial['mass_origin']-total_physical_mass(p,initial))<=ML/16
 maximum={k:D(0)for k in('phase','mass','local_energy','global_energy','global_mass','soil_temperature','surface_temperature','interface','actual_staged_surface_energy','bare_skin_energy')};rows=[];counts=dict(parent_trials=0,phase_calls=0,soil_calls=0,soil_cell_calls=0,bare_evaluations=0,atmosphere_queries=0,caloric_queries=0)
 for mode in('hot','cold'):
  folder=directory/mode;before_initial=(folder/'initial.bin').read_bytes();assert(folder/'after-readonly-controls.bin').read_bytes()==before_initial
  material=packet_from_bytes((folder/'query-material-request.txt').read_bytes());assert material['phase']==[1,2,3]and material['cp']==[p['water_cp'],1819.,p['ice_cp']]and material['href']==[0.,2501000.,-p['latent']]
  for row in(folder/'specific-enthalpy-grid.txt').read_text().splitlines():
   species,status,t,h=row.split();species=int(species);assert int(status)==0;tt=D(t);want=[hl(p,tt),hv(tt),hi(p,tt)][species-1];assert abs(D(h)-want)<D('1e-25')
  assert len((folder/'specific-enthalpy-grid.txt').read_text().splitlines())==9
  for row in(folder/'atmosphere-query-grid.txt').read_text().splitlines():
   v=row.split();assert int(v[0])==0;want,parts=atmospheric(properties,forcing['surface'][0],D(10),D(v[1]));assert all(abs(a-D(b))<D('1e-24')for a,b in zip([want,*parts],v[2:]))
  witness=[row.split()for row in(folder/'witness.txt').read_text().splitlines()];groups={}
  for row in witness:groups.setdefault(row[0],[]).append(row)
  expected={'FACTORY_REFUSAL60','QUERY_REFUSAL60','BARE_REFUSAL60','BARE_NATIVE_REFUSAL60','STATE60'}|({'REFUSAL60','NATIVE_REFUSAL60'}if mode=='hot'else set());assert set(groups)==expected
  for tag,n in [('FACTORY_REFUSAL60',16),('QUERY_REFUSAL60',12),('BARE_REFUSAL60',5),('BARE_NATIVE_REFUSAL60',4)]+([('REFUSAL60',19),('NATIVE_REFUSAL60',22)]if mode=='hot'else[]):
   assert [int(r[1])for r in groups[tag]]==list(range(1,n+1))and all(int(r[2])!=0 for r in groups[tag])
  for prefix,target,n in [('bare-refusal',3,5)]+([('refusal',2,19)]if mode=='hot'else[]):
   before=(folder/f'step-{target}-before.bin').read_bytes()
   for j in range(1,n+1):
    o=observation(folder/f'{prefix}-{j}-observation.txt');assert o['status']!=0 and not o['available']
    assert(folder/f'{prefix}-{j}-after.bin').read_bytes()==before
    v=parse(folder/f'{prefix}-{j}-soil-ledger.txt');assert not v['evaluated']and not v['admissible']and not v['whole_swap']
    if prefix=='refusal':
     v=parse(folder/f'{prefix}-{j}-phase-ledger.txt');assert not v['evaluated']and not v['admissible']
     if j==12:assert o['status']==6005 and o['phase_status']==0 and o['phase_stages']==4 and o['soil_calls']==o['phase_calls']==1 and [o['cell1_status'],o['cell2_status']]==[0,5803]
     if j==13:assert o['status']==6007 and o['phase_status']==o['soil_status']==0 and o['iterations']==1 and o['interface_error']>EL/64
     if j==19:assert o['status']==6005 and o['phase_status']==0 and o['soil_status']==5905 and [o['cell1_status'],o['cell2_status']]==[0,0]
    else:
     if j==2:assert o['status']==6005 and o['phase_calls']==0 and o['phase_status']==-1 and o['soil_calls']==1 and [o['cell1_status'],o['cell2_status']]==[0,5803]
     if j==3:assert o['status']==6007 and o['soil_status']==0 and o['iterations']==1 and o['bare_evaluations']>=3 and o['interface_error']>EL/64
  for prefix,target,n,foreign_index in [('bare-native-refusal',3,4,4)]+([('native-refusal',2,22,22)]if mode=='hot'else[]):
   before=(folder/f'step-{target}-before.bin').read_bytes()
   for j in range(1,n+1):
    assert(folder/f'{prefix}-{j}-after.bin').read_bytes()==before
    assert((folder/f'{prefix}-{j}-attempt.bin').read_bytes()==before)==(j==foreign_index)
  # Count actual raw direct, retry and refusal calls individually, never doubled.
  for name in folder.glob('*-observation.txt'):
   o=observation(name);counts['parent_trials']+=1
   for key in counts:
    if key!='parent_trials':counts[key]+=o[key]
  previous=state(before_initial);ids=list(range(1 if mode=='hot'else 3,6));assert len(groups['STATE60'])==len(ids)
  for step,sline in zip(ids,groups['STATE60']):
   stem=f'step-{step}';before=(folder/(stem+'-before.bin')).read_bytes();candidate=(folder/(stem+'-candidate.bin')).read_bytes();a=state(candidate);b=state(before);o=observation(folder/(stem+'-observation.txt'))
   assert b==previous and before==(folder/(stem+'-after-trial.bin')).read_bytes()and candidate==(folder/(stem+'-direct.bin')).read_bytes()==(folder/(stem+'-committed.bin')).read_bytes()
   assert(folder/(stem+'-direct-observation.txt')).read_bytes()==(folder/(stem+'-observation.txt')).read_bytes()
   assert candidate[272:304]==before[272:304]
   assert all((a['soil']['children'][j]['origin'],a['soil']['children'][j]['mass_origin'])==(b['soil']['children'][j]['origin'],b['soil']['children'][j]['mass_origin'])for j in range(2))
   assert candidate[88:120]==before[88:120]and a['context']==b['context']==identity and a['generation']==step+1==b['generation']+1 and a['time']==forcing['times'][step-1]
   assert a['soil']['context']==bnd['soil_context']and [c['context']for c in a['soil']['children']]==bnd['cell_contexts']and candidate[184:]==(folder/(stem+'-child59-native.bin')).read_bytes()
   assert o['status']==0 and o['available']and o['soil_status']==o['cell1_status']==o['cell2_status']==o['parent_status']==0 and o['soil_calls']==o['iterations']
   assert o['interface_error']<=EL/64 and o['interface_error']==max(abs(o[k])for k in('contact_residual','atmosphere_residual','skin_residual','heat_rounding'))
   soil=forcing['soil'][step-1];f=forcing['surface'][step-1];dt=(EX(a['time'])-EX(b['time']))*EX(properties['seconds_per_time_unit']);t0=[c['temperature']for c in b['soil']['children']];t1=[c['temperature']for c in a['soil']['children']];m0=[c['mass']for c in b['soil']['children']];m1=[c['mass']for c in a['soil']['children']]
   q,v,ref=packet_check(folder,stem+'-soil');assert q['phase']==[1,3]and q['cp']==[p['water_cp'],p['ice_cp']]and q['href']==[0.,-p['latent']]and q['solid']==[p['background_capacity']]*2 and q['tref']==0
   assert q['t0']==t0 and q['t1']==t1 and q['heat']==soil['heat']and q['face']==[[o['face'],*soil['face'][1:]],[0.,0.,0.]]and q['source_in']==[soil['source_in'],[0.,0.]]and q['source_out']==[soil['source_out'],[0.,0.]]
   assert q['boundary_t'][0]==[o['surface_temperature'],soil['bottom_T']]and q['source_t'][0]==soil['source_T']
   assert q['conduction'][0]==float(o['contact'])and abs(EX(q['conduction'][0])-o['contact'])<D('1e-27')and q['conduction'][2]==0.
   assert abs(EX(q['conduction'][1])-EX(properties['soil_conductance'])*dt*(EX(t1[0])-EX(t1[1])))<D('1e-12')
   for key,mm,tt in [('m0',m0,t0),('m1',m1,t1)]:
    for j in range(2):
     want=phase(p,EX(mm[j]),EX(tt[j]));pe=max(abs(EX(q[key][k][j])-want[k])for k in range(2));assert pe<=ML;maximum['phase']=max(maximum['phase'],pe)
   for j in range(2):
    expected=EX(m0[j])+EX(q['face'][0][j])-EX(q['face'][0][j+1])+EX(soil['source_in'][j])-EX(soil['source_out'][j]);assert abs(EX(m1[j])-expected)<=ML
   atm,terms=atmospheric(properties,f,dt,EX(o['surface_temperature']));assert abs(atm-o['atmosphere'])<D('1e-24')and all(abs(a-o[key])<D('1e-24')for a,key in zip(terms,('shortwave','longwave','emission','air')))
   contact_error=o['contact']-EX(properties['surface_conductance'])*dt*(EX(o['surface_temperature'])-EX(t1[0]));assert abs(contact_error-o['contact_residual'])<D('1e-24')
   mixed_temperature=D(0)
   if o['bare']:
    assert a['surface']==b['surface']==[0.,0.,0.]and not a['surface_available']and o['phase_calls']==0 and o['phase_status']==-1 and o['phase_stages']==0
    assert o['face']==-f['evaporation']and o['donor_temperature']==t1[0]and o['donor_known']
    skin=atm-o['contact']-EX(f['evaporation'])*(hv(EX(o['surface_temperature']))-hl(p,EX(t1[0])));assert abs(skin-o['skin_residual'])<D('1e-24')and abs(skin)<=EL/64;maximum['bare_skin_energy']=max(maximum['bare_skin_energy'],abs(skin))
   else:
    assert o['phase_calls']==o['iterations']and o['phase_status']==0 and o['phase_stages']==4
    lines=(folder/(stem+'-phase-actual-interface.txt')).read_text().splitlines();assert lines[0].split()==['0','4','T','T']
    before_phase=list(map(float,lines[1].split()));mixed=list(map(float,lines[2].split()));sub=list(map(float,lines[3].split()));heated=list(map(float,lines[4].split()));exports=list(map(float,lines[5].split()));after=lines[6].split()
    assert before_phase[:3]==b['surface']and heated[2]==exports[0]==o['surface_temperature']and heated[3]==o['face']and exports[1]==f['sublimation']and mixed[2]==exports[2]
    assert list(map(float,after[:3]))==a['surface']and(after[3]=='T')==a['surface_available'];mixed_temperature=EX(mixed[2])
    for part in('mix','sublimation','drain'):packet_check(folder,stem+'-'+part)
    mq=packet_from_bytes((folder/(stem+'-mix-request.txt')).read_bytes());sq=packet_from_bytes((folder/(stem+'-sublimation-request.txt')).read_bytes());dq=packet_from_bytes((folder/(stem+'-drain-request.txt')).read_bytes())
    assert mq['m0']==[[b['surface'][0]],[0.],[b['surface'][1]]]and mq['m1']==[[mixed[0]],[0.],[mixed[1]]]and mq['source_in']==[[f['rain']],[0.],[f['snow']]]
    assert sq['m0']==mq['m1']and sq['m1']==[[sub[0]],[0.],[sub[1]]]and sq['source_out']==[[0.],[f['sublimation']],[0.]]and sq['heat']==[mixed[3]]
    assert dq['m0']==[[heated[0]],[0.],[heated[1]]]and dq['m1']==[[a['surface'][0]],[0.],[a['surface'][1]]]and dq['source_out']==[[o['face']],[0.],[0.]]and dq['t0']==dq['t1']==[heated[2]]
    tq=thermal_packet(material,sub,heated,sub[3]);caloric(tq,parse(folder/(stem+'-thermal-ledger.txt')))
    # Actual public31 inputs/outputs reconstruct its private packet explicitly.
    for endpoint in(mixed,sub,heated):
     assert min(endpoint[:2])>=0 and not(endpoint[0]>0 and endpoint[1]>0 and endpoint[2]!=0)
    staged=surface_stock(p,a['surface'])-surface_stock(p,b['surface'])-EX(f['rain'])*hl(p,EX(f['rain_T']))-EX(f['snow'])*hi(p,EX(f['snow_T']))-EX(before_phase[3])+EX(exports[1])*hv(EX(exports[2]))+EX(o['face'])*hl(p,EX(exports[0]))
    assert abs(staged)<=EL and abs(staged-EX(exports[3]))<EL/16;maximum['actual_staged_surface_energy']=max(maximum['actual_staged_surface_energy'],abs(staged))
    assert abs(EX(before_phase[3])+o['contact']-o['atmosphere']+o['atmosphere_residual']-o['heat_rounding'])<D('1e-24')
    assert abs(o['face']-max(0.,heated[0]-properties['retention']*heated[1]))<1e-14
    if o['face']>0:assert o['donor_known']and o['donor_temperature']==heated[2]
    if step==2:
     assert not a['surface_available']and a['surface']==[0.,0.,0.]and o['surface_temperature']>0 and o['face']>0
     assert EX(o['face'])*hl(p,EX(o['surface_temperature']))>D(1000),'Zero empty donor would be undetected'
   ext,netM=true_exterior(p,properties,soil,f,dt,EX(o['surface_temperature']),list(map(EX,t1)),mixed_temperature)
   assert abs(ext-o['exterior_increment'])<D('1e-24')and abs(netM-o['water_increment'])<D('1e-27')
   assert abs(a['exterior']-b['exterior']-ext)<D('1e-24')and abs(a['water']-b['water']-netM)<D('1e-27')
   ge=total_physical_stock(p,a)-total_physical_stock(p,initial)-a['exterior'];gm=total_physical_mass(p,a)-total_physical_mass(p,initial)-a['water'];assert abs(ge)<=EL and abs(gm)<=ML
   # Both real parent origins and independent physical initial stocks stay fixed.
   producer_energy=sum(EX(x)for x in v['u1'])+EX(float(surface_stock(p,a['surface'])))-a['origin']-a['exterior'];assert abs(producer_energy-o['energy_residual'])<EL/16
   assert abs(o['energy_residual'])<=EL and abs(o['mass_residual'])<=ML
   root=roots[step-1];te=max(abs(EX(t1[j])-D(root['soil_temperature_C'][j]))for j in range(2));se=abs(EX(o['surface_temperature'])-D(root['surface_temperature_used_C']));assert te<=D('1e-10')and se<=D('1e-10')
   mass_error=max(abs(D(x))for x in ref['mass_residual']);energy_error=max(abs(D(x))for x in ref['energy_residual'])
   for key,val in [('mass',mass_error),('local_energy',energy_error),('global_energy',abs(ge)),('global_mass',abs(gm)),('soil_temperature',te),('surface_temperature',se),('interface',o['interface_error'])]:maximum[key]=max(maximum[key],val)
   rows.append(dict(mode=mode,index=step,regime=root['regime'],surface_temperature_used_C=o['surface_temperature'],surface_after=a['surface'],soil_temperature_C=t1,liquid_face_kg_m2=o['face'],surface_available=a['surface_available'],local_energy_residual_J_m2=str(energy_error),independent_physical_fixed_origin_residual_J_m2=str(ge),independent_surface_temperature_error_C=str(se),independent_soil_temperature_error_C=str(te),actual_direct_and_retry_original_counters_exact=True));previous=a
  assert(folder/'final.bin').read_bytes()==(folder/'step-5-committed.bin').read_bytes()
 for i in(3,4,5):
  for suffix in('before.bin','after-trial.bin','direct.bin','candidate.bin','committed.bin','observation.txt','direct-observation.txt','soil-request.txt','soil-ledger.txt','soil-water.txt'):
   assert(directory/'hot'/f'step-{i}-{suffix}').read_bytes()==(directory/'cold'/f'step-{i}-{suffix}').read_bytes()
 assert counts['parent_trials']==45
 return dict(optimization=build['optimization'],actual_binary_source=SCI,maximum={k:str(v)for k,v in maximum.items()},contexts=rows,actual_raw_trial_counts=counts,full_688byte_parent_and_nested_soil_own_cold_exact=True,all_real_late_phase_soil_bare_strict_refusals_and_native_targets_exact=True,all_surface_stage_and_soil_caloric_ledgers_independently_read=True,private_PW31_thermal_request_explicitly_reconstructed_from_actual_public_inputs_outputs=True,whole_SWAP_energy_qualified=False)
