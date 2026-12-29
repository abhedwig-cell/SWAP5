"""Independent physical stocks, terminal rounding, every parent and all native words."""
import argparse,hashlib,json,math,pathlib,sys
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy52.source import check,git
from tests.nomacro_energy49.native_words import Words
from tests.nomacro_energy48.generate_phase_codec import declared
from tests.nomacro_energy33.reference import Record,qualify as phase_qualify
from tests.nomacro_energy39.reference import stock,exterior
from tests.nomacro_energy48.reference import cell
from app.soil_energy08.protocol import frames
EX=lambda v:D.from_float(float(v));H=lambda b:hashlib.sha256(b).hexdigest();EL=D('1e-9');ML=D('1e-12')
FIELDS=['ready','identity','phase_empty','steps','clock','liquid','phase_mass_balance','energy_origin','energy_exterior','mass_origin','mass_exterior','water','temperature']

def state(body,identity):
 r=Words(body);assert r.raw(1)==b'S5TE5201'and r.i()==1;n=r.i();assert 1<=n<=1000 and len(body)==8*(30+2*n)
 s=dict(ready=r.l(),identity=r.raw(8).decode('ascii'),phase_empty=r.l(),steps=r.i(),clock=r.d(),liquid=r.d())
 for k in ['phase_mass_balance','energy_origin','energy_exterior','mass_origin','mass_exterior']:s[k]=r.q()
 s['water']=r.array('d',1,[n]);s['temperature']=r.array('d',1,[n]);r.done()
 assert s['ready']and s['identity']==identity and 0<=s['steps']<=3
 assert all(map(math.isfinite,[s['clock'],s['liquid'],*s['water'],*s['temperature']]))and s['clock']>=0
 assert all(v.is_finite()for v in s.values()if isinstance(v,D))
 if s['phase_empty']:assert s['liquid']==0 and abs(s['phase_mass_balance'])<=ML
 else:assert s['liquid']>0 and s['phase_mass_balance']>EX(s['liquid'])
 assert all(0<=v<=.45 for v in s['water'])and all(0<=v<=50 for v in s['temperature'])
 return s

def energy(q,s):return stock(q,s['water'],s['temperature'])-(D(0)if s['phase_empty']else D('33.358')*(s['phase_mass_balance']-EX(s['liquid'])))
def mass(q,s):return(D(0)if s['phase_empty']else s['phase_mass_balance'])+10*sum((EX(dz)*EX(w)for dz,w in zip(q['dz'],s['water'])),D(0))

