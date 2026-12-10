"""Independent actual-profile packets, physical stocks, true ports and full rollback."""
import argparse,hashlib,json,struct,subprocess,sys
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science58.read import quad,state as leaf_state,phase,stock
from tests.nomacro_science60.read import caloric,packet_check,atmospheric,hl,hi,hv,surface_stock,thermal_packet
from tests.nomacro_science57.packet import packet_from_bytes
from tests.nomacro_energy13.run import parse
from tests.nomacro_science61.physics import ideal_sequence
SCI='7b3f81f6df9fa993ed32e11deab7ead99251e694';H=lambda b:hashlib.sha256(b).hexdigest();EX=D.from_float
ML=EX(1e-12);EL=EX(1e-5)
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)

def soil_state(raw):
 magic,version,n=struct.unpack_from('<qqq',raw);assert magic==0x5335505246303631 and version==1 and 1<=n<=256 and len(raw)==8*(19+22*n)
 identity=raw[24:88].decode();assert len(identity)==64 and all(x in'0123456789abcdef'for x in identity)
 children=[leaf_state(raw[152+176*i:328+176*i])for i in range(n)]
 assert all(c['generation']==children[0]['generation']and c['time']==children[0]['time']for c in children)
 return dict(context=identity,cells=n,origin=quad(raw[88:104]),mass_origin=quad(raw[104:120]),exterior=quad(raw[120:136]),water=quad(raw[136:152]),children=children,generation=children[0]['generation'],time=children[0]['time'])

def state(raw):
 magic,version,n=struct.unpack_from('<qqq',raw);assert magic==0x5335535052303631 and version==1 and 1<=n<=256 and len(raw)==8*(42+22*n)
 identity=raw[24:88].decode();assert len(identity)==64 and all(x in'0123456789abcdef'for x in identity)
 available,=struct.unpack_from('<q',raw,152);assert available in(0,1);surface=list(struct.unpack_from('<ddd',raw,160));child=soil_state(raw[184:]);assert child['cells']==n
 assert available==(surface[0]+surface[1]>0)and min(surface[:2])>=0
 if not available:assert surface==[0.,0.,0.]
 if min(surface[:2])>0:assert surface[2]==0
 if surface[2]>0:assert surface[1]==0
 if surface[2]<0:assert surface[0]==0
 return dict(context=identity,cells=n,origin=quad(raw[88:104]),mass_origin=quad(raw[104:120]),exterior=quad(raw[120:136]),water=quad(raw[136:152]),surface=surface,surface_available=bool(available),soil=child,generation=child['generation'],time=child['time'])

PREFIX=('iterations','phase_calls','soil_calls','soil_cell_calls','phase_status','phase_stages','soil_status','soil_iterations')
SUFFIX=('parent_status','bare_evaluations','atmosphere_queries','caloric_queries')
REAL_FIELDS=('contact','atmosphere','shortwave','longwave','emission','air','interface_error','contact_residual','atmosphere_residual','skin_residual','heat_rounding','energy_residual','mass_residual','exterior_increment','water_increment')
def observation(p,n):
 lines=p.read_text().splitlines();assert len(lines)==5 and lines[0].strip()=='SP61_ACTUAL_OBSERVATION_V1'
 flags=lines[1].split();ints=list(map(int,lines[2].split()));small=list(map(float,lines[3].split()));values=list(map(D,lines[4].split()))
 assert len(flags)==4 and len(ints)==12+n and len(values)==15 and len(small)==3
 return dict(status=int(flags[0]),available=flags[1]=='T',bare=flags[2]=='T',donor_known=flags[3]=='T',surface_temperature=small[0],face=small[1],donor_temperature=small[2],cell_status=ints[8:8+n],**dict(zip(PREFIX,ints[:8])),**dict(zip(SUFFIX,ints[-4:])),**dict(zip(REAL_FIELDS,values)))

