"""Independent 100-digit open-enthalpy root, original packet ledgers and raw state."""
import argparse,hashlib,io,json,struct,subprocess,sys,zipfile
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tests/nomacro_energy13'))
from tests.nomacro_science57.packet import packet_from_bytes
from tests.nomacro_energy13.oracle import observe
from tests.nomacro_energy13.run import parse
H=lambda b:hashlib.sha256(b).hexdigest();EX=D.from_float;ML=EX(1e-12);EL=EX(1e-5)
SCI='22d374b84316e51bb6dd4646c5a41549ee682d44'
INITIAL='30deeb9e765cdcb1aee38069b8d4a0b6c9f9998a'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def quad(b):
 bits=int.from_bytes(b,'little');exp=(bits>>112)&32767;mant=bits&((1<<112)-1);assert exp!=32767
 if exp:mant+=1<<112;power=exp-16383-112
 else:power=1-16383-112
 return (-1 if bits>>127 else 1)*D(mant)*(D(2)**power)
def state(b):
 assert len(b)==176
 magic,version,generation,clock,t,mass=struct.unpack_from('<qqqddd',b);assert magic==0x53354F50454E3538 and version==1
 context=b[112:].decode();assert len(context)==64 and all(v in '0123456789abcdef' for v in context)
 return dict(generation=generation,time=clock,temperature=t,mass=mass,origin=quad(b[48:64]),mass_origin=quad(b[64:80]),exterior=quad(b[80:96]),water=quad(b[96:112]),context=context)
def phase(p,mass,t):
 x=lambda k:EX(p[k]);tr,ts,alpha,n,m=map(x,('theta_r','theta_s','alpha','n','m'))
 theta=mass/(x('rho')*x('dz'));se=(theta-tr)/(ts-tr)
 psi0=EX(float(-((se**(-1/m)-1)**(1/n))/alpha))
 retention=lambda psi:tr+(ts-tr)/((1+(-alpha*psi)**n)**m)
 total=retention(psi0);threshold=x('g')*x('tm')*psi0/x('latent')
 psi=psi0 if t>=threshold else psi0+x('latent')/(x('g')*(x('tm')+threshold))*(t-threshold)
 liquid=retention(psi);scale=x('rho')*x('dz')
 return scale*liquid,scale*(total-liquid),scale*total

def stock(p,mass,t):
 l,i,_=phase(p,mass,t)
 return EX(p['background_capacity'])*t+l*EX(p['water_cp'])*t+i*(EX(p['ice_cp'])*t-EX(p['latent']))
def advective(p,f,t):
 top,bottom,si,so=map(EX,[f['top'],f['bottom'],f['source_in'],f['source_out']])
 return EX(p['water_cp'])*(max(top,0)*EX(f['top_T'])+max(-bottom,0)*EX(f['bottom_T'])+si*EX(f['source_T'])-(max(-top,0)+max(bottom,0)+so)*t)
ROOTS={}
def ideal_sequence(p,initial,forcing):
 key=json.dumps([p,initial,forcing],sort_keys=True)
 if key in ROOTS:return ROOTS[key]
 m=initial['total_water_kg_m2'];u0=stock(p,EX(m),EX(initial['temperature_C']));total=D(0);seq=[]
 for f in forcing:
  m=m+f['top']-f['bottom']+f['source_in']-f['source_out'];lo,hi=EX(p['tmin']),EX(p['tmax'])
  def res(t):return stock(p,EX(m),t)-u0-total-EX(f['heat'])-advective(p,f,t)
  assert res(lo)<0<res(hi)
  for _ in range(400):
   t=(lo+hi)/2
   if abs(res(t))<D('1e-65'):break
   if res(t)<0:lo=t
   else:hi=t
  assert abs(res(t))<D('1e-65');total+=EX(f['heat'])+advective(p,f,t);seq.append(t)
 ROOTS[key]=seq;return seq

