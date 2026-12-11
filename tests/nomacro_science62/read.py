"""Fresh actual three-species packets, true exterior, roots and complete native state.

No producer, compiler, original model period or closed source/science owner runs.
"""
import argparse,copy,hashlib,io,json,struct,subprocess,sys,zipfile
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science58.read import quad
from tests.nomacro_science60.read import caloric
from tests.nomacro_science57.packet import packet_from_bytes
from tests.nomacro_energy13.run import parse
from tests.nomacro_energy13.oracle import observe as caloric_oracle
from tests.nomacro_science62.physics import ideal_sequence,stock,parts,packets,d
SCI='b47b40df06ebe6fbaf5a038fc16c7c24904747c2';H=lambda b:hashlib.sha256(b).hexdigest();EX=D.from_float;EL=D('1e-5');ML=D('1e-12')
def dec(x):return D(str(x))
def state(raw):
 magic,version,n,generation=struct.unpack_from('<qqqq',raw);assert magic==0x5335504745303632 and version==1 and 1<=n<=256 and len(raw)==8*(25+9*n)
 identity=raw[40:104].decode();assert len(identity)==64 and all(x in '0123456789abcdef'for x in identity)
 cells=[]
 for j in range(n):
  at=200+72*j;t,mass,theta=struct.unpack_from('<ddd',raw,at);cells.append(dict(temperature=t,water=mass,theta=theta,exterior=[quad(raw[at+24+16*k:at+40+16*k])for k in range(3)]))
 return dict(cells=n,generation=generation,time=struct.unpack_from('<d',raw,32)[0],context=identity,origins=[quad(raw[104+16*k:120+16*k])for k in range(3)],exterior=[quad(raw[152+16*k:168+16*k])for k in range(3)],cell=cells)
def observation(path):
 rows=path.read_text().splitlines();assert len(rows)==11 and rows[0].strip()=='PG62_ACTUAL_TRIAL_V1';h=rows[1].split();assert len(h)==5
 result=dict(status=int(h[0]),available=h[1]=='T',iterations=int(h[2]),attempts=int(h[3]),evaluations=int(h[4]))
 for k,row in [('cell_status',rows[2]),('root_calls',rows[3])]:
  v=list(map(int,row.split()));assert v[0]==len(v)-1;result[k]=v[1:]
 values=list(map(D,rows[4].split()));assert len(values)==5;result.update(interface_error=values[0],residuals=values[1:4],exterior=values[4])
 for k,i in [('used_temperature',5),('conductive_used',7),('conductive_final',9)]:
  v=list(map(float,rows[i+1].split()));assert int(rows[i])==len(v);result[k]=v
 assert sum(result['root_calls'])==result['evaluations'];return result
def packet(folder,stem):
 q=packet_from_bytes((folder/(stem+'-request.txt')).read_bytes());v=parse(folder/(stem+'-ledger.txt'));ref=caloric(q,v);return q,v,ref
def exterior(q):
 value=EX(q['conduction'][0])-EX(q['conduction'][-1])+sum(map(EX,q['heat']),D(0))
 for i,cp in enumerate(q['cp']):
  h=lambda t:EX(q['href'][i])+EX(cp)*(EX(t)-EX(q['tref']))
  value+=EX(q['face'][i][0])*h(q['boundary_t'][i][0]if q['face'][i][0]>0 else q['t1'][0])-EX(q['face'][i][-1])*h(q['t1'][-1]if q['face'][i][-1]>0 else q['boundary_t'][i][1])
  value+=sum((EX(si)*h(t)-EX(so)*h(out)for si,so,t,out in zip(q['source_in'][i],q['source_out'][i],q['source_t'][i],q['t1'])),D(0))
 return value