def total_stock(materials,s):return surface_stock(materials[0],s['surface'])+sum(stock(p,EX(c['mass']),EX(c['temperature']))for p,c in zip(materials,s['soil']['children']))
def total_mass(materials,s):return sum(map(EX,s['surface'][:2]))+sum(phase(p,EX(c['mass']),EX(c['temperature']))[2]for p,c in zip(materials,s['soil']['children']))
def exterior(p,properties,soil,f,dt,skin,temperature,mixed):
 n=len(temperature);at,_=atmospheric(properties,f,dt,skin)
 incoming=EX(f['rain'])*hl(p,EX(f['rain_T']))+EX(f['snow'])*hi(p,EX(f['snow_T']))
 vapor=EX(f['sublimation'])*hv(mixed)+EX(f['evaporation'])*hv(skin)
 bottom=EX(soil['face'][n])*hl(p,temperature[-1]if soil['face'][n]>0 else EX(soil['bottom_T']))
 sources=sum(EX(soil['heat'][j])+EX(soil['source_in'][j])*hl(p,EX(soil['source_T'][j]))-EX(soil['source_out'][j])*hl(p,temperature[j])for j in range(n))
 mass=EX(f['rain'])+EX(f['snow'])-EX(f['sublimation'])-EX(f['evaporation'])-EX(soil['face'][n])+sum(map(EX,soil['source_in']))-sum(map(EX,soil['source_out']))
 return at+incoming-vapor-bottom+sources,mass

def validate_build(directory):
 b=json.loads((directory/'BUILD.json').read_bytes());r=json.loads((directory/'RESULT.json').read_bytes())
 assert b['actual_source']==r['actual_source']==SCI and b['exit_code']==0 and b['compiler_link_commands']==1 and b['compiler_source_units']==13
 assert b['compiler_sha256']=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
 assert H((directory/'surface-profile61.exe').read_bytes())==r['executable_sha256']
 assert r['original_model_periods']==r['excluded_pair_actual_selections']==0 and not r['implementation_qualified']and not r['whole_SWAP_energy_qualified']and not r['canonical_admitted']
 assert r['component_processes']==6 and r['accepted_coupled_intervals']==24 and r['parent_trials_with_original_observation_files']==153
 for name,pin in b['source_sha256'].items():
  path=Path(name);raw=(directory/'source'/path.name).read_bytes();assert H(raw)==pin
  if path.is_relative_to(ROOT):
   source=git('show',SCI+':'+path.relative_to(ROOT).as_posix());assert pin in(H(source),H(source.replace(b'\n',b'\r\n')))
 assert(directory/'driver61.f90').read_bytes()==(directory/'source/driver61.f90').read_bytes()
 assert b['driver_generator_sha256']in(H(git('show',SCI+':tests/nomacro_science61/driver61.py')),H(git('show',SCI+':tests/nomacro_science61/driver61.py').replace(b'\n',b'\r\n')))
 return b,r

