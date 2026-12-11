"""Fresh actual parent/child packets and complete physical/native state, no model."""
import argparse,copy,hashlib,json,math,struct,subprocess,sys
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science58.read import quad
from tests.nomacro_science60.read import atmospheric,hl,hi,hv,surface_stock
from tests.nomacro_science62.read import state as soil_state,observation as soil_observation,packet,physical as soil_physical,validate_state as validate_soil_state,exterior as soil_exterior
from tests.nomacro_science62.physics import stock,parts,d
from tests.nomacro_science63.physics import ideal_sequence
from tests.nomacro_science63.surface_read import surface_check
from tests.nomacro_energy13.oracle import observe as caloric_oracle
SCI='c891ab6518c3210bf77a588a87412ca7c499b7b5';EX=D.from_float;EL=EX(1e-5);ML=EX(1e-12);H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def dec(x):return D(str(x))

def state(raw):
 magic,version,n=struct.unpack_from('<qqq',raw);assert magic==0x5335534745303633 and version==1 and 1<=n<=256 and len(raw)==8*(52+9*n)
 identity=raw[24:88].decode();assert len(identity)==64 and all(v in '0123456789abcdef'for v in identity)
 available,=struct.unpack_from('<q',raw,184);assert available in (0,1);surface=list(struct.unpack_from('<ddd',raw,192));assert all(map(math.isfinite,surface))and min(surface[:2])>=0
 assert bool(available)==(sum(surface[:2])>0)
 if not available:assert surface==[0.,0.,0.]
 if min(surface[:2])>0:assert surface[2]==0
 if surface[2]>0:assert surface[1]==0
 if surface[2]<0:assert surface[0]==0
 child=soil_state(raw[216:]);assert child['cells']==n
 origins=[quad(raw[88+16*k:104+16*k])for k in range(3)];exterior=[quad(raw[136+16*k:152+16*k])for k in range(3)];assert all(v.is_finite()for v in origins+exterior)
 return dict(context=identity,cells=n,surface=surface,surface_available=bool(available),soil=child,origins=origins,exterior=exterior,generation=child['generation'],time=child['time'])

PREFIX=['iterations','phase_calls','soil_calls','soil_cell_calls','soil_root_evaluations','phase_status','phase_stages','soil_status','soil_iterations']
SUFFIX=['parent_status','bare_evaluations','atmosphere_queries','caloric_queries']
REAL=['contact','atmosphere','shortwave','longwave','emission','air','interface_error','contact_residual','atmosphere_residual','skin_residual','heat_rounding','energy_residual','mass_residual','gas_residual','exterior_increment','water_increment','gas_increment']
def observation(path,n):
 lines=path.read_text().splitlines();assert len(lines)==5 and lines[0].strip()=='SG63_ACTUAL_OBSERVATION_V1'
 flags=lines[1].split();ints=list(map(int,lines[2].split()));small=list(map(float,lines[3].split()));real=list(map(D,lines[4].split()));assert len(flags)==4 and len(ints)==n+13 and len(small)==3 and len(real)==17
 return dict(status=int(flags[0]),available=flags[1]=='T',bare=flags[2]=='T',donor_known=flags[3]=='T',surface_temperature=small[0],face=small[1],donor_temperature=small[2],cell_status=ints[9:9+n],**dict(zip(PREFIX,ints[:9])),**dict(zip(SUFFIX,ints[-4:])),**dict(zip(REAL,real)))

def physical(case,s):
 soil=soil_physical(case,s['soil']);return [sum((v[a]for v in soil),D(0))+(surface_stock(case['material'][0],s['surface'])if a==0 else sum(map(EX,s['surface'][:2]))if a==1 else D(0))for a in range(3)]

def validate(case,s,binding,parent_origins,cell_origins,physical_origins,initial_physical):
 assert s['context']==binding['context']and s['cells']==case['cells']and s['origins']==parent_origins
 validate_soil_state(case,s['soil'],binding['soil_context'],cell_origins,physical_origins)
 values=physical(case,s)
 for a,limit in enumerate([EL,ML,ML]):assert abs(values[a]-initial_physical[a]-s['exterior'][a])<=limit,('Physical parent fixed origin',a)
 if s['generation']==0:assert s['surface']==[1.,1.,0.]and s['exterior']==[0,0,0]
 return values