def mixing(directory,p,init):
 binding=json.loads((directory/'MIXING_BINDING.json').read_bytes());payload={k:v for k,v in binding.items()if k!='context'}
 assert H(json.dumps(payload,sort_keys=True,separators=(',',':')).encode())==binding['context']
 assert binding['initial']=={**init,'temperature_C':-1.}and binding['material']==p
 folder=directory/'hot';before=(folder/'mixing-initial.bin').read_bytes();b=state(before);initial=binding['initial'];identity=binding['context'];rows=[]
 assert b['context']==identity and b['temperature']==-1. and b['mass']==init['total_water_kg_m2']and b['generation']==1 and b['exterior']==b['water']==0
 reported=(folder/'mixing-witness.txt').read_text().splitlines();assert len(reported)==3
 for j,donor in enumerate((-1.,0.,15.),1):
  raw=(folder/f'mixing-{j}-candidate.bin').read_bytes();a=state(raw)
  assert (folder/f'mixing-{j}-after-trial.bin').read_bytes()==(folder/f'mixing-{j}-after-refusal.bin').read_bytes()==before
  assert raw==(folder/f'mixing-{j}-committed.bin').read_bytes() and raw[48:80]==before[48:80]
  assert a['context']==identity and a['mass']==b['mass'] and a['generation']==2 and a['time']==b['time']+.125 and a['water']==0
  q=packet_from_bytes((folder/f'mixing-{j}-request.txt').read_bytes());v=parse(folder/f'mixing-{j}-ledger.txt');ref=observe(q)
  refused=parse(folder/f'mixing-{j}-refusal-parent.txt');assert not refused['evaluated']and not refused['admissible']and not refused['whole_swap']
  assert q['phase']==[1,3]and q['t0']==[-1.]and q['t1']==[a['temperature']]and q['heat']==[0.]and q['conduction']==[0.,0.]
  assert q['source_in']==q['source_out']==[[1.],[0.]]and q['face']==[[0.,0.],[0.,0.]]and q['source_t']==[[donor],[0.]]and q['source_t_known']==[[True],[False]]
  assert q['cp']==[p['water_cp'],p['ice_cp']]and q['href']==[0.,-p['latent']]and q['solid']==[p['background_capacity']]
  assert v['status']==0 and v['admissible']and v['evaluated']and not v['phase_equilibrium']and not v['whole_swap']
  for key,vals in ref.items():
   limits=[ML/16,ML/16,EL/16]if key=='columns'else[ML/16 if key in('mass_residual','phase_column')else EL/16]*len(vals)
   assert all(abs(EX(actual)-D(want))<=limit for actual,want,limit in zip(v[key],vals,limits))
  f=dict(top=0.,bottom=0.,source_in=1.,source_out=1.,top_T=0.,bottom_T=0.,source_T=donor,heat=0.)
  root=ideal_sequence(p,initial,[f])[0];te=abs(EX(a['temperature'])-root)
  ge=stock(p,EX(a['mass']),EX(a['temperature']))-stock(p,EX(b['mass']),EX(b['temperature']))-advective(p,f,EX(a['temperature']))
  assert te<D('1e-10')and abs(ge)<=EL and a['exterior']==EX(v['net_energy'][0])and a['water']==0
  for key,st in [('m0',b),('m1',a)]:
   want=phase(p,EX(st['mass']),EX(st['temperature']));assert max(abs(EX(q[key][i][0])-want[i])for i in range(2))<=ML
  record=reported[j-1].split();assert record[:2]==['MIXING58',str(j)]and list(map(float,record[2:5]))==[donor,a['temperature'],a['mass']]
  assert abs(D(record[5])-a['exterior'])<D('1e-27')and D(record[6])==0
  rows.append(dict(donor_temperature_C=donor,temperature_C=a['temperature'],advective_heat_J_m2=str(advective(p,f,EX(a['temperature']))),physical_fixed_origin_residual_J_m2=str(ge),independent_root_error_C=str(te),net_water_kg_m2=0,known_external_heat_J_m2=0,unknown_active_donor_refused_without_publication=True))
 assert abs(rows[0]['temperature_C']+1)<1e-10 and rows[0]['temperature_C']<rows[1]['temperature_C']<rows[2]['temperature_C']
 return rows