def variant(directory,contract,case,roots,build,producer):
 n=case['cells'];directory=directory/('N'+str(n));materials=case['material'];p=materials[0]
 bnd=json.loads((directory/'BINDING.json').read_bytes());forcing=json.loads((directory/'FORCING.json').read_bytes());reported=next(c for c in producer['cases']if c['cells']==n)
 payload={k:v for k,v in bnd.items()if k not in('context','soil_context','cell_contexts')};identity=H(json.dumps(payload,sort_keys=True,separators=(',',':')).encode());assert identity==bnd['context']==reported['context']
 assert bnd['soil_context']==H(json.dumps(dict(parent=identity,role='profile61'),sort_keys=True,separators=(',',':')).encode())
 assert bnd['cell_contexts']==[H(json.dumps(dict(parent=identity,role='soil58',cell=j+1),sort_keys=True,separators=(',',':')).encode())for j in range(n)]
 assert bnd['contract_sha256']==H(git('show',SCI+':integration/nomacro-science61/CONTRACT.json'))and bnd['case']==case and bnd['initial_surface']==contract['initial_surface']
 assert forcing['times']==contract['times']and forcing['soil']==case['soil_forcing']and forcing['surface']==contract['surface_forcing']and forcing['known_bottom_conduction']==[0.]*5
 properties=bnd['properties'];assert properties['surface_conductance']==contract['surface_conductance_W_m2_K']and properties['soil_conductance']==case['interior_conductance_W_m2_K']and properties['seconds_per_time_unit']==contract['time_unit_seconds']and properties['retention']==contract['retention']
 assert{k:properties[k]for k in('albedo','emissivity','sigma')}=={k:contract['atmosphere_parameters'][v]for k,v in [('albedo','albedo'),('emissivity','emissivity'),('sigma','sigma_W_m2_K4')]}
 assert properties['air_contact_W_m2_K']*10==contract['atmosphere_parameters']['air_contact_J_m2_K']
 assert(directory/'cold/initial.bin').read_bytes()==(directory/'hot/checkpoint.bin').read_bytes()==(directory/'hot/step-2-committed.bin').read_bytes()
 initial=state((directory/'hot/initial.bin').read_bytes());assert initial['cells']==n and initial['surface']==[1.,1.,0.]and initial['generation']==1 and initial['time']==case['initial_soil']['time']and initial['exterior']==initial['water']==0
 assert[c['temperature']for c in initial['soil']['children']]==case['initial_soil']['temperature_C']and[c['mass']for c in initial['soil']['children']]==case['initial_soil']['total_water_kg_m2']
 assert abs(initial['origin']-total_stock(materials,initial))<=EL/16 and abs(initial['mass_origin']-total_mass(materials,initial))<=ML/16
 maximum={k:D(0)for k in('phase','mass','local_energy','global_energy','global_mass','soil_temperature','surface_temperature','interface','actual_staged_surface_energy','bare_skin_energy','actual_leaf_local_energy','actual_leaf_global_energy','actual_leaf_interface')};rows=[];counts=dict(parent_trials=0,phase_calls=0,soil_calls=0,soil_cell_calls=0,bare_evaluations=0,atmosphere_queries=0,caloric_queries=0);leaf_packets=0
 phase_ids=[j for j in range(1,27)if not(n==1 and j==19)and not(n<3 and j==26)];native_ids=[j for j in range(1,25)if not(n==1 and j==24)]
 for mode in('hot','cold'):
  folder=directory/mode;before_initial=(folder/'initial.bin').read_bytes();assert(folder/'after-readonly-controls.bin').read_bytes()==before_initial
  material=packet_from_bytes(sorted(folder.glob('step-*-mix-request.txt'))[0].read_bytes());assert material['phase']==[1,2,3]and material['cp']==[p['water_cp'],1819.,p['ice_cp']]and material['href']==[0.,2501000.,-p['latent']]
  groups={}
  for row in(folder/'witness.txt').read_text().splitlines():
   values=row.split();groups.setdefault(values[0],[]).append(values)
  expected={'FACTORY_REFUSAL61','BARE_REFUSAL61','BARE_NATIVE_REFUSAL61','STATE61'}|({'REFUSAL61','NATIVE_REFUSAL61'}if mode=='hot'else set());assert set(groups)==expected
  controls=[('FACTORY_REFUSAL61',list(range(1,27))),('BARE_REFUSAL61',list(range(1,6))),('BARE_NATIVE_REFUSAL61',list(range(1,5)))]+([('REFUSAL61',phase_ids),('NATIVE_REFUSAL61',native_ids)]if mode=='hot'else[])
  for tag,ids in controls:assert[int(r[1])for r in groups[tag]]==ids and all(int(r[2])!=0 for r in groups[tag])
  for prefix,target,ids in [('bare-refusal',3,list(range(1,6)))]+([('refusal',2,phase_ids)]if mode=='hot'else[]):
   before=(folder/f'step-{target}-before.bin').read_bytes()
   for j in ids:
    o=observation(folder/f'{prefix}-{j}-observation.txt',n);assert o['status']!=0 and not o['available']and(folder/f'{prefix}-{j}-after.bin').read_bytes()==before
    v=parse(folder/f'{prefix}-{j}-soil-ledger.txt');assert not v['evaluated']and not v['admissible']and not v['whole_swap']
    if prefix=='refusal':
     v=parse(folder/f'{prefix}-{j}-phase-ledger.txt');assert not v['evaluated']and not v['admissible']
     if j==12:assert o['status']==6155 and o['phase_status']==0 and o['phase_stages']==4 and o['soil_calls']==o['phase_calls']==1 and o['cell_status']==[0]*(n-1)+[5803]
     if j==13:assert o['status']==6157 and o['phase_status']==o['soil_status']==0 and o['iterations']==1 and o['interface_error']>EL/64
     if j==19:assert n>1 and o['status']==6155 and o['phase_status']==0 and o['soil_status']==6105 and o['cell_status']==[0]*n
     if j==26:
      middle=(n+1)//2;assert n>=3 and o['status']==6155 and o['phase_status']==0 and o['phase_stages']==4 and o['soil_calls']==1 and o['cell_status']==[0]*(middle-1)+[5803]+[5801]*(n-middle)
    else:
     if j==2:assert o['status']==6155 and o['phase_calls']==0 and o['phase_status']==-1 and o['soil_calls']==1 and o['cell_status']==[0]*(n-1)+[5803]
     if j==3:assert o['status']==6157 and o['soil_status']==0 and o['iterations']==1 and o['bare_evaluations']>=3 and o['interface_error']>EL/64
  for prefix,target,ids,foreign_index in [('bare-native-refusal',3,list(range(1,5)),4)]+([('native-refusal',2,native_ids,22)]if mode=='hot'else[]):
   before=(folder/f'step-{target}-before.bin').read_bytes()
   for j in ids:assert(folder/f'{prefix}-{j}-after.bin').read_bytes()==before and((folder/f'{prefix}-{j}-attempt.bin').read_bytes()==before)==(j==foreign_index)
  for name in folder.glob('*-observation.txt'):
   o=observation(name,n);counts['parent_trials']+=1
   for key in counts:
    if key!='parent_trials':counts[key]+=o[key]
  previous=state(before_initial);ids=list(range(1 if mode=='hot'else 3,6));assert len(groups['STATE61'])==len(ids)
  for step in ids:
   stem=f'step-{step}';before=(folder/(stem+'-before.bin')).read_bytes();candidate=(folder/(stem+'-candidate.bin')).read_bytes();a=state(candidate);b=state(before);o=observation(folder/(stem+'-observation.txt'),n)
   assert b==previous and before==(folder/(stem+'-after-trial.bin')).read_bytes()and candidate==(folder/(stem+'-direct.bin')).read_bytes()==(folder/(stem+'-committed.bin')).read_bytes()
   assert(folder/(stem+'-direct-observation.txt')).read_bytes()==(folder/(stem+'-observation.txt')).read_bytes()
   assert candidate[272:304]==before[272:304]and candidate[88:120]==before[88:120]
   assert all((aa['origin'],aa['mass_origin'])==(bb['origin'],bb['mass_origin'])for aa,bb in zip(a['soil']['children'],b['soil']['children']))
   assert a['context']==b['context']==identity and a['cells']==n and a['generation']==step+1==b['generation']+1 and a['time']==forcing['times'][step-1]
   assert a['soil']['context']==bnd['soil_context']and[c['context']for c in a['soil']['children']]==bnd['cell_contexts']and candidate[184:]==(folder/(stem+'-profile61-native.bin')).read_bytes()
   assert o['status']==0 and o['available']and o['soil_status']==o['parent_status']==0 and o['cell_status']==[0]*n and o['soil_calls']==o['iterations']
   assert o['interface_error']<=EL/64 and o['interface_error']==max(abs(o[k])for k in('contact_residual','atmosphere_residual','skin_residual','heat_rounding'))
   soil=forcing['soil'][step-1];f=forcing['surface'][step-1];dt=(EX(a['time'])-EX(b['time']))*EX(properties['seconds_per_time_unit']);t0=[c['temperature']for c in b['soil']['children']];t1=[c['temperature']for c in a['soil']['children']];m0=[c['mass']for c in b['soil']['children']];m1=[c['mass']for c in a['soil']['children']]
   q,v,ref=packet_check(folder,stem+'-soil');assert q['phase']==[1,3]and q['cp']==[p['water_cp'],p['ice_cp']]and q['href']==[0.,-p['latent']]and q['solid']==[p['background_capacity']for p in materials]and q['tref']==0
   assert q['inventory_known']==[[True,True],[True,True]]and q['t0']==t0 and q['t1']==t1 and q['heat']==soil['heat']and q['face']==[[o['face'],*soil['face'][1:]],[0.]*(n+1)]and q['source_in']==[soil['source_in'],[0.]*n]and q['source_out']==[soil['source_out'],[0.]*n]
   assert q['boundary_t'][0]==[o['surface_temperature'],soil['bottom_T']]and q['source_t'][0]==soil['source_T']
   assert q['conduction'][0]==float(o['contact'])and abs(EX(q['conduction'][0])-o['contact'])<D('1e-27')and q['conduction'][n]==0.
   for j in range(n-1):assert abs(EX(q['conduction'][j+1])-EX(properties['soil_conductance'][j])*dt*(EX(t1[j])-EX(t1[j+1])))<D('1e-12')
   for key,mm,tt in [('m0',m0,t0),('m1',m1,t1)]:
    for j in range(n):
     want=phase(materials[j],EX(mm[j]),EX(tt[j]));pe=max(abs(EX(q[key][k][j])-want[k])for k in range(2));assert pe<=ML;maximum['phase']=max(maximum['phase'],pe)
   for j in range(n):
    expected=EX(m0[j])+EX(q['face'][0][j])-EX(q['face'][0][j+1])+EX(soil['source_in'][j])-EX(soil['source_out'][j]);assert abs(EX(m1[j])-expected)<=ML
   # Read both real direct and retry winning leaf trials, not reconstructed calls.
   for suffix in('-direct',''):
    coupling=(folder/(stem+suffix+'-soil-coupling.txt')).read_text().splitlines();assert len(coupling)==4 and int(coupling[0])==n
    used_t=list(map(float,coupling[1].split()));used_q=list(map(float,coupling[2].split()));final_q=list(map(float,coupling[3].split()));assert len(used_t)==n and len(used_q)==len(final_q)==n-1
    assert final_q==q['conduction'][1:n]
    for j in range(n-1):assert abs(EX(used_q[j])-EX(properties['soil_conductance'][j])*dt*(EX(used_t[j])-EX(used_t[j+1])))<D('1e-12')and abs(EX(used_q[j])-EX(final_q[j]))<=EL/1024
    ports=[q['conduction'][0],*used_q,q['conduction'][-1]]
    for j in range(n):
     leaf=stem+suffix+'-leaf-'+str(j+1);lq,lv,lr=packet_check(folder,leaf);leaf_packets+=1;lines=(folder/(leaf+'-status.txt')).read_text().splitlines();flags=lines[0].split();assert len(lines)==2 and flags[0:2]==['0','T']and int(flags[2])>0 and int(flags[3])==0
     assert lq['phase']==q['phase']and lq['cp']==q['cp']and lq['href']==q['href']and lq['solid']==[materials[j]['background_capacity']]and lq['t0']==[t0[j]]and lq['t1']==[t1[j]]
     assert lq['m0']==[[q['m0'][0][j]],[q['m0'][1][j]]]and lq['m1']==[[q['m1'][0][j]],[q['m1'][1][j]]]
     assert lq['face']==[q['face'][0][j:j+2],[0.,0.]]and lq['source_in']==[[soil['source_in'][j]],[0.]]and lq['source_out']==[[soil['source_out'][j]],[0.]]
     assert lq['boundary_t'][0]==[o['surface_temperature']if j==0 else used_t[j-1],soil['bottom_T']if j==n-1 else used_t[j+1]]and lq['source_t'][0]==[soil['source_T'][j]]
     assert lq['conduction']==[0.,0.]and lq['heat']==[float(EX(soil['heat'][j])+EX(ports[j])-EX(ports[j+1]))]
     assert lv['u0']==[v['u0'][j]]and lv['u1']==[v['u1'][j]]
     for face in(0,1):
      mismatch=abs(EX(lv['phase_energy_face'][2*face])-EX(v['phase_energy_face'][2*(j+face)]));assert mismatch<=EL/64;maximum['actual_leaf_interface']=max(maximum['actual_leaf_interface'],mismatch)
     aa=a['soil']['children'][j];bb=b['soil']['children'][j];seed=initial['soil']['children'][j]
     assert aa['exterior']-bb['exterior']==EX(lv['net_energy'][0])and abs(EX(lv['net_energy'][0])-D(lr['net_energy'][0]))<=EL/16
     le=stock(materials[j],EX(aa['mass']),EX(aa['temperature']))-stock(materials[j],EX(seed['mass']),EX(seed['temperature']))-aa['exterior'];lm=phase(materials[j],EX(aa['mass']),EX(aa['temperature']))[2]-phase(materials[j],EX(seed['mass']),EX(seed['temperature']))[2]-aa['water'];assert abs(le)<=EL and abs(lm)<=ML
     actual_er,actual_mr=map(D,lines[1].split());assert abs(actual_er)<=EL and abs(actual_mr)<=ML and abs(actual_er-le)<=EL/16
     maximum['actual_leaf_local_energy']=max(maximum['actual_leaf_local_energy'],max(abs(D(x))for x in lr['energy_residual']));maximum['actual_leaf_global_energy']=max(maximum['actual_leaf_global_energy'],abs(le))
   assert(folder/(stem+'-soil-coupling.txt')).read_bytes()==(folder/(stem+'-direct-soil-coupling.txt')).read_bytes()
   for j in range(n):
    for end in('request.txt','ledger.txt','water.txt','status.txt'):assert(folder/(stem+'-leaf-'+str(j+1)+'-'+end)).read_bytes()==(folder/(stem+'-direct-leaf-'+str(j+1)+'-'+end)).read_bytes()
   atm,terms=atmospheric(properties,f,dt,EX(o['surface_temperature']));assert abs(atm-o['atmosphere'])<D('1e-24')and all(abs(value-o[key])<D('1e-24')for value,key in zip(terms,('shortwave','longwave','emission','air')))
   assert abs(o['contact']-EX(properties['surface_conductance'])*dt*(EX(o['surface_temperature'])-EX(t1[0]))-o['contact_residual'])<D('1e-24')
   mixed_temperature=D(0)
   if o['bare']:
    assert a['surface']==b['surface']==[0.,0.,0.]and not a['surface_available']and o['phase_calls']==0 and o['phase_status']==-1 and o['phase_stages']==0
    assert o['face']==-f['evaporation']and o['donor_temperature']==t1[0]and o['donor_known']
    skin=atm-o['contact']-EX(f['evaporation'])*(hv(EX(o['surface_temperature']))-hl(p,EX(t1[0])));assert abs(skin-o['skin_residual'])<D('1e-24')and abs(skin)<=EL/64;maximum['bare_skin_energy']=max(maximum['bare_skin_energy'],abs(skin))
   else:
    assert o['phase_calls']==o['iterations']and o['phase_status']==0 and o['phase_stages']==4
    lines=(folder/(stem+'-phase-actual-interface.txt')).read_text().splitlines();assert lines[0].split()==['0','4','T','T'];prior=list(map(float,lines[1].split()));mixed=list(map(float,lines[2].split()));sub=list(map(float,lines[3].split()));heated=list(map(float,lines[4].split()));exports=list(map(float,lines[5].split()));after=lines[6].split()
    assert prior[:3]==b['surface']and heated[2]==exports[0]==o['surface_temperature']and heated[3]==o['face']and exports[1]==f['sublimation']and mixed[2]==exports[2]
    assert list(map(float,after[:3]))==a['surface']and(after[3]=='T')==a['surface_available'];mixed_temperature=EX(mixed[2])
    for part in('mix','sublimation','drain'):packet_check(folder,stem+'-'+part)
    mq=packet_from_bytes((folder/(stem+'-mix-request.txt')).read_bytes());sq=packet_from_bytes((folder/(stem+'-sublimation-request.txt')).read_bytes());dq=packet_from_bytes((folder/(stem+'-drain-request.txt')).read_bytes())
    assert mq['m0']==[[b['surface'][0]],[0.],[b['surface'][1]]]and mq['m1']==[[mixed[0]],[0.],[mixed[1]]]and mq['source_in']==[[f['rain']],[0.],[f['snow']]]
    assert sq['m0']==mq['m1']and sq['m1']==[[sub[0]],[0.],[sub[1]]]and sq['source_out']==[[0.],[f['sublimation']],[0.]]and sq['heat']==[mixed[3]]
    assert dq['m0']==[[heated[0]],[0.],[heated[1]]]and dq['m1']==[[a['surface'][0]],[0.],[a['surface'][1]]]and dq['source_out']==[[o['face']],[0.],[0.]]and dq['t0']==dq['t1']==[heated[2]]
    caloric(thermal_packet(material,sub,heated,sub[3]),parse(folder/(stem+'-thermal-ledger.txt')))
    for endpoint in(mixed,sub,heated):assert min(endpoint[:2])>=0 and not(endpoint[0]>0 and endpoint[1]>0 and endpoint[2]!=0)
    staged=surface_stock(p,a['surface'])-surface_stock(p,b['surface'])-EX(f['rain'])*hl(p,EX(f['rain_T']))-EX(f['snow'])*hi(p,EX(f['snow_T']))-EX(prior[3])+EX(exports[1])*hv(EX(exports[2]))+EX(o['face'])*hl(p,EX(exports[0]))
    assert abs(staged)<=EL and abs(staged-EX(exports[3]))<EL/16;maximum['actual_staged_surface_energy']=max(maximum['actual_staged_surface_energy'],abs(staged))
    assert abs(EX(prior[3])+o['contact']-o['atmosphere']+o['atmosphere_residual']-o['heat_rounding'])<D('1e-24')
    assert abs(o['face']-max(0.,heated[0]-properties['retention']*heated[1]))<1e-14
    if o['face']>0:assert o['donor_known']and o['donor_temperature']==heated[2]
    if step==2:assert not a['surface_available']and a['surface']==[0.,0.,0.]and o['surface_temperature']>0 and EX(o['face'])*hl(p,EX(o['surface_temperature']))>D(1000)
   ext,netM=exterior(p,properties,soil,f,dt,EX(o['surface_temperature']),list(map(EX,t1)),mixed_temperature)
   assert abs(ext-o['exterior_increment'])<D('1e-24')and abs(netM-o['water_increment'])<D('1e-27')
   assert abs(a['exterior']-b['exterior']-ext)<D('1e-24')and abs(a['water']-b['water']-netM)<D('1e-27')
   ge=total_stock(materials,a)-total_stock(materials,initial)-a['exterior'];gm=total_mass(materials,a)-total_mass(materials,initial)-a['water'];assert abs(ge)<=EL and abs(gm)<=ML
   producer_energy=sum(EX(x)for x in v['u1'])+EX(float(surface_stock(p,a['surface'])))-a['origin']-a['exterior'];assert abs(producer_energy-o['energy_residual'])<EL/16 and abs(o['energy_residual'])<=EL and abs(o['mass_residual'])<=ML
   root=roots[step-1];te=max(abs(EX(t1[j])-D(root['soil_temperature_C'][j]))for j in range(n));se=abs(EX(o['surface_temperature'])-D(root['surface_temperature_used_C']));assert te<=D('1e-10')and se<=D('1e-10')
   mass_error=max(abs(D(x))for x in ref['mass_residual']);energy_error=max(abs(D(x))for x in ref['energy_residual'])
   for key,value in [('mass',mass_error),('local_energy',energy_error),('global_energy',abs(ge)),('global_mass',abs(gm)),('soil_temperature',te),('surface_temperature',se),('interface',o['interface_error'])]:maximum[key]=max(maximum[key],value)
   rows.append(dict(mode=mode,index=step,regime=root['regime'],cells=n,surface_temperature_used_C=o['surface_temperature'],surface_after=a['surface'],soil_temperature_C=t1,liquid_face_kg_m2=o['face'],local_energy_residual_J_m2=str(energy_error),independent_physical_fixed_origin_residual_J_m2=str(ge),independent_surface_temperature_error_C=str(se),independent_soil_temperature_error_C=str(te),actual_direct_and_retry_original_counters_exact=True));previous=a
  assert(folder/'final.bin').read_bytes()==(folder/'step-5-committed.bin').read_bytes()
 for i in(3,4,5):
  for suffix in('before.bin','after-trial.bin','direct.bin','candidate.bin','committed.bin','observation.txt','direct-observation.txt','soil-request.txt','soil-ledger.txt','soil-water.txt'):assert(directory/'hot'/f'step-{i}-{suffix}').read_bytes()==(directory/'cold'/f'step-{i}-{suffix}').read_bytes()
 assert counts['parent_trials']==reported['parent_trials_with_original_observation_files']==16+10+len(phase_ids)
 assert leaf_packets==16*n
 return dict(cells=n,optimization=build['optimization'],actual_binary_source=SCI,maximum={k:str(v)for k,v in maximum.items()},contexts=rows,actual_raw_trial_counts=counts,actual_accepted_direct_and_retry_leaf_packets=leaf_packets,full_parent_native_bytes=(42+22*n)*8,full_parent_and_every_leaf_native_own_cold_exact=True,all_actual_late_last_and_selected_middle_soil_refusals_exact=True,all_actual_leaf_parent_and_surface_caloric_ledgers_independently_read=True,private_PW31_thermal_request_explicitly_reconstructed_from_actual_public_inputs_outputs=True,whole_SWAP_energy_qualified=False)