def true_exterior(case,properties,soil,f,dt,skin,temperature,mixed,q):
 p=case['material'][0];at,_=atmospheric(properties,f,dt,skin);energy=at+EX(f['rain'])*hl(p,EX(f['rain_T']))+EX(f['snow'])*hi(p,EX(f['snow_T']))-EX(f['sublimation'])*hv(mixed)-EX(f['evaporation'])*hv(skin)
 bottom=EX(soil['face'][-1]);energy-=bottom*hl(p,temperature[-1]if bottom>0 else EX(soil['bottom_T']))
 energy+=sum(EX(soil['heat'][j])+EX(soil['source_in'][j])*hl(p,EX(soil['source_T'][j]))-EX(soil['source_out'][j])*hl(p,temperature[j])for j in range(case['cells']))
 energy+=sum(EX(q['cp'][2])*(EX(q['source_in'][2][j])*EX(q['source_t'][2][j])-EX(q['source_out'][2][j])*temperature[j])for j in range(case['cells']))
 mass=EX(f['rain'])+EX(f['snow'])-EX(f['sublimation'])-EX(f['evaporation'])-bottom+sum(map(EX,soil['source_in']))-sum(map(EX,soil['source_out']))
 gas=sum(map(EX,q['source_in'][2]))-sum(map(EX,q['source_out'][2]));return [energy,mass,gas]

def counterexamples(q):
 assert len(q['t0'])>=2 and q['phase']==[1,3,4]
 bad=copy.deepcopy(q);bad['conduction'][1]+=1.;opposite=caloric_oracle(bad);assert max(abs(D(v))for v in opposite['energy_residual'])>EL and abs(D(opposite['columns'][2]))<=EL
 bad=copy.deepcopy(q)
 for key in ['phase','cp','href','m0','m1','face','source_in','source_out','source_t','inventory_known','source_t_known','boundary_t','boundary_t_known']:bad[key]=bad[key][:2]
 bad['transfer']=[[q['transfer'][a][b][:]for b in range(2)]for a in range(2)];missing=caloric_oracle(bad);error=max(abs(D(v))for v in missing['energy_residual']);assert error>EL
 j=max(range(len(q['t0'])),key=lambda j:q['source_in'][2][j]);assert q['source_in'][2][j]*q['cp'][2]>float(EL)
 bad=copy.deepcopy(q);bad['source_t'][2][j]+=1.;donor=caloric_oracle(bad);assert max(abs(D(v))for v in donor['energy_residual'])>EL
 return dict(equal_opposite_local_errors_with_unchanged_column_sum_refused=True,gas_stock_and_ports_omission_refused=True,maximum_gas_omission_local_error_J_m2=str(error),one_K_wrong_actual_active_gas_donor_refused=True)

def validate_build(directory):
 b=json.loads((directory/'BUILD.json').read_bytes());p=json.loads((directory/'RESULT.json').read_bytes());assert b['actual_source']==p['actual_source']==SCI and all(v['returncode']==0 for v in b['commands'])and len(b['commands'])==2
 assert b['compiler_sha256']=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'and b['actual_compile_units']==12 and p['actual_complete_source_closure']==12
 assert p['original_model_periods']==p['excluded_pair_actual_selections']==0 and p['component_processes']==8 and p['accepted_coupled_intervals']==32 and not p['implementation_qualified']and not p['whole_SWAP_energy_qualified']
 units=[line for line in git('ls-tree','-r','--name-only',SCI,'src/process','src/solver','tests/nomacro_science63/driver63.f90').decode().splitlines()]
 for name,pin in b['source_sha256'].items():
  name=name.replace('\\','/').split('/')[-1];body=(directory/'source'/name).read_bytes();assert H(body)==pin;matches=[v for v in units if v.split('/')[-1]==name];assert len(matches)==1 and git('show',SCI+':'+matches[0])==body
 executions=json.loads((directory/'EXECUTION.json').read_bytes());assert len(executions)==8 and all(v['returncode']==0 for v in executions)
 if 'actual_module_object_provider'in b:
  provider=b['actual_module_object_provider'];assert b['optimization']=='O0'and provider['actual_provider_source']=='22c78a1c93fdbe1bd54a8e1660c5f0bb8dda572e'and not provider['inherited_test_PASS']
  for row in provider['exact_actual_object_and_module_copies']:
   body=Path(row['source_path']).read_bytes();assert len(body)==row['bytes']and H(body)==row['sha256']and (directory/Path(row['copy_path']).name).read_bytes()==body
 return b,p