def read(directory,output):
 scope=check();execution=json.loads((directory/'EXECUTION.json').read_bytes());binding=json.loads((directory/'CONTEXT_BINDING.json').read_bytes());identity=binding['context_identity'];actor=execution['actual_build_source']
 assert actor==binding['actual_build_source']and identity==execution['context_identity']
 canonical=git('cat-file','blob',actor+':tests/nomacro_energy52/OWNED_STATE_PROSPECTIVE_V1.json')
 variants=[b for b in [canonical,canonical.replace(b'\n',b'\r\n')]if H(b)==binding['contract_sha256']];assert len(variants)==1
 contract=variants[0];assert H(contract+bytes.fromhex(execution['executable_sha256']))==identity
 contract_identity=dict(sha256=H(contract),bytes=len(contract),exact_original_Git_LF_or_CRLF_variant=True,actual_producer_variant='LF'if contract==canonical else'CRLF')
 assert set(declared('app/soil_energy52/owner.f90','transition52_state_t'))==set(FIELDS)
 for path in ['app/soil_energy52/owner.f90','app/soil_energy52/codec.f90','src/process/mod_terminal_explicit_soil52.f90','src/process/mod_partial_phase_soil51.f90','tests/nomacro_energy52/owner_driver.f90','reference/soil-energy08/oracle.py','tests/nomacro_energy33/reference.py']:
  assert git('cat-file','blob','HEAD:'+path)==git('cat-file','blob',actor+':'+path)
 maxcell=maxorigin=maxmass=D(0);countphase=countsoil=0;reports=[];contexts={}
 with localcontext()as ctx:
  ctx.prec=100
  for role in ['hot','cold']:
   path=directory/role;assert json.loads((path/'EXECUTION.json').read_bytes())['returncode']==0
   native={int(p.stem.split('-')[1]):state(p.read_bytes(),identity)for p in path.glob('STATE-*.bin')};assert sorted(native)==([0,1,2,3]if role=='hot'else[1,2,3])
   rounding={i:state((path/f'ROUNDING-{i}.bin').read_bytes(),identity)for i in [0,1]}
   soils={int(n):(q,r)for n,dt,q,r in frames(path/'SOIL_PARENT.txt')};assert all(r['produced']for q,r in soils.values());countsoil+=len(soils)
   for q,r in soils.values():maxcell=max(maxcell,cell(q,r))
   shape=next(iter(soils.values()))[0]
   for s in [*native.values(),*rounding.values()]:assert abs(energy(shape,s)-s['energy_origin']-s['energy_exterior'])<=EL and abs(mass(shape,s)-s['mass_origin']-s['mass_exterior'])<=ML
   assert all(native[i]['phase_empty']==(i>=2)for i in native)
   phases={};phasebytes={};ph_reports=[];lines=iter((path/'PHASE_INPUT.txt').read_text().splitlines())
   for line in lines:
    h=line.split();assert h[0]=='PHASE52_OWNER'and len(h)==6;i,stage,serial,calls,status=map(int,h[1:]);v=list(map(float,next(lines).split()));flags=next(lines).split();assert len(v)==13 and len(flags)==5
    cp,tmin,tmax,l,ice,t,snow,rain,st,rt,heat,sub,retention=v;prior=rounding[0]if i==4 else native[i-1]
    body=(path/f'PHASE-{serial}.bin').read_bytes();p=Record(body).result();assert p['status']==status and [l,ice,t]==[prior['liquid'],float(prior['phase_mass_balance']-EX(prior['liquid'])),0.]
    if not calls:
     assert i==2 and stage==4 and not p['candidate_available']and status==3301 and flags[2:]==['F','F','F'];ph_reports.append(dict(step=i,stage=stage,calls=0,status=status));continue
    assert calls==1 and cp==2100 and tmin==-50 and tmax==50 and flags==['T']*5
    qa=EX(1e9)if stage==2 else EX(83395 if i==1 else 312885 if i==2 else 4e6);contact=D(0)if i!=4 else 10000*EX(.001)*EX(prior['temperature'][0])
    assert abs(EX(heat)-qa-contact)<=D('1e-5')/16 and [snow,rain,st,rt,sub,retention]==[0.,0.,0.,10.,0.,7/93 if i==4 else 1.]
    c=dict(cp=cp,tmin=tmin,tmax=tmax,known=1,owner=1,liquid=l,ice=ice,t=t,tk=1,snow=snow,rain=rain,snow_t=st,rain_t=rt,heat=heat,subl=sub,retention=retention,fk=1,fo=1,sk=1,rk=1)
    semantic=phase_qualify(dict(name=f'{role}-step{i}-stage{stage}',status=status,input=c),p)
    if stage==2:assert status==3306 and not p['candidate_available']
    elif i==1:assert status==0 and p['candidate_available']and min(p['candidate'][:2])>0 and p['candidate'][2]==0 and p['temperature_available']
    else:assert status==0 and p['candidate_available']and p['candidate']==[0.,0.,0.]and not p['temperature_available']and p['liquid_export_t']>0
    phases[i,stage]=(p,c,qa,contact);phasebytes[i,stage]=body;ph_reports.append(dict(step=i,stage=stage,calls=1,status=status,independent=semantic));countphase+=1
   accepted={};roles=[];negatives=[];roundvalues=None
   for line in (path/'STDOUT.txt').read_text().splitlines():
    w=line.split()
    if w[0]=='SOIL52_OWNER':roles.append(tuple(map(int,w[1:])))
    elif w[0]=='OWNER52_ACCEPT':accepted[int(w[1])]=list(map(D,w[3:]));assert w[2]=='0'and len(w)==9
    elif w[0]=='OWNER52_ROUNDING':roundvalues=list(map(D,w[1:]));assert len(roundvalues)==6
    elif w[0]=='NATIVE52_REFUSAL':negatives.append(tuple(map(int,w[1:])))
    else:assert w==['OWNER52_PRIMARY_MASS_REFUSAL_RETRY_AND_TYPED_IMPORT_CONTROLS_EXECUTED_NOT_INDEPENDENTLY_QUALIFIED']
   assert len(roles)==len(soils)==(6 if role=='hot'else 5)and len(negatives)==22 and roundvalues is not None
   step_reports=[];parentmap={}
   for i,stage,serial in roles:
    q,r=soils[serial];prior=rounding[0]if i==4 else native[i-1];after=rounding[1]if i==4 else native[i]
    assert q['water0']==prior['water']and q['temperature0']==prior['temperature']and q['water1']==after['water']and r['temperature']==after['temperature']
    if i==3:
     assert prior['phase_empty']and after['phase_empty']and q['heat_into']==[.125,0.]and q['water_face']==[0.,0.,0.]
     qe=exterior(q,r['temperature']);qm=D(0);wanted=prior['phase_mass_balance'];assert after['liquid']==0
    else:
     p,c,qa,contact=phases[i,stage];assert abs(10*EX(q['water_face'][0])-EX(p['liquid_export']))<=ML and q['water_boundary_t'][0]==p['liquid_export_t']
     assert q['water_boundary_available'][0]and q['contact'][0]==0 and q['heat_into'][0]==float(-contact/10000)
     assert q['water_face'][1:]==[0.,0.]and q['water_in']==q['water_out']==[0.,0.]
     receive=10000*EX(q['water_cp'])*EX(q['water_face'][0])*(EX(q['water_boundary_t'][0])-EX(q['reference']))
     drain=EX(p['liquid_export'])*4180*EX(p['liquid_export_t']);assert abs(receive-drain)<=D('1e-5')
     soil_outside=10000*exterior(q,r['temperature'])-10000*EX(q['heat_into'][0])-receive
     incoming=EX(c['rain'])*4180*EX(c['rain_t']);vapor=EX(p['vapor_export'])*(2501000+1819*EX(p['vapor_export_t']))
     qe=(soil_outside+qa+incoming-vapor)/10000;qm=EX(c['rain'])-EX(p['vapor_export'])
     wanted=prior['phase_mass_balance']+EX(c['rain'])-EX(p['vapor_export'])-EX(p['liquid_export']);assert after['liquid']==p['candidate'][0]
    assert abs(after['phase_mass_balance']-wanted)<D('1e-28')and after['energy_origin']==prior['energy_origin']and after['mass_origin']==prior['mass_origin']
    assert abs(after['energy_exterior']-prior['energy_exterior']-qe)<D('1e-25')and abs(after['mass_exterior']-prior['mass_exterior']-qm)<D('1e-28')
    interval=energy(q,after)-energy(q,prior)-qe;origin=energy(q,after)-prior['energy_origin']-prior['energy_exterior']-qe;wm=mass(q,after)-prior['mass_origin']-prior['mass_exterior']-qm
    assert abs(interval)<=EL and abs(origin)<=EL and abs(wm)<=ML
    observed=roundvalues if i==4 else accepted[i];assert max(abs(a-b)for a,b in zip(observed,[interval,origin,wm,qe,qm,after['phase_mass_balance']]))<D('1e-25')
    maxorigin=max(maxorigin,abs(origin));maxmass=max(maxmass,abs(wm));step_reports.append(dict(step=i,stage=stage,physical_surface_empty=after['phase_empty'],phase_mass_bookkeeping=str(after['phase_mass_balance']),interval_J_cm2=str(interval),origin_J_cm2=str(origin),physical_mass_residual_kg_m2=str(wm)));parentmap[i,stage]=(q,r)
   for i in [2,3]:assert(path/f'DIRECT-STEP{i}.bin').read_bytes()==(path/f'RETRY-STEP{i}.bin').read_bytes()==(path/f'STATE-{i}.bin').read_bytes()
   assert(path/'REFUSAL-BEFORE.bin').read_bytes()==(path/'REFUSAL-AFTER.bin').read_bytes()==(path/'STATE-1.bin').read_bytes()
   assert(path/'BARE-REFUSAL-BEFORE.bin').read_bytes()==(path/'BARE-REFUSAL-AFTER.bin').read_bytes()==(path/'STATE-2.bin').read_bytes()
   assert phases[2,1][0]==phases[2,3][0]and rounding[1]['phase_empty']and rounding[1]['phase_mass_balance']!=0
   for i,status in negatives:
    assert status in [5251,5252,5253]
    try:
     bad=state((path/f'NEGATIVE-{i}.bin').read_bytes(),identity);assert abs(energy(shape,bad)-bad['energy_origin']-bad['energy_exterior'])<=EL and abs(mass(shape,bad)-bad['mass_origin']-bad['mass_exterior'])<=ML
    except(AssertionError,ValueError,UnicodeError,OverflowError):pass
    else:raise AssertionError(('Independent reader accepted invalid native state',i))
   contexts[role]=(native,parentmap,phasebytes);reports.append(dict(role=role,typed_import_negatives=negatives,steps=step_reports,actual_phase_parents=ph_reports))
  for i in [0,1]:assert(directory/'hot'/f'ROUNDING-{i}.bin').read_bytes()==(directory/'cold'/f'ROUNDING-{i}.bin').read_bytes()
  for i in [1,2,3]:assert(directory/'hot'/f'STATE-{i}.bin').read_bytes()==(directory/'cold'/f'STATE-{i}.bin').read_bytes()
  for key,body in contexts['cold'][2].items():assert contexts['hot'][2][key]==body
  for key,pair in contexts['cold'][1].items():assert contexts['hot'][1][key]==pair
 result=dict(status='E52_INDEPENDENT_FIXED_ORIGIN_PARTIAL_TERMINAL_BARE_OWNER_ALL_CELLS_ACTUAL_PARENTS_REAL_REFUSAL_DIRECT_RETRY_FULL_COLD_AND_SIGNED_ROUNDING_PASS',actual_reader_source=scope['actual_source'],original_contract_byte_identity=contract_identity,actual_build_source=actor,actual_execution_source=execution['actual_execution_source'],all_state_components_serialized=FIELDS,manufactured_transition_intervals=3,fresh_cold_suffix_intervals=2,typed_negative_imports_per_process=22,maximum_cell_J_cm2=str(maxcell),maximum_full_origin_J_cm2=str(maxorigin),maximum_physical_mass_kg_m2=str(maxmass),actual_phase_parents=countphase,actual_soil_parents=countsoil,all_own_accepted_refusal_direct_retry_and_cold_words_exact=True,all_cold_physical_parent_bytes_exact=True,signed_terminal_rounding_preserved_without_physical_stock_or_port_or_origin_adjustment=True,physical_inventory_excludes_empty_surface_rounding_bookkeeping=True,reports=reports,original_B1_and_default_literal=True,actual_original_water_coupling_qualified=False,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',model_executions=0,compiler_executions=0,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items()if k!='reports'});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.directory,a.output)