def variant(directory):
 build=json.loads((directory/'BUILD.json').read_bytes());producer=json.loads((directory/'RESULT.json').read_bytes());binding=json.loads((directory/'BINDING.json').read_bytes());forcing=json.loads((directory/'FORCING.json').read_bytes())
 assert build['actual_source']==producer['actual_source']==SCI and build['exit_code']==0
 assert build['compiler_sha256']=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
 assert producer['original_model_periods']==producer['excluded_pair_actual_selections']==0 and not producer['implementation_qualified'] and not producer['whole_SWAP_energy_qualified']
 assert H((directory/'open-soil58.exe').read_bytes())==producer['executable_sha256']
 for name,pin in build['source_sha256'].items():
  path=Path(name);raw=(directory/'source'/path.name).read_bytes();assert H(raw)==pin
  if path.is_relative_to(ROOT):
   rel=path.relative_to(ROOT).as_posix();b=git('show',SCI+':'+rel);assert pin in(H(b),H(b.replace(b'\n',b'\r\n')))
 assert (directory/'driver58.f90').read_bytes()==(directory/'source/driver58.f90').read_bytes()
 payload={k:v for k,v in binding.items()if k!='context'};identity=H(json.dumps(payload,sort_keys=True,separators=(',',':')).encode());assert identity==binding['context']==producer['context']
 contract=json.loads(git('show',SCI+':integration/nomacro-science58/CONTRACT.json'));assert contract['manufactured_parameters']==binding['material'] and contract['manufactured_initial']==binding['initial'] and contract['forcing']==forcing['forcing']
 contract_bytes=git('show',SCI+':integration/nomacro-science58/CONTRACT.json');assert binding['contract_sha256']in(H(contract_bytes),H(contract_bytes.replace(b'\n',b'\r\n')))
 p=binding['material'];init=binding['initial'];fs=forcing['forcing'];roots=ideal_sequence(p,init,fs)
 for name in ('mod_phase_energy13.f90','mod_soil_phase_inventory_binding56.f90','mod_closed_soil_freezing57.f90','mod_open_soil_energy58.f90'):
  path='src/process/'+name;assert git('show',SCI+':'+path)==git('show',INITIAL+':'+path)
 raw=git('show','2d358ac101a467beb54fca5dae9e4bfa4c621438:integration/nomacro-science58/RAW/SCIENCE58_LOCAL_OPEN_PHYSICAL_V1.zip');assert H(raw)=='3556be8e03752481df4d8ad2e21e8613b88126d153389295a7f3fdc4372ce402'
 preserved=0
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  assert z.testzip()is None;mf=json.loads(z.read('MANIFEST.json'));prefix=build['optimization']+'/'
  for name,row in mf['files'].items():
   if name.startswith(prefix):
    rel=name[len(prefix):]
    if rel.startswith(('hot/','cold/')):
     value=z.read(row['member']);assert H(value)==row['sha256']and len(value)==row['bytes'];assert (directory/rel).read_bytes()==value,rel;preserved+=1
 mixing_rows=mixing(directory,p,init)

 assert (directory/'cold/initial.bin').read_bytes()==(directory/'hot/checkpoint.bin').read_bytes()==(directory/'hot/step-2-committed.bin').read_bytes()
 maximum=dict(phase=D(0),mass=D(0),local_energy=D(0),global_energy=D(0),global_mass=D(0),temperature=D(0));rows=[]
 for mode in ('hot','cold'):
  folder=directory/mode;previous=state((folder/'initial.bin').read_bytes());witness=(folder/'witness.txt').read_text().splitlines();refusals=[];natives=[];reported=[]
  for line in witness:
   v=line.split()
   if v[0]=='REFUSAL58':
    assert len(v)==6 and v[4:]==['F','F'] and int(v[2])!=0;refusals.append(int(v[1]))
   elif v[0]=='NATIVE_REFUSAL58':assert int(v[2])==5807;natives.append(int(v[1]))
   elif v[0]=='STATE58':reported.append(v)
   else:raise AssertionError(v)
  assert refusals==list(range(1,17)) and natives==list(range(1,14))
  before_three=(folder/'step-3-before.bin').read_bytes()
  for j in range(1,17):
   assert (folder/f'refusal-{j}-after.bin').read_bytes()==before_three
   v=parse(folder/f'refusal-{j}-parent.txt');assert not v['evaluated']and not v['admissible']and not v['phase_equilibrium']and not v['whole_swap']
  for j in range(1,14):
   assert (folder/f'native-refusal-{j}-after.bin').read_bytes()==before_three
   assert (folder/f'native-refusal-{j}-attempt.bin').read_bytes()!=before_three
  ids=list(range(1 if mode=='hot'else 3,6));assert len(reported)==len(ids)
  for i,sline in zip(ids,reported):
   f=fs[i-1];before=(folder/f'step-{i}-before.bin').read_bytes();candidate=(folder/f'step-{i}-candidate.bin').read_bytes();a=state(candidate);b=state(before)
   assert b==previous and before==(folder/f'step-{i}-after-trial.bin').read_bytes()
   assert candidate==(folder/f'step-{i}-direct.bin').read_bytes()==(folder/f'step-{i}-committed.bin').read_bytes()
   assert a['context']==b['context']==identity and a['generation']==i+1==b['generation']+1
   assert a['time']==forcing['times'][i-1] and a['time']>b['time']
   assert candidate[48:80]==before[48:80] and a['origin']==b['origin'] and a['mass_origin']==b['mass_origin']
   assert int(sline[1])==a['generation'] and list(map(float,sline[2:5]))==[a['time'],a['temperature'],a['mass']]
   assert all(abs(D(sline[k])-a[key])<D('1e-27')for k,key in enumerate(('origin','mass_origin','exterior','water'),5))
   q=packet_from_bytes((folder/f'step-{i}-request.txt').read_bytes());parent=parse(folder/f'step-{i}-ledger.txt');ref=observe(q)
   assert q['phase']==[1,3] and q['cp']==[p['water_cp'],p['ice_cp']] and q['href']==[0.,-p['latent']]
   assert q['tref']==0 and q['tmin']==p['tmin'] and q['tmax']==p['tmax'] and q['solid']==[p['background_capacity']] and q['properties_available'] and q['solid_role']==q['conduction_role']==1
   assert q['phase_owner']=='MANUFACTURED_EXPLICIT_RIGID_SOIL_NOT_HISTORICAL58'.ljust(128) and q['conduction_owner']=='PRESCRIBED_LIQUID_FLUX_RIGID_SOIL_THERMAL58'.ljust(128)
   assert q['t0']==[b['temperature']] and q['t1']==[a['temperature']] and q['heat']==[f['heat']] and q['conduction']==[0.,0.]
   assert q['face']==[[f['top'],f['bottom']],[0.,0.]] and q['source_in']==[[f['source_in']],[0.]] and q['source_out']==[[f['source_out']],[0.]]
   assert q['source_t']==[[f['source_T']],[0.]] and q['boundary_t']==[[f['top_T'],f['bottom_T']],[0.,0.]]
   for key in ('inventory_known','transfer_known','solid_known','conduction_known','heat_known'):
    def flat(v):
     for x in v:
      if isinstance(x,list):yield from flat(x)
      else:yield x
    assert all(flat(q[key]))
   assert q['source_t_known']==[[True],[False]] and q['boundary_t_known']==[[True,True],[False,False]]
   for key,st in [('m0',b),('m1',a)]:
    want=phase(p,EX(st['mass']),EX(st['temperature']));pe=max(abs(EX(q[key][j][0])-want[j])for j in range(2));assert pe<=ML;maximum['phase']=max(maximum['phase'],pe)
   di=q['m1'][1][0]-q['m0'][1][0];want_transfer=[[[0.],[max(di,0.)]],[[max(-di,0.)],[0.]]];assert q['transfer']==want_transfer
   assert parent['status']==0 and parent['admissible']and parent['evaluated']and not parent['phase_equilibrium']and not parent['whole_swap']
   for key,vals in ref.items():
    limits=[ML/16,ML/16,EL/16]if key=='columns'else[ML/16 if key in('mass_residual','phase_column')else EL/16]*len(vals)
    assert len(parent[key])==len(vals)and all(abs(EX(v)-D(fv))<=limit for v,fv,limit in zip(parent[key],vals,limits)),key
   mass_error=max(abs(D(x))for x in ref['mass_residual']);energy_error=max(abs(D(x))for x in ref['energy_residual']);assert mass_error<=ML and energy_error<=EL
   netM=EX(f['top'])-EX(f['bottom'])+EX(f['source_in'])-EX(f['source_out']);assert a['water']==b['water']+netM
   assert a['mass']==b['mass']+float(netM) and a['exterior']==b['exterior']+EX(parent['net_energy'][0])
   ge=EX(parent['u1'][0])-a['origin']-a['exterior'];gm=sum(EX(q['m1'][j][0])for j in range(2))-a['mass_origin']-a['water']
   assert abs(ge)<=EL and abs(gm)<=ML and abs(ge-D(sline[9]))<D('1e-27')and abs(gm-D(sline[10]))<D('1e-27')
   # Rebuild external heat from all genuine ports over the whole hot history.
   cumulative=D(0);cumulativeM=D(0)
   for j in range(1,i+1):
    end=state((directory/'hot'/f'step-{j}-committed.bin').read_bytes());ff=fs[j-1]
    cumulative+=EX(ff['heat'])+advective(p,ff,EX(end['temperature']))
    cumulativeM+=EX(ff['top'])-EX(ff['bottom'])+EX(ff['source_in'])-EX(ff['source_out'])
   physical_ge=stock(p,EX(a['mass']),EX(a['temperature']))-stock(p,EX(init['total_water_kg_m2']),EX(init['temperature_C']))-cumulative
   physical_gm=phase(p,EX(a['mass']),EX(a['temperature']))[2]-phase(p,EX(init['total_water_kg_m2']),EX(init['temperature_C']))[2]-cumulativeM
   te=abs(EX(a['temperature'])-roots[i-1]);assert abs(physical_ge)<=EL and abs(physical_gm)<=ML and te<=D('1e-10')
   water_lines=(folder/f'step-{i}-water.txt').read_text().splitlines()
   assert water_lines[0].split()==['T','T','T','T','1']and water_lines[1]==water_lines[2]==identity
   assert list(map(int,water_lines[5].split()))==[a['generation']]*2 and list(map(float,water_lines[6].split()))==[b['time'],a['time']]*2
   observed=list(map(float,water_lines[7].split()));assert observed==[b['mass'],a['mass'],f['top'],f['bottom'],f['source_in'],f['source_out']]
   assert water_lines[8].split()==['0','0','T']and max(map(D,water_lines[9].split()))<=ML
   maximum['mass']=max(maximum['mass'],mass_error);maximum['local_energy']=max(maximum['local_energy'],energy_error);maximum['global_energy']=max(maximum['global_energy'],abs(physical_ge));maximum['global_mass']=max(maximum['global_mass'],abs(physical_gm));maximum['temperature']=max(maximum['temperature'],te)
   rows.append(dict(mode=mode,index=i,temperature_C=a['temperature'],liquid_kg_m2=q['m1'][0][0],ice_kg_m2=q['m1'][1][0],net_water_kg_m2=str(netM),advective_heat_J_m2=str(advective(p,f,EX(a['temperature']))),local_energy_residual_J_m2=str(energy_error),independent_physical_fixed_origin_residual_J_m2=str(physical_ge),independent_scalar_temperature_error_C=str(te)))
   previous=a
  assert (folder/'final.bin').read_bytes()==(folder/'step-5-committed.bin').read_bytes()
 for i in (3,4,5):
  for suffix in ('before.bin','after-trial.bin','direct.bin','candidate.bin','committed.bin','request.txt','ledger.txt','water.txt'):
   assert (directory/'hot'/f'step-{i}-{suffix}').read_bytes()==(directory/'cold'/f'step-{i}-{suffix}').read_bytes()
 assert any(row['ice_kg_m2']>0 for row in rows)and all(row['ice_kg_m2']==0 for row in rows if row['index']==5)
 assert any(D(row['net_water_kg_m2'])==0 and D(row['advective_heat_J_m2'])!=0 for row in rows)
 return dict(original_physical_raw_files_exact=preserved,gross_zero_net_zero_heat_discriminator=mixing_rows,optimization=build['optimization'],actual_binary_source=SCI,executable_sha256=producer['executable_sha256'],maximum={k:str(v)for k,v in maximum.items()},contexts=rows,all_actual_refusal_and_native_targets_exact=True,all_own_cold_physical_and_parent_bytes_exact=True,whole_SWAP_energy_qualified=False)
def main(O0,O2,output):
 assert not git('status','--porcelain');reader=git('rev-parse','HEAD').decode().strip()
 with localcontext() as ctx:
  ctx.prec=100;variants=[variant(O0),variant(O2)]
 result=dict(status='INDEPENDENT_LOCAL_OPEN_SOIL_CALORIMETER_READ_PASS',actual_reader=reader,actual_binary_source=SCI,variants=variants,scope='Selected prescribed-liquid-flux rigid one-cell physical phase and complete thermal ports only',bounded_local_observations_pass=True,native_four_qualified=False,canonical_admitted=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items()if k!='variants'},indent=2));print(json.dumps([v['maximum']for v in variants],indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--O0',type=Path,required=True);p.add_argument('--O2',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.O0,a.O2,a.output)