def counterexamples(q):
 assert q['phase']==[1,3,4]and len(q['t0'])==2
 bad=copy.deepcopy(q);bad['conduction'][1]+=1.;opposite=caloric_oracle(bad)
 assert max(abs(D(x))for x in opposite['energy_residual'])>EL and abs(D(opposite['columns'][2]))<=EL
 bad=copy.deepcopy(q)
 for key in ['phase','cp','href','m0','m1','face','source_in','source_out','source_t','inventory_known','source_t_known','boundary_t','boundary_t_known']:bad[key]=bad[key][:2]
 bad['transfer']=[[v[:2]for v in row[:2]]for row in bad['transfer'][:2]]
 # Transfer has phase,phase,node shape: retain every node for the water pair.
 bad['transfer']=[[q['transfer'][a][b][:]for b in range(2)]for a in range(2)]
 omitted=caloric_oracle(bad);missing=max(abs(D(x))for x in omitted['energy_residual']);assert missing>EL
 bad=copy.deepcopy(q);assert bad['source_in'][2][0]>0;bad['source_t'][2][0]+=1.;wrong_donor=caloric_oracle(bad);assert max(abs(D(x))for x in wrong_donor['energy_residual'])>EL
 return dict(equal_opposite_local_energy_errors_with_unchanged_column_sum_refused=True,gas_inventory_and_ports_omission_refused=True,maximum_gas_omission_local_error_J_m2=str(missing),one_K_wrong_actual_gas_donor_refused=True,role='Fresh independent actual-packet counterexamples; no producer or model replay')
def physical(case,s):
 rows=[stock(p,d(c['theta']),d(c['temperature']))for p,c in zip(case['material'],s['cell'])]
 return [[dec(r[0]),dec(r[5]),dec(r[4])]for r in rows]
def validate_state(case,s,identity,origins,physical_origins):
 assert s['context']==identity and s['cells']==case['cells'];n=case['cells'];assert s['generation']>=0
 assert s['origins']==[sum((v[a]for v in origins),D(0))for a in range(3)]
 amounts=physical(case,s)
 for j,c in enumerate(s['cell']):
  assert abs(amounts[j][1]-EX(c['water']))<=ML
  for a,limit in enumerate([EL,ML,ML]):assert abs(amounts[j][a]-physical_origins[j][a]-c['exterior'][a])<=limit
 if s['generation']==0:
  assert s['time']==case['initial']['time']and all(c['exterior']==[0,0,0]for c in s['cell'])and s['exterior']==[0,0,0]
  assert [c['temperature']for c in s['cell']]==case['initial']['temperature']and [c['water']for c in s['cell']]==case['initial']['water']and [c['theta']for c in s['cell']]==case['initial']['theta']
 else:assert s['time']>case['initial']['time']
 for a,limit in enumerate([EL,ML,ML]):assert abs(sum((v[a]for v in amounts),D(0))-sum((v[a]for v in physical_origins),D(0))-s['exterior'][a])<=limit
 return amounts