def variant(directory,contract,original_case,roots,build,producer):
 n=original_case['cells'];folder=directory/('N'+str(n));binding=json.loads((folder/'BINDING.json').read_bytes());forcing=json.loads((folder/'FORCING.json').read_bytes())
 payload={k:v for k,v in binding.items()if k not in ['context','soil_context']};identity=H(json.dumps(payload,sort_keys=True,separators=(',',':')).encode());assert identity==binding['context']
 assert binding['soil_context']==H(json.dumps(dict(parent=identity,role='actual_profile_gas62'),sort_keys=True,separators=(',',':')).encode())
 assert binding['case']==original_case and binding['contract_sha256']==build['contract_sha256']and binding['initial_surface']==contract['initial_surface']and binding['gas_model']==contract['gas_model']
 assert forcing['times']==contract['times']and forcing['soil']==original_case['soil_forcing']and forcing['surface']==contract['surface_forcing']and forcing['known_bottom_conduction']==[0.]*5
 properties=binding['properties'];at=contract['atmosphere_parameters'];assert properties==dict(surface_conductance=contract['surface_conductance_W_m2_K'],retention=contract['retention'],albedo=at['albedo'],emissivity=at['emissivity'],sigma=at['sigma_W_m2_K4'],air_contact_W_m2_K=at['air_contact_J_m2_K']/10.,seconds_per_time_unit=contract['time_unit_seconds'],interior_conductance=original_case['interior_conductance_W_m2_K'])
 case={**original_case,'initial':dict(time=original_case['initial_soil']['time'],temperature=original_case['initial_soil']['temperature_C'],water=original_case['initial_soil']['total_water_kg_m2'],theta=[original_case['initial_soil']['total_water_kg_m2'][j]/(p['rho']*p['dz'])for j,p in enumerate(original_case['material'])])}
 initial=state((folder/'hot/initial.bin').read_bytes());q,v,_=packet(folder/'hot','step-1-direct-soil')
 cell_origins=[[EX(v['u0'][j]),sum(EX(q['m0'][a][j])for a in [0,1]),EX(q['m0'][2][j])]for j in range(n)];physical_origins=soil_physical(case,initial['soil']);initial_physical=physical(case,initial);parent_origins=initial['origins']
 assert parent_origins==[initial['soil']['origins'][0]-D(333580),initial['soil']['origins'][1]+D(2),initial['soil']['origins'][2]]
 validate(case,initial,binding,parent_origins,cell_origins,physical_origins,initial_physical)
 assert initial['generation']==0 and initial['time']==case['initial']['time']and initial['surface']==[1.,1.,0.]
 assert(folder/'cold/initial.bin').read_bytes()==(folder/'hot/checkpoint.bin').read_bytes()==(folder/'hot/step-2-committed.bin').read_bytes()
 maxima={key:D(0)for key in ['local_energy','global_energy','water_mass','gas_mass','phase','soil_temperature','surface_temperature','interface','actual_staged_surface_energy','bare_skin_energy','missing_gas_energy']}
 counts=dict(accepted_intervals=0,actual_leaf_packets=0,parent_trial_records=0,winning_child_records=0,root_helper_invocations_over_parent_trials=0,real_trial_refusals=0,native_refusals=0,stale_source_assertions_with_actual_afterimages=0)
 rows=[];negative_oracles=[]
 for mode in ['hot','cold']:
  base=folder/mode;assert(base/'after-constructor-controls.bin').read_bytes()==(base/'initial.bin').read_bytes();witness=(base/'witness.txt').read_text().splitlines();factory=[line.split()for line in witness if line.strip().startswith('FACTORY_REFUSAL63')];assert len(factory)==10 and [int(v[1])for v in factory]==list(range(1,11))and all(int(v[2])!=0 for v in factory)
  actual_refusals={line.strip().removeprefix('ACTUAL_REFUSAL63').split()[0]for line in witness if line.strip().startswith('ACTUAL_REFUSAL63')}
  checked_refusals=set()
  for path in base.glob('*-observation.txt'):
   header=path.read_text().splitlines()[0].strip()
   if header.startswith('PG62_'):counts['winning_child_records']+=1;continue
   o=observation(path,n);counts['parent_trial_records']+=1;counts['root_helper_invocations_over_parent_trials']+=o['soil_root_evaluations']
   if o['available']:continue
   name=path.name.removesuffix('-observation.txt');assert name in actual_refusals and o['status']!=0
   checked_refusals.add(name)
   step=int(name.split('-')[-1]if name.startswith('unknown-gas-')else name.split('-')[1]);before=(base/f'step-{step}-before.bin').read_bytes();assert(base/(name+'-after.bin')).read_bytes()==before
   absent=(base/(name+'-candidate-unavailable.txt')).read_text().split();assert len(absent)==2 and int(absent[0])!=0 and absent[1]=='F'
   assert not list(base.glob(name+'*-request.txt'))and not list(base.glob(name+'*-ledger.txt'))
   if '-refusal-'in name:
    which=int(name.split('-')[-1])
    if which in [9,18]:
     target=n if which==9 else(n+1)//2;assert o['status']==6305 and o['soil_calls']==1 and o['cell_status'][:target-1]==[0]*(target-1)and o['cell_status'][target-1]!=0 and o['soil_root_evaluations']>0
     if step==2:assert o['phase_status']==0 and o['phase_stages']==4
     if step==3:assert o['phase_calls']==0
    if which==10:assert o['status']==6307 and o['soil_status']==0 and o['iterations']==1 and o['interface_error']>EL/64
    if which==17:assert n>1 and o['status']==6305 and o['soil_status']==6209
   counts['real_trial_refusals']+=1
  assert checked_refusals==actual_refusals
  for prefix,target,ids,foreign in [('bare-native-refusal',3,range(1,4),None)]+([('native-refusal',2,range(1,27),26)]if mode=='hot'else[]):
   before=(base/f'step-{target}-before.bin').read_bytes()
   for which in ids:
    name=prefix+'-'+str(which);bad=(base/(name+'-attempt.bin')).read_bytes();assert(base/(name+'-after.bin')).read_bytes()==before
    try:
     decoded=state(bad);target_binding={**binding,'context':'e'*64}if which==foreign else binding;validate(case,decoded,target_binding,parent_origins,cell_origins,physical_origins,initial_physical)
    except (AssertionError,ValueError,UnicodeDecodeError,struct.error):pass
    else:raise AssertionError(('Independent complete native accepted actual malformed/foreign frame',n,mode,name))
    counts['native_refusals']+=1
  previous=state((base/'initial.bin').read_bytes())
  for step in (range(1,6)if mode=='hot'else range(3,6)):
   stem='step-'+str(step);before_raw=(base/(stem+'-before.bin')).read_bytes();after_raw=(base/(stem+'-committed.bin')).read_bytes();b=state(before_raw);a=state(after_raw);assert b==previous
   physical_before=validate(case,b,binding,parent_origins,cell_origins,physical_origins,initial_physical);physical_after=validate(case,a,binding,parent_origins,cell_origins,physical_origins,initial_physical)
   assert before_raw==(base/(stem+'-after-trial.bin')).read_bytes()and after_raw==(base/(stem+'-direct.bin')).read_bytes()==(base/(stem+'-candidate.bin')).read_bytes()==(base/(stem+'-after-stale.bin')).read_bytes()
   assert after_raw[216:]==(base/(stem+'-profile62-native.bin')).read_bytes()and a['generation']==step==b['generation']+1 and a['time']==contract['times'][step-1]
   counts['accepted_intervals']+=1;counts['stale_source_assertions_with_actual_afterimages']+=1
   assert(base/(stem+'-observation.txt')).read_bytes()==(base/(stem+'-direct-observation.txt')).read_bytes()
   p=case['material'][0];soil=forcing['soil'][step-1];surface_forcing=forcing['surface'][step-1];dt=(EX(a['time'])-EX(b['time']))*EX(properties['seconds_per_time_unit'])
   t0=[c['temperature']for c in b['soil']['cell']];t1=[c['temperature']for c in a['soil']['cell']]
   for suffix in ['-direct','']:
    name=stem+suffix;o=observation(base/(name+'-observation.txt'),n);child=soil_observation(base/(name+'-soil-observation.txt'));assert o['status']==o['soil_status']==o['parent_status']==0 and o['available']and o['cell_status']==[0]*n and o['soil_calls']==o['iterations']
    assert child['status']==0 and child['available']and child['cell_status']==[0]*n and child['attempts']==n*child['iterations']and len(child['conductive_used'])==2*n and len(child['conductive_final'])==n+1
    q,v,ref=packet(base,name+'-soil');assert(base/(name+'-parent-soil-request.txt')).read_bytes()==(base/(name+'-soil-request.txt')).read_bytes()and(base/(name+'-parent-soil-ledger.txt')).read_bytes()==(base/(name+'-soil-ledger.txt')).read_bytes()
    assert q['phase']==[1,3,4]and q['cp']==[p['water_cp'],p['ice_cp'],p['gas_cp']]and q['href']==[0.,-p['latent'],0.]and q['tref']==0 and q['inventory_known']==[[True,True]]*3
    assert q['t0']==t0 and q['t1']==t1 and q['solid']==[p['background_capacity']for p in case['material']]and q['heat']==soil['heat']
    assert q['face']==[[o['face'],*soil['face'][1:]],[0.]*(n+1),[0.]*(n+1)]and q['source_in'][0]==soil['source_in']and q['source_out'][0]==soil['source_out']and q['source_t'][0]==soil['source_T']
    assert q['source_in'][1]==q['source_out'][1]==[0.]*n and q['source_t'][2]==[contract['gas_model']['reservoir_temperature_C']]*n
    assert q['boundary_t'][0]==[o['surface_temperature'],soil['bottom_T']]and q['conduction'][0]==float(o['contact'])and q['conduction'][-1]==0
    assert q['conduction']==child['conductive_final']and q['heat_known']==[True]*n and q['conduction_known']==[True]*(n+1)
    for j in range(n-1):assert abs(EX(q['conduction'][j+1])-EX(properties['interior_conductance'][j])*dt*(EX(t1[j])-EX(t1[j+1])))<D('1e-12')
    for j,pp in enumerate(case['material']):
     for key,s in [('m0',b),('m1',a)]:
      c=s['soil']['cell'][j];liquid,ice,total,gas,_,_=parts(pp,d(c['theta']),d(c['temperature']));error=max(abs(EX(q[key][k][j])-dec(x))for k,x in enumerate([liquid,ice,gas]));assert error<=ML/16;maxima['phase']=max(maxima['phase'],error)
     mw0=b['soil']['cell'][j]['water'];mw1=a['soil']['cell'][j]['water'];water_delta=EX(q['face'][0][j])-EX(q['face'][0][j+1])+EX(soil['source_in'][j])-EX(soil['source_out'][j]);assert abs(EX(mw1)-EX(mw0)-water_delta)<=ML
     assert a['soil']['cell'][j]['theta']==mw1/(pp['rho']*pp['dz'])
     dg=EX(pp['rho_g'])*EX(pp['dz'])*(EX(b['soil']['cell'][j]['theta'])-EX(a['soil']['cell'][j]['theta']))
     assert abs(EX(q['source_in'][2][j])-max(dg,D(0)))<ML/1024 and abs(EX(q['source_out'][2][j])-max(-dg,D(0)))<ML/1024
     leaf,lv,lr=packet(base,name+'-soil-leaf-'+str(j+1));counts['actual_leaf_packets']+=1
     for key in ['m0','m1','source_in','source_out','source_t','source_t_known']:assert leaf[key]==[[q[key][k][j]]for k in range(3)]
     assert leaf['phase']==q['phase']and leaf['cp']==q['cp']and leaf['href']==q['href']and leaf['t0']==[t0[j]]and leaf['t1']==[t1[j]]and leaf['solid']==[pp['background_capacity']]
     for k in range(3):assert leaf['face'][k]==q['face'][k][j:j+2]
     assert leaf['conduction']==child['conductive_used'][2*j:2*j+2]
     if j>0:assert leaf['boundary_t'][0][0]==leaf['boundary_t'][2][0]==child['used_temperature'][j-1]
     if j<n-1:assert leaf['boundary_t'][0][1]==leaf['boundary_t'][2][1]==child['used_temperature'][j+1]
     mismatch=max(abs(EX(leaf['conduction'][k])-EX(q['conduction'][j+k]))for k in [0,1])
     mismatch=max(mismatch,*[abs(EX(lv['phase_energy_face'][3*k+a])-EX(v['phase_energy_face'][3*(j+k)+a]))for k in [0,1]for a in range(3)]);assert mismatch<=EL/64;maxima['interface']=max(maxima['interface'],mismatch)
     assert abs(a['soil']['cell'][j]['exterior'][0]-b['soil']['cell'][j]['exterior'][0]-EX(lv['net_energy'][0]))<D('1e-22')
    actual_before=soil_physical(case,b['soil']);actual_after=soil_physical(case,a['soil'])
    local=[actual_after[j][0]-actual_before[j][0]-D(ref['net_energy'][j])for j in range(n)];assert max(map(abs,local))<=EL;maxima['local_energy']=max(maxima['local_energy'],max(map(abs,local)))
    for j in range(n):
     for axis,key in [(1,'water_mass'),(2,'gas_mass')]:maxima[key]=max(maxima[key],abs(actual_after[j][axis]-physical_origins[j][axis]-a['soil']['cell'][j]['exterior'][axis]))
     missing=EX(q['m1'][2][j])*EX(p['gas_cp'])*EX(t1[j])-EX(q['m0'][2][j])*EX(p['gas_cp'])*EX(t0[j])-EX(p['gas_cp'])*(EX(q['source_in'][2][j])*EX(q['source_t'][2][j])-EX(q['source_out'][2][j])*EX(t1[j]));maxima['missing_gas_energy']=max(maxima['missing_gas_energy'],abs(missing))
    if not negative_oracles and n==2 and max(q['source_in'][2])*p['gas_cp']>float(EL):negative_oracles.append(counterexamples(q))
    atm,terms=atmospheric(properties,surface_forcing,dt,EX(o['surface_temperature']));assert abs(atm-o['atmosphere'])<D('1e-24')and all(abs(x-o[key])<D('1e-24')for x,key in zip(terms,['shortwave','longwave','emission','air']))
    assert abs(o['contact']-EX(properties['surface_conductance'])*dt*(EX(o['surface_temperature'])-EX(t1[0]))-o['contact_residual'])<D('1e-24')
    mixed,phase_max=surface_check(base,name,o,b,a,case,properties,soil,surface_forcing,dt,atm,step)
    for key,value in phase_max.items():maxima[key]=max(maxima[key],value)
    ext=true_exterior(case,properties,soil,surface_forcing,dt,EX(o['surface_temperature']),list(map(EX,t1)),mixed,q)
    for axis,key in enumerate(['exterior_increment','water_increment','gas_increment']):assert abs(ext[axis]-o[key])<D('1e-22')and abs(a['exterior'][axis]-b['exterior'][axis]-ext[axis])<D('1e-22')
    whole=physical_after[0]-physical_before[0]-ext[0];fixed=physical_after[0]-initial_physical[0]-a['exterior'][0];assert abs(whole)<=EL and abs(fixed)<=EL;maxima['global_energy']=max(maxima['global_energy'],abs(whole),abs(fixed))
    for axis,key in [(1,'water_mass'),(2,'gas_mass')]:
     error=abs(physical_after[axis]-initial_physical[axis]-a['exterior'][axis]);assert error<=ML;maxima[key]=max(maxima[key],error)
    assert o['interface_error']==max([abs(o[key])for key in ['contact_residual','atmosphere_residual','skin_residual','heat_rounding']]+[child['interface_error']])and o['interface_error']<=EL/64
    root=roots[step-1];te=max(abs(EX(t1[j])-D(root['soil_temperature_C'][j]))for j in range(n));se=abs(EX(o['surface_temperature'])-D(root['surface_temperature_used_C']));assert te<=D('1e-10')and se<=D('1e-10');maxima['soil_temperature']=max(maxima['soil_temperature'],te);maxima['surface_temperature']=max(maxima['surface_temperature'],se)
    rows.append(dict(mode=mode,step=step,kind='direct'if suffix else'retry',regime=root['regime'],maximum_local_energy_J_m2=str(max(map(abs,local))),physical_whole_incremental_energy_J_m2=str(whole),physical_whole_fixed_origin_energy_J_m2=str(fixed),full_native_sha256=H(after_raw)))
   previous=a
  assert(base/'final.bin').read_bytes()==(base/'step-5-committed.bin').read_bytes()
 for step in [3,4,5]:
  for p in (folder/'hot').glob('step-'+str(step)+'-*'):assert(folder/'cold'/p.name).read_bytes()==p.read_bytes()
 assert counts['accepted_intervals']==8 and counts['actual_leaf_packets']==16*n and counts['winning_child_records']==16 and counts['native_refusals']==32 and counts['stale_source_assertions_with_actual_afterimages']==8
 assert (n!=2 or len(negative_oracles)==1)and maxima['missing_gas_energy']>EL
 return dict(cells=n,optimization=build['optimization'],actual_binary_source=build['actual_source'],maximum={k:str(v)for k,v in maxima.items()},counts=counts,contexts=rows,independent_counterexamples=negative_oracles,full_native_bytes=8*(52+9*n),full_own_cold_words_and_output_members_exact=True,private_PW31_request_explicitly_reconstructed_from_actual_public_inputs_outputs=True,unarchived_private_intermediate_root_evaluations_not_claimed=True,whole_SWAP_energy_qualified=False)