def main(O0,O2,output):
 assert not git('status','--porcelain');reader=git('rev-parse','HEAD').decode().strip();contract=json.loads(git('show',SCI+':integration/nomacro-science61/CONTRACT.json'));reports=[]
 with localcontext()as ctx:
  ctx.prec=100;roots={c['cells']:ideal_sequence(contract,c)for c in contract['cases']}
  for folder in(O0,O2):
   build,producer=validate_build(folder)
   reports.extend(variant(folder,contract,c,roots[c['cells']],build,producer)for c in contract['cases'])
 totals={key:sum(v['actual_raw_trial_counts'][key]for v in reports)for key in reports[0]['actual_raw_trial_counts']}
 result=dict(status='INDEPENDENT_LOCAL_VARIABLE_PROFILE_FULL_THERMAL_AND_ATOMIC_STATE_READ_PASS',actual_reader=reader,actual_binary_source=SCI,cases=reports,actual_accepted_profile_intervals=48,actual_raw_trial_counts=totals,bounded_local_observations_pass=True,native_four_qualified=False,canonical_admitted=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',original_B1_heat_defect_established=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items()if k!='cases'},indent=2));print(json.dumps([v['maximum']for v in reports],indent=2));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--O0',type=Path,required=True);p.add_argument('--O2',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.O0,a.O2,a.output)