def verify_variant(directory,fixture):
 build=json.loads((directory/'BUILD.json').read_bytes());result=json.loads((directory/'RESULT.json').read_bytes());assert build['actual_source']==result['actual_source']==SCI and all(v['returncode']==0 for v in build['invocations']);assert H((directory/'profile-gas62.exe').read_bytes())==result['executable_sha256']
 assert build['compiler_sha256']==result['compiler_sha256']=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
 assert result['actual_original_periods_reexecuted']==result['excluded_pair_actual_selections']==0 and not result['qualified']and not result['whole_SWAP_energy_qualified']
 git=lambda *a:subprocess.check_output(['git',*a],cwd=ROOT)
 for name,pin in build['source_sha256'].items():
  b=(directory/'source'/Path(name).name).read_bytes();assert H(b)==pin and b.replace(b'\r\n',b'\n')==git('show',SCI+':'+name)
 for name,pin in {**build['produced_objects'],**build['produced_interfaces']}.items():assert H((directory/name).read_bytes())==pin
 maxima={k:D(0)for k in ['local_energy','global_energy','water_mass','gas_mass','phase','temperature','interface','missing_gas_energy']};counts=dict(accepted_intervals=0,actual_leaf_packets=0,parent_observations=0,root_helper_evaluations=0,real_trial_refusals=0,native_refusals=0,stale_refusals=0);witness=[];negative_oracles=[]
 for case in fixture['cases']:
  n=case['cells'];base=directory/('N'+str(n));bnd=json.loads((base/'BINDING.json').read_bytes());assert bnd['case']==case;identity=H(json.dumps(dict(contract=bnd['contract_sha256'],case=case),sort_keys=True,separators=(',',':'),allow_nan=False).encode());assert identity==bnd['context']==bnd.get('context')
  assert bnd['contract_sha256']==build['contract_canonical_sha256'];initial=state((base/'hot/initial.bin').read_bytes());roots=ideal_sequence(case);firstq,firstv,_=packet(base/'hot','step-1-direct');origins=[[EX(firstv['u0'][j]),sum(EX(firstq['m0'][a][j])for a in [0,1]),EX(firstq['m0'][2][j])]for j in range(n)];physical_origins=physical(case,initial);validate_state(case,initial,identity,origins,physical_origins)
  assert (base/'hot/final.bin').read_bytes()==(base/'cold/final.bin').read_bytes()and (base/'cold/after-initial-controls.bin').read_bytes()==(base/'hot/checkpoint.bin').read_bytes()
  assert (base/'hot/after-initial-controls.bin').read_bytes()==(base/'hot/initial.bin').read_bytes()==(base/'cold/initial.bin').read_bytes()
  for mode in ['hot','cold']:
   folder=base/mode;controls=[line.split()for line in (folder/'controls.txt').read_text().splitlines()]
   for row in controls:
    if row[0]=='REAL_TRIAL_REFUSAL':
     step,which,status=map(int,row[1:4]);assert status=={1:6205,2:6205,3:6207,4:6204,5:6209,6:6206,7:6205,8:6205,9:6205,10:6205}[which];stem=f'step-{step}-negative-{which}';o=observation(folder/(stem+'-observation.txt'));assert not o['available']and o['status']==status
     assert (folder/(stem+'-after.bin')).read_bytes()==(folder/f'step-{step}-before.bin').read_bytes()and (folder/(stem+'-rejected-candidate.bin')).read_bytes()==b'';assert not list(folder.glob(stem+'*-request.txt'))and not list(folder.glob(stem+'*-ledger.txt'))
     if which in [3,4]:assert o['cell_status'][:-1]==[0]*(n-1)and o['cell_status'][-1]==status
     counts['real_trial_refusals']+=1
    elif row[0]=='NATIVE_REFUSAL':
     step,which,status=map(int,row[1:]);assert status==6211;stem=f'step-{step}-native-{which}';bad=(folder/(stem+'-input.bin')).read_bytes();reference=(folder/f'step-{step}-direct.bin').read_bytes();assert bad!=reference
     try:validate_state(case,state(bad),identity,origins,physical_origins)
     except (AssertionError,ValueError,UnicodeDecodeError,struct.error):pass
     else:raise AssertionError(('Independent native guard accepted actual bad frame',n,step,which))
     assert (folder/(stem+'-after.bin')).read_bytes()==(folder/f'step-{step}-before.bin').read_bytes();counts['native_refusals']+=1
    elif row[0]=='STALE_COMMIT_REFUSED':
     step,status=map(int,row[1:]);assert status==6203 and (folder/f'step-{step}-stale-after.bin').read_bytes()==(folder/f'step-{step}-committed.bin').read_bytes();counts['stale_refusals']+=1
    elif row[0]=='CONSTRUCTOR_REFUSAL':assert int(row[2])!=0 and int(row[3])!=0
    elif row[0]=='UNKNOWN_SATURATED_REFERENCE_REFUSED':assert n==34 and int(row[1])!=0
    else:assert row[0]=='NOT_SELECTED_NO_ACTIVE_CHANNEL_OR_NO_INTERNAL_INTERFACE'
   for path in folder.glob('*-observation.txt'):
    o=observation(path);counts['parent_observations']+=1;counts['root_helper_evaluations']+=o['evaluations']
   for step in ([1,2]if mode=='hot'else[2]):
    f=case['forcing'][step-1];before_raw=(folder/f'step-{step}-before.bin').read_bytes();after_raw=(folder/f'step-{step}-committed.bin').read_bytes();before=state(before_raw);after=state(after_raw);validate_state(case,before,identity,origins,physical_origins);amounts=validate_state(case,after,identity,origins,physical_origins)
    assert after['generation']==step and after['time']==f['time']and [c['water']for c in after['cell']]==f['water1']and [c['theta']for c in after['cell']]==f['theta1'];assert [c['water']for c in before['cell']]==f['water0']and [c['theta']for c in before['cell']]==f['theta0']
    assert after_raw==(folder/f'step-{step}-direct.bin').read_bytes()==(folder/f'step-{step}-candidate.bin').read_bytes()==(folder/f'step-{step}-imported.bin').read_bytes();counts['accepted_intervals']+=1
    for kind in ['direct','retry']:
     stem=f'step-{step}-{kind}';o=observation(folder/(stem+'-observation.txt'));assert o['available']and o['status']==0 and o['cell_status']==[0]*n and o['attempts']==n*o['iterations'];assert len(o['used_temperature'])==n and len(o['conductive_used'])==2*n and len(o['conductive_final'])==n+1
     q,v,ref=packet(folder,stem);assert q['phase']==[1,3,4]and q['t0']==[c['temperature']for c in before['cell']]and q['t1']==[c['temperature']for c in after['cell']]
     if n==2 and mode=='hot'and step==1 and kind=='direct':negative_oracles.append(counterexamples(q))
     assert q['face'][0]==f['water_face']and q['face'][2]==f['gas_face']and q['conduction']==o['conductive_final']and q['heat']==f['heat'];assert q['solid']==[p['background_capacity']for p in case['material']]
     actual_t=list(map(d,q['t1']));net,external,adv,src,cond=packets(case,f,actual_t);actual_packet_exterior=exterior(q);assert abs(after['exterior'][0]-before['exterior'][0]-actual_packet_exterior)<D('1e-22')
     for a,(species,ix)in enumerate([('water',0),('gas',2)],1):
      assert q['source_in'][ix]==f[species+'_in']and q['source_out'][ix]==f[species+'_out']and q['source_t'][ix]==f[species+'_source_T']and q['source_t_known'][ix]==f[species+'_source_known']and q['boundary_t'][ix]==f[species+'_boundary_T']and q['boundary_t_known'][ix]==f[species+'_boundary_known']
      delta=EX(f[species+'_face'][0])-EX(f[species+'_face'][-1])+sum(map(EX,f[species+'_in']),D(0))-sum(map(EX,f[species+'_out']),D(0));assert abs(after['exterior'][a]-before['exterior'][a]-delta)<D('1e-25')
     physical_before=physical(case,before);physical_local=[];observed_interface=D(0)
     for j,p in enumerate(case['material']):
      assert q['cp']==[p['water_cp'],p['ice_cp'],p['gas_cp']]and q['href']==[0.,-p['latent'],0.]
      for endpoint,s,mm in [('m0',before,f['theta0']),('m1',after,f['theta1'])]:
       l,ice,total,gas,_,_=parts(p,d(mm[j]),d(s['cell'][j]['temperature']))
       error=max(abs(EX(q[endpoint][a][j])-dec(x))for a,x in enumerate([l,ice,gas]));maxima['phase']=max(maxima['phase'],error);assert error<=ML/16
      leaf,lv,lref=packet(folder,stem+f'-leaf-{j+1}');counts['actual_leaf_packets']+=1
      for key in ['m0','m1','source_in','source_out','source_t','source_t_known']:
       assert leaf[key]==[[q[key][a][j]]for a in range(3)],(key,j)
      assert leaf['t0']==[q['t0'][j]]and leaf['t1']==[q['t1'][j]]and leaf['solid']==[q['solid'][j]]
      for a in range(3):assert leaf['face'][a]==q['face'][a][j:j+2]
      if j>0:assert leaf['boundary_t'][0][0]==leaf['boundary_t'][2][0]==o['used_temperature'][j-1]
      if j<n-1:assert leaf['boundary_t'][0][1]==leaf['boundary_t'][2][1]==o['used_temperature'][j+1]
      err=max(abs(EX(leaf['conduction'][a])-EX(q['conduction'][j+a]))for a in range(2))
      # Actual Fortran field flattening is phase-fast for every shared face.
      err=max(err,*[abs(EX(lv['phase_energy_face'][3*k+a])-EX(v['phase_energy_face'][3*(j+k)+a]))for k in [0,1]for a in range(3)]);observed_interface=max(observed_interface,err);maxima['interface']=max(maxima['interface'],err);assert err<=EL/64
      assert abs(after['cell'][j]['exterior'][0]-before['cell'][j]['exterior'][0]-EX(lv['net_energy'][0]))<D('1e-22')
      for a,species in enumerate(['water','gas'],1):
       delta=EX(f[species+'_face'][j])-EX(f[species+'_face'][j+1])+EX(f[species+'_in'][j])-EX(f[species+'_out'][j]);assert abs(after['cell'][j]['exterior'][a]-before['cell'][j]['exterior'][a]-delta)<D('1e-25')
      physical_local.append(amounts[j][0]-physical_before[j][0]-dec(net[j]));assert abs(physical_local[-1])<=EL
      maxima['local_energy']=max(maxima['local_energy'],abs(physical_local[-1]),abs(amounts[j][0]-physical_origins[j][0]-after['cell'][j]['exterior'][0]));te=abs(EX(q['t1'][j])-D(roots['rows'][step-1]['temperature_C'][j]));maxima['temperature']=max(maxima['temperature'],te);assert te<=D('1e-10')
      for a,name in [(1,'water_mass'),(2,'gas_mass')]:maxima[name]=max(maxima[name],abs(amounts[j][a]-physical_origins[j][a]-after['cell'][j]['exterior'][a]))
      gas_before=EX(q['m0'][2][j])*EX(q['cp'][2])*EX(q['t0'][j]);gas_after=EX(q['m1'][2][j])*EX(q['cp'][2])*EX(q['t1'][j]);gasnet=dec(adv['gas'][j]-adv['gas'][j+1]+src['gas'][j]);maxima['missing_gas_energy']=max(maxima['missing_gas_energy'],abs(gas_after-gas_before-gasnet))
     assert abs(observed_interface-o['interface_error'])<D('1e-24')
     global_residual=sum((v[0]for v in amounts),D(0))-sum((v[0]for v in physical_before),D(0))-dec(external);assert abs(global_residual)<=EL;maxima['global_energy']=max(maxima['global_energy'],abs(global_residual),abs(sum((v[0]for v in amounts),D(0))-sum((v[0]for v in physical_origins),D(0))-after['exterior'][0]))
     witness.append(dict(cells=n,mode=mode,step=step,kind=kind,maximum_local_energy_J_m2=str(max(map(abs,physical_local))),true_whole_energy_J_m2=str(global_residual),maximum_temperature_error_C=str(maxima['temperature']),full_native_sha256=H(after_raw)))
 assert counts['accepted_intervals']==result['accepted_profile_intervals']==9 and counts['actual_leaf_packets']==result['actual_direct_retry_leaf_packets']==222 and counts['parent_observations']==result['actual_parent_observation_files']==72
 assert maxima['missing_gas_energy']>EL and len(negative_oracles)==1
 return dict(optimization=build['optimization'],actual_binary_source=SCI,maximum={k:str(v)for k,v in maxima.items()},counts=counts,witness=witness,independent_counterexamples=negative_oracles,actual_synthetic_zero_pressure_reference_not_original_field_pressure=True,qualified_scope='Bounded prescribed liquid/dry-gas rigid-soil thermal and atomic state, N1/N2/N34, two selected steps plus own cold continuation only')
def main(o0,o2,output):
 with localcontext()as context:
  context.prec=100;raw=subprocess.check_output(['git','show','346776ea9d813b3acec3ddaa285e0a045b2b72ba:integration/nomacro-science62/PROSPECTIVE/SCIENCE62_EXPLICIT_WATER_GAS_PHASE_V2.zip'],cwd=ROOT);assert H(raw)=='b29acc2b44f729660e9a1616cfa3269a430c52b355600396578476ba2de530da'
  with zipfile.ZipFile(io.BytesIO(raw))as z:fixture=json.loads(z.read('PROSPECTIVE_CASES_V2.json'))
  variants=[verify_variant(o0,fixture),verify_variant(o2,fixture)]
 result=dict(status='INDEPENDENT_LOCAL_O0_O2_THREE_SPECIES_FROZEN_PROFILE_TRUE_ENERGY_AND_COMPLETE_ATOMIC_STATE_PASS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),actual_binary_source=SCI,variants=variants,original_model_periods_reexecuted=0,native_four_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',original_B1_heat_defect_established=False,old_closed_owner_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0);output.write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items()if k!='variants'},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--O0',type=Path,required=True);p.add_argument('--O2',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.O0,a.O2,a.output)