def main(o0,o2,output):
 assert not git('status','--porcelain');reader=git('rev-parse','HEAD').decode().strip();contract=json.loads(git('show',SCI+':integration/nomacro-science63/CONTRACT.json'));reports=[]
 with localcontext()as context:
  context.prec=100;roots={case['cells']:ideal_sequence(contract,case)for case in contract['cases']}
  for directory in [o0,o2]:
   build,producer=validate_build(directory);reports.extend(variant(directory,contract,case,roots[case['cells']],build,producer)for case in contract['cases'])
 counts={key:sum(r['counts'][key]for r in reports)for key in reports[0]['counts']};assert counts['accepted_intervals']==64 and counts['actual_leaf_packets']==1312
 result=dict(status='INDEPENDENT_LOCAL_O0_O2_COMPLETE_SURFACE_ATMOSPHERE_WATER_ICE_GAS_ENERGY_AND_ATOMIC_OWN_STATE_PASS',actual_reader_source=reader,actual_binary_source=SCI,cases=reports,actual_counts=counts,bounded_local_O0_O2_qualified=True,native_four_qualified=False,canonical_admitted=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',original_B1_heat_defect_established=False,universal_private_water_crop_rollback_qualified=False,compiler_executions=0,model_executions=0,old_closed_owner_executed=False,old_owner_HEAD_projected=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items()if k!='cases'},indent=2));return result
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--O0',type=Path,required=True);parser.add_argument('--O2',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();main(args.O0,args.O2,args.output)
