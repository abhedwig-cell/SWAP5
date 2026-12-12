"""New original native59 reader: independent physical assertions literal from local.
Explicit compiler/source I/O and archive path changes only, no old owner rebinding.
"""
import json
from decimal import Decimal as D
from pathlib import Path
from tests.nomacro_science59.read import H,EX,ML,EL,state,phase,stock,external,caloric,ideal_roots,git,ROOT
from tests.nomacro_science57.packet import packet_from_bytes
from tests.nomacro_energy13.run import parse
SCI='fcfe49d63061ee31a3a0c46e6dca7b7b12cdb30b'
COMPILERS={'863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'}
REQUIRED={'src/process/'+name for name in ('mod_phase_energy13.f90','mod_soil_phase_inventory_binding56.f90','mod_closed_soil_freezing57.f90','mod_open_soil_energy58.f90','mod_coupled_soil_energy59.f90')}
def validate_native_sources(directory,build):
 seen=set()
 for path,pin in build['source_sha256'].items():
  normalized=path.replace('\\','/');name=normalized.rsplit('/',1)[-1];raw=(directory/'source'/name).read_bytes();assert H(raw)==pin
  if name=='driver59.f90':assert (directory/'driver59.f90').read_bytes()==raw
  else:
   candidates=[p for p in REQUIRED if normalized.endswith('/'+p)];assert len(candidates)==1,(normalized,candidates)
   rel=candidates[0];b=directory.rootzip.read('SOURCE_SNAPSHOT/'+rel);assert pin in(H(b),H(b.replace(b'\n',b'\r\n')));seen.add(rel)
 assert seen==REQUIRED
 b=directory.rootzip.read('SOURCE_SNAPSHOT/tests/nomacro_science59/driver59.py');assert build['driver_generator_sha256']in(H(b),H(b.replace(b'\n',b'\r\n')))
 b=directory.rootzip.read('SOURCE_SNAPSHOT/integration/nomacro-science59/CONTRACT.json');assert build['contract_sha256']==H(b.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n'))

def read_native_variant(directory,contract,roots):
 build=json.loads((directory/'BUILD.json').read_bytes());producer=json.loads((directory/'RESULT.json').read_bytes());binding=json.loads((directory/'BINDING.json').read_bytes());forcing=json.loads((directory/'FORCING.json').read_bytes())
 assert build['actual_source']==producer['actual_source']==SCI and build['exit_code']==0
 assert build['compiler_sha256']in COMPILERS
 assert producer['original_model_periods']==producer['excluded_pair_actual_selections']==0 and not producer['implementation_qualified']and not producer['whole_SWAP_energy_qualified']
 assert H((directory/'coupled-soil59.exe').read_bytes())==producer['executable_sha256']
 validate_native_sources(directory,build)
 assert (directory/'driver59.f90').read_bytes()==(directory/'source/driver59.f90').read_bytes()
 payload={k:v for k,v in binding.items()if k not in('context','child_contexts')};identity=H(json.dumps(payload,sort_keys=True,separators=(',',':')).encode());assert identity==binding['context']==producer['context']
 p=binding['material'];init=binding['initial'];assert p==contract['material']and init==contract['manufactured_initial']and forcing['forcing']==contract['forcing']and forcing['times']==contract['times']and forcing['conduction_boundary']==[0.,0.]
 cb=git('show',SCI+':integration/nomacro-science59/CONTRACT.json');assert binding['contract_sha256']in(H(cb),H(cb.replace(b'\n',b'\r\n')))
 assert binding['conductance']==contract['known_interface_conductance_W_m2_K']and binding['seconds_per_time_unit']==contract['time_unit_seconds']and binding['liquid_only_known']
 for j,cid in enumerate(binding['child_contexts']):
  v=dict(parent=identity,cell=j+1,material=p,initial=dict(temperature_C=init['temperature_C'][j],total_water_kg_m2=init['total_water_kg_m2'][j],time=init['time']))
  assert H(json.dumps(v,sort_keys=True,separators=(',',':')).encode())==cid
 assert (directory/'cold/initial.bin').read_bytes()==(directory/'hot/checkpoint.bin').read_bytes()==(directory/'hot/step-2-committed.bin').read_bytes()
 maximum={k:D(0)for k in('phase','mass','local_energy','global_energy','global_mass','temperature','interface','stock_query_energy','stock_query_mass')};rows=[];actual_child_calls=0
 for mode in ('hot','cold'):
  folder=directory/mode;initial_raw=(folder/'initial.bin').read_bytes();previous=state(initial_raw)
  assert (folder/'after-readonly-controls.bin').read_bytes()==initial_raw
  grid=(folder/'query-stock-grid.txt').read_text().splitlines();assert len(grid)==16
  for row in grid:
   v=row.split();cell,index,status=map(int,v[:3]);mass,t,l,i=map(float,v[3:7]);total,u=map(D,v[7:]);assert status==0 and 1<=cell<=2 and 1<=index<=8
   want=phase(p,EX(mass),EX(t));pe=max(abs(EX(l)-want[0]),abs(EX(i)-want[1]),abs(total-want[2]));ue=abs(u-stock(p,EX(mass),EX(t)))
   assert pe<=ML and ue<=EL;maximum['stock_query_mass']=max(maximum['stock_query_mass'],pe);maximum['stock_query_energy']=max(maximum['stock_query_energy'],ue)
  witness=[v.split()for v in(folder/'witness.txt').read_text().splitlines()];groups={}
  for row in witness:groups.setdefault(row[0],[]).append(row)
  assert set(groups)=={'FACTORY_REFUSAL59','STOCK_QUERY_REFUSAL59','STATE59','RAW_PARENT_REFUSAL59','REFUSAL59','NATIVE_REFUSAL59','EXTERIOR_QUERY_REFUSAL59'}
  for tag,n in [('FACTORY_REFUSAL59',12),('STOCK_QUERY_REFUSAL59',6),('NATIVE_REFUSAL59',17),('EXTERIOR_QUERY_REFUSAL59',5)]:
   rr=groups[tag];assert [int(v[1])for v in rr]==list(range(1,n+1))and all(int(v[2])!=0 for v in rr)
  refused=groups['REFUSAL59'];assert [int(v[1])for v in refused]==list(range(1,19))
  before_three=(folder/'step-3-before.bin').read_bytes()
  for row,rawrow in zip(refused,groups['RAW_PARENT_REFUSAL59']):
   j,status,iterations,calls,c1,c2,parent,zero=map(int,row[1:9]);assert status!=0 and zero==0 and row[9:11]==['F','F']
   assert list(map(int,rawrow[1:8]))==[j,status,iterations,calls,c1,c2,parent];actual_child_calls+=calls
   if j==12:assert(status,iterations,calls,c1,c2)==(5904,1,2,0,5803)
   if j==13:assert(status,iterations,calls,c1,c2)==(5905,1,2,0,0)and D(row[11])>EL/64
   assert (folder/f'refusal-{j}-after.bin').read_bytes()==before_three
   v=parse(folder/f'refusal-{j}-parent.txt');assert not v['evaluated']and not v['admissible']and not v['whole_swap']and not v['phase_equilibrium']
  for j in range(1,18):
   assert (folder/f'native-refusal-{j}-after.bin').read_bytes()==before_three
   assert (folder/f'native-refusal-{j}-attempt.bin').read_bytes()!=before_three
  ids=list(range(1 if mode=='hot'else 3,6));assert len(groups['STATE59'])==len(ids)
  for step,sline in zip(ids,groups['STATE59']):
   f=forcing['forcing'][step-1];before=(folder/f'step-{step}-before.bin').read_bytes();candidate=(folder/f'step-{step}-candidate.bin').read_bytes();a=state(candidate);b=state(before)
   assert b==previous and before==(folder/f'step-{step}-after-trial.bin').read_bytes()
   assert candidate==(folder/f'step-{step}-direct.bin').read_bytes()==(folder/f'step-{step}-committed.bin').read_bytes()
   assert a['context']==b['context']==identity and a['generation']==step+1==b['generation']+1 and a['time']==forcing['times'][step-1]and a['time']>b['time']
   assert candidate[88:120]==before[88:120]and [c['context']for c in a['children']]==binding['child_contexts']
   t0=[c['temperature']for c in b['children']];t1=[c['temperature']for c in a['children']];m0=[c['mass']for c in b['children']];m1=[c['mass']for c in a['children']]
   assert int(sline[1])==a['generation']and list(map(float,sline[2:7]))==[a['time'],*t1,*m1]
   assert all(abs(D(sline[k])-a[key])<D('1e-27')for k,key in enumerate(('origin','mass_origin','exterior','water'),7))
   q=packet_from_bytes((folder/f'step-{step}-request.txt').read_bytes());v=parse(folder/f'step-{step}-ledger.txt');ref=caloric(q,v)
   assert (folder/f'step-{step}-direct-request.txt').read_bytes()==(folder/f'step-{step}-request.txt').read_bytes()and (folder/f'step-{step}-direct-ledger.txt').read_bytes()==(folder/f'step-{step}-ledger.txt').read_bytes()
   assert q['phase']==[1,3]and q['cp']==[p['water_cp'],p['ice_cp']]and q['href']==[0.,-p['latent']]and q['tref']==0 and q['tmin']==p['tmin']and q['tmax']==p['tmax']and q['solid']==[p['background_capacity']]*2
   assert q['properties_available']and q['solid_role']==q['conduction_role']==1
   assert q['t0']==t0 and q['t1']==t1 and q['heat']==f['heat']and q['face']==[f['face'],[0.,0.,0.]]and q['source_in']==[f['source_in'],[0.,0.]]and q['source_out']==[f['source_out'],[0.,0.]]
   assert q['source_t']==[f['source_T'],[0.,0.]]and q['boundary_t']==[[f['top_T'],f['bottom_T']],[0.,0.]]and q['source_t_known']==q['boundary_t_known']==[[True,True],[False,False]]
   for key in ('inventory_known','transfer_known','solid_known','conduction_known','heat_known'):
    def flat(v):
     for x in v:
      if isinstance(x,list):yield from flat(x)
      else:yield x
    assert all(flat(q[key]))
   for key,masses,temps in [('m0',m0,t0),('m1',m1,t1)]:
    for j in range(2):
     want=phase(p,EX(masses[j]),EX(temps[j]));pe=max(abs(EX(q[key][k][j])-want[k])for k in range(2));assert pe<=ML;maximum['phase']=max(maximum['phase'],pe)
   for j in range(2):
    di=q['m1'][1][j]-q['m0'][1][j];assert [[q['transfer'][k][l][j]for l in range(2)]for k in range(2)]==[[0.,max(di,0.)],[max(-di,0.),0.]]
   coupling=(folder/f'step-{step}-coupling.txt').read_text().splitlines();iterations,calls,c1,c2,parent=map(int,coupling[0].split());used=list(map(float,coupling[1].split()));interface,er,mr,increment=map(D,coupling[2].split())
   assert iterations>1 and calls==2*iterations and c1==c2==parent==0;actual_child_calls+=2*calls
   dt=(EX(a['time'])-EX(b['time']))*EX(binding['seconds_per_time_unit']);conductive=EX(binding['conductance'])*dt*(EX(t1[0])-EX(t1[1]))
   assert q['conduction']==[0.,float(conductive),0.]and used[3]==float(conductive)
   child_faces=[]
   for j in range(2):
    raw=(folder/f'step-{step}-child-{j+1}-candidate.bin').read_bytes();assert raw==candidate[152+176*j:328+176*j]
    cq=packet_from_bytes((folder/f'step-{step}-child-{j+1}-request.txt').read_bytes());cv=parse(folder/f'step-{step}-child-{j+1}-ledger.txt');caloric(cq,cv)
    assert cq['t0']==[t0[j]]and cq['t1']==[t1[j]]and cq['m0']==[[q['m0'][k][j]]for k in range(2)]and cq['m1']==[[q['m1'][k][j]]for k in range(2)]
    assert cq['face']==[f['face'][j:j+2],[0.,0.]]and cq['source_in']==[[f['source_in'][j]],[0.]]and cq['source_out']==[[f['source_out'][j]],[0.]]and cq['conduction']==[0.,0.]
    assert cq['heat']==[float(EX(f['heat'][j])+(-EX(used[2])if j==0 else EX(used[2])))]
    assert cq['boundary_t'][0]==([f['top_T'],used[1]]if j==0 else[used[0],f['bottom_T']])
    child_faces.append(cv['phase_energy_face'][2 if j==0 else 0])
    assert abs(EX(cv['u1'][0])-a['children'][j]['origin']-a['children'][j]['exterior'])<=EL
   want_interface=max(abs(EX(used[2])-EX(used[3])),*[abs(EX(x)-EX(v['phase_energy_face'][2]))for x in child_faces])
   assert abs(interface-want_interface)<D('1e-27')and interface<=EL/64;maximum['interface']=max(maximum['interface'],interface)
   netM=sum(EX(f['face'][j])-EX(f['face'][j+1])+EX(f['source_in'][j])-EX(f['source_out'][j])for j in range(2));ext=external(p,f,list(map(EX,t1)))
   assert a['water']==b['water']+netM and abs(increment-ext)<D('1e-25')and abs(a['exterior']-b['exterior']-ext)<D('1e-25')
   assert abs(er-(sum(EX(x)for x in v['u1'])-a['origin']-a['exterior']))<D('1e-25')and abs(er)<=EL
   assert abs(mr-(sum(EX(q['m1'][k][j])for k in range(2)for j in range(2))-a['mass_origin']-a['water']))<D('1e-25')and abs(mr)<=ML
   cumulative=D(0);cumulativeM=D(0)
   for k in range(1,step+1):
    end=state((directory/'hot'/f'step-{k}-committed.bin').read_bytes());ff=forcing['forcing'][k-1];cumulative+=external(p,ff,[EX(c['temperature'])for c in end['children']]);cumulativeM+=EX(ff['face'][0])-EX(ff['face'][2])+sum(map(EX,ff['source_in']))-sum(map(EX,ff['source_out']))
   ge=sum(stock(p,EX(m1[j]),EX(t1[j]))-stock(p,EX(init['total_water_kg_m2'][j]),EX(init['temperature_C'][j]))for j in range(2))-cumulative
   gm=sum(phase(p,EX(m1[j]),EX(t1[j]))[2]-phase(p,EX(init['total_water_kg_m2'][j]),EX(init['temperature_C'][j]))[2]for j in range(2))-cumulativeM
   te=max(abs(EX(t1[j])-roots[step-1][j])for j in range(2));assert abs(ge)<=EL and abs(gm)<=ML and te<=D('1e-10')
   mass_error=max(abs(D(x))for x in ref['mass_residual']);energy_error=max(abs(D(x))for x in ref['energy_residual'])
   for key,val in [('mass',mass_error),('local_energy',energy_error),('global_energy',abs(ge)),('global_mass',abs(gm)),('temperature',te)]:maximum[key]=max(maximum[key],val)
   rows.append(dict(mode=mode,index=step,temperature_C=t1,ice_kg_m2=q['m1'][1],interface_iterations=iterations,actual_child_trial_calls_per_parent=calls,interior_conduction_J_m2=used[3],interior_advective_energy_J_m2=v['phase_energy_face'][2],interface_mismatch_J_m2=str(interface),local_energy_residual_J_m2=str(energy_error),independent_physical_global_energy_residual_J_m2=str(ge),independent_simultaneous_root_error_C=str(te)))
   previous=a
  assert (folder/'final.bin').read_bytes()==(folder/'step-5-committed.bin').read_bytes()
 for step in (3,4,5):
  for suffix in ('before.bin','after-trial.bin','direct.bin','candidate.bin','committed.bin','request.txt','ledger.txt','water.txt','coupling.txt'):
   assert(directory/'hot'/f'step-{step}-{suffix}').read_bytes()==(directory/'cold'/f'step-{step}-{suffix}').read_bytes()
 assert any(row['interior_conduction_J_m2']>0 for row in rows)and any(row['interior_conduction_J_m2']<0 for row in rows)and any(row['interior_advective_energy_J_m2']>0 for row in rows)and any(row['interior_advective_energy_J_m2']<0 for row in rows)
 assert all(any(row['ice_kg_m2'][j]>0 for row in rows)and any(row['ice_kg_m2'][j]==0 for row in rows)for j in range(2))
 return dict(optimization=build['optimization'],actual_binary_source=SCI,maximum={k:str(v)for k,v in maximum.items()},contexts=rows,actual_child_trial_calls=actual_child_calls,atomic_rollback_direct_retry_and_full_native_cold_exact=True,all_complete_parent_and_actual_child_caloric_packets_independently_read=True,whole_SWAP_energy_qualified=False)
