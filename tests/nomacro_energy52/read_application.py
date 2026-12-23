"""Independent actual-water CV, original parents, complete native and refusal bytes."""
import argparse,copy,hashlib,json,math,pathlib,struct,sys,zipfile
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy52.source import check,git
from tests.nomacro_energy52.native_words import owner,native,coverage,original_end,quad
from tests.nomacro_energy33.reference import Record,qualify as phase_qualify
from tests.nomacro_energy39.reference import stock,exterior,atmosphere,same
from tests.nomacro_energy45.reference import residual,solve_dense
from tests.nomacro_energy48.reference import cell
from app.soil_energy08.protocol import read_request,read_result
H=lambda b:hashlib.sha256(b).hexdigest();EX=lambda v:D.from_float(float(v));EL=D('1e-9');ML=D('1e-12')
def energy(q,s):return stock(q,s['water'],s['temperature'])-(D(0)if s['phase_empty']else D('33.358')*(s['phase_mass_balance']-EX(s['liquid'])))
def mass(q,s):return(D(0)if s['phase_empty']else s['phase_mass_balance'])+10*sum((EX(dz)*EX(w)for dz,w in zip(q['dz'],s['water'])),D(0))
def steps(root,identity):
 lines=iter((root/'energy52-steps.txt').read_text().splitlines());rows={}
 for line in lines:
  h=line.split();assert h[0]=='STEP52'and len(h)==7;i,kind,calls,day=map(int,h[1:5]);clock,dt=map(float,h[5:]);assert kind in [1,2,3]and calls==(0 if kind==3 else 1)and dt>0
  def values(tag,n):
   v=next(lines).split();assert v[0]==tag and len(v)==n+1;return v[1:]
  a=list(map(float,values('ATMOS52',8)));ports=list(map(float,values('PORTS52',8)));origin=list(map(D,values('ORIGIN52',9)));primary=list(map(D,values('PRIMARY52',4)));full=list(map(D,values('FULL52',9)))
  q=read_request(lines);r=read_result(lines,len(q['dz']));assert r['produced'];body=(root/f'energy52-step-{i}.bin').read_bytes();s=owner(body,identity);assert s['steps']==i and s['clock']==clock+dt
  rows[i]=dict(step=i,kind=kind,calls=calls,day=day,clock=clock,dt=dt,a=a,ports=ports,origin=origin,primary=primary,full=full,q=q,r=r,state=s,body=body)
 return rows
def phases(root):
 rows=[];lines=iter((root/'energy52-phase-parents.txt').read_text().splitlines())
 for line in lines:
  h=line.split();assert h[0]=='PHASE_PARENT52'and len(h)==6;serial,step,stage,calls,status=map(int,h[1:]);v=next(lines).split();assert v[0]=='PHASE_CONTEXT52'and len(v)==12;context=list(map(float,v[1:]));v=next(lines).split();assert v[0]=='PHASE_FORCING52'and len(v)==14;values=list(map(float,v[1:]));flags=next(lines).split();assert flags==['T']*5 and calls==1
  body=(root/f'energy52-phase-parent-{serial}.bin').read_bytes();p=Record(body).result();assert p['status']==status;rows.append(dict(serial=serial,step=step,stage=stage,calls=calls,status=status,context=context,values=values,body=body,phase=p))
 return rows
def soils(root):
 rows=[];lines=iter((root/'energy52-soil-parents.txt').read_text().splitlines())
 for line in lines:
  h=line.split();assert h[0]=='SOIL_PARENT52'and len(h)==5;serial,step,stage,status=map(int,h[1:]);q=read_request(lines);r=read_result(lines,len(q['dz']));assert r['produced']and r['status']==status==0;rows.append(dict(serial=serial,step=step,stage=stage,q=q,r=r))
 return rows
def outside_soil(q,t):
 cw=EX(q['water_cp']);top=EX(q['water_face'][0]);donor=EX(q['water_boundary_t'][0])if top>0 else EX(t[0]);assert q['gas_face'][0]==0
 # The inherited E39 utility already excludes the upper contact by contract.
 return exterior(q,t)-EX(q['heat_into'][0])-cw*top*donor
def checkpoint(path,identity,binding):
 with zipfile.ZipFile(path)as z:members={n:z.read(n)for n in z.namelist()};assert set(members)=={'result.end','macro.bin','checkpoint.json'}
 m=json.loads(members['checkpoint.json']);assert m['schema']=='swap5-hybrid-water-checkpoint-3'and m['binding']==binding
 for n in ['result.end','macro.bin']:assert H(members[n])==m['files'][n]
 assert m['receipt']['committed'];v=native(members['macro.bin'],identity);assert m['receipt']['day']==v['days'];end=original_end(members['result.end'],len(v['state']['water']));s=v['state'];pm=D(0)if s['phase_empty']else s['phase_mass_balance']
 assert end['temperature']==s['temperature']and abs(10*EX(end['ssnow'])-pm)<=ML and abs(10*EX(end['slw'])-EX(s['liquid']))<=ML
 return members,v,m
def bare_parents(root,rows):
 lines=iter((root/'energy52-bare-parents.txt').read_text().splitlines());witness=[];maximum=D(0)
 for line in lines:
  h=line.split();assert h[0]=='BARE_PARENT52'and len(h)==9;step,stage,serial,status=map(int,h[1:5]);assert h[5]=='T'and status==0 and rows[step]['kind']==3;clock,dt=map(float,h[7:]);assert [clock,dt]==[rows[step]['clock'],rows[step]['dt']]
  a=next(lines).split();assert a[0]=='ATMOS46'and list(map(float,a[1:]))==rows[step]['a'];f=next(lines).split();assert f[0]=='FORCING'and f[9:]==['T']*4
  w=dict(zip(['radiation','air_contact','air_temperature','soil_contact','rain','rain_temperature','evaporation','runoff'],map(float,f[1:9])));q=read_request(lines);b=next(lines).split();assert b[0]=='BARE'and len(b)==9;ts,air,rain,vapor,runoff,wm,sk,whole=map(EX,b[1:]);actual=read_request(lines);r=read_result(lines,len(q['dz']));assert r['produced'];t=r['temperature']
  assert abs(EX(w['radiation'])-EX(rows[step]['a'][0])/10000)<EL/16 and w['evaporation']==rows[step]['ports'][3]and w['runoff']==rows[step]['ports'][4]
  assert w['soil_contact']==10*dt and w['air_contact']==w['rain']==w['runoff']==0 and actual['water_boundary_t'][0]==float(ts)
  rr=residual(q,w,list(map(EX,t)),ts);dense=solve_dense(q,w);error=max(abs(v-EX(o))for v,o in zip(dense,[*t,float(ts)]));assert max(map(abs,rr))<=EL and abs(sum(rr))<=EL and error<D('1e-10')
  assert abs(wm)*10<=ML and abs(sk-rr[-1])<=EL/16
  fresh=stock(q,q['water1'],t)-stock(q,q['water0'],q['temperature0'])-outside_soil(actual,t)-EX(w['radiation'])+EX(w['evaporation'])*(D(2501)+EX(1.819)*ts)
  assert abs(fresh)<=EL and abs(whole-fresh)<=EL/16
  assert max(abs(EX(a)-EX(b))for a,b in zip(rows[step]['r']['temperature'],t))<=D('1e-10')
  maximum=max(maximum,abs(fresh));witness.append(dict(step=step,parent=serial,all_cell_max=str(max(map(abs,rr))),dense_temperature_error_C=str(error),full_external_J_cm2=str(fresh)))
 assert len(witness)==sum(r['kind']==3 for r in rows.values());return witness,maximum
def read(bundle,hot,cold,output):
 scope=check();meta=json.loads((bundle/'BUILD.json').read_bytes());ex=json.loads((hot/'EXECUTION.json').read_bytes());cx=json.loads((cold/'EXECUTION.json').read_bytes());assert ex['accepted_days']==2 and cx['accepted_days']==cx['start_day']==1 and ex['binding_sha256']==cx['binding_sha256'];identity=ex['binding_sha256'];binding=json.loads((hot/'BINDING.json').read_bytes());assert binding==json.loads((cold/'BINDING.json').read_bytes())
 assert meta['actual_source']==binding['build']['actual_source']==ex['actual_runtime_source']==cx['actual_runtime_source']and H((bundle/'BUILD.json').read_bytes())==binding['build']['original_BUILD_sha256']
 for key in ['objects','generated']:
  for path,sha in meta[key].items():assert H((bundle/path).read_bytes())==sha
 for path,sha in meta['sources'].items():
  b=git('cat-file','blob',meta['actual_source']+':'+path);assert sha in [H(b),H(b.replace(b'\n',b'\r\n'))]
  if path.endswith('.f90'):assert git('cat-file','blob','HEAD:'+path)==b
 config=json.loads((ROOT/'tests/nomacro_energy52/ORIGINAL_WATER_PROSPECTIVE_V1.json').read_bytes());hr,cr=hot/'original',cold/'original';witness=[];phase_witness=[];maxcell=maxwhole=maxmass=maxinterval=D(0)
 with localcontext()as ctx:
  ctx.prec=100;rows=steps(hr,identity);cold_rows=steps(cr,identity);assert list(rows)==list(range(1,len(rows)+1));pp=phases(hr);sp=soils(hr);qshape=rows[1]['q'];first=rows[1]
  before=(hr/'energy52-probe-before.bin').read_bytes();assert before==(hr/'energy52-probe-after.bin').read_bytes();offset=before.index(b'S5TE5201');count=struct.unpack_from('<i',before,offset-4)[0];seed=owner(before[offset:offset+8*count],identity)
  assert seed['steps']==0 and seed['clock']==first['clock']and seed['liquid']==1 and seed['phase_mass_balance']==2 and not seed['phase_empty'];assert seed['water']==qshape['water0']and seed['temperature']==qshape['temperature0'];assert seed['energy_exterior']==seed['mass_exterior']==0
  assert abs(energy(qshape,seed)-seed['energy_origin'])<D('1e-25')and abs(mass(qshape,seed)-seed['mass_origin'])<D('1e-28');prior={1:seed}
  for i,row in rows.items():
   if i==1:continue
   b=copy.deepcopy(rows[i-1]['state'])
   if row['day']!=rows[i-1]['day']:assert abs(EX(b['clock'])-EX(row['clock']))<=EX((i+1)*math.ulp(row['clock']));b['clock']=row['clock']
   prior[i]=b
  good={};fingerprints=set()
  for v in pp:
   i=v['step'];s=prior[i];clock,dt,k,*av=v['context'];cp,tmin,tmax,l,ice,t,snow,rain,st,rt,heat,sub,retention=v['values'];p=v['phase'];stage=v['stage']
   assert not s['phase_empty']and s['clock']==clock and 0<dt<=config['maximum_phase_interval_day']and k==10*dt
   assert [cp,tmin,tmax,l,ice,t]==[2100.,-50.,50.,s['liquid'],float(s['phase_mass_balance']-EX(s['liquid'])),0.]and [snow,rain,st,rt,sub,retention]==[0.,0.,0.,15.,10*.025*dt,1.]
   wanted=[(2e9 if stage==2 else 1e6*dt),0.,86400*dt,0.,0.,5.67e-8,0.,15.];assert av==wanted
   a=dict(zip(['shortwave','longwave','seconds','albedo','emissivity','sigma','air_contact','air_t'],av));qa,_=atmosphere(a,D(0));contact=10000*EX(k)*EX(s['temperature'][0]);assert abs(EX(heat)-qa-contact)<=D('1e-5')/16
   c=dict(cp=cp,tmin=tmin,tmax=tmax,known=1,owner=1,liquid=l,ice=ice,t=t,tk=1,snow=snow,rain=rain,snow_t=st,rain_t=rt,heat=heat,subl=sub,retention=retention,fk=1,fo=1,sk=1,rk=1);semantic=phase_qualify(dict(name=f'actual52-{i}-{stage}-{v["serial"]}',status=v['status'],input=c),p)
   if stage==2:assert i==2 and v['status']==3306 and not p['candidate_available']
   elif stage in [0,3]:assert v['status']==0 and i not in good;good[i]=v
   fingerprints.add((i,stage,tuple(v['context']),tuple(v['values']),H(v['body'])));phase_witness.append(dict(serial=v['serial'],step=i,stage=stage,status=v['status'],independent=semantic,sha256=H(v['body'])))
  assert set(good)=={i for i,row in rows.items()if row['kind']!=3}
  for v in sp:
   i=v['step'];assert v['stage']in[0,1,3];q,r=v['q'],v['r'];maxcell=max(maxcell,cell(q,r));assert same(q,rows[i]['q'])and same(r,rows[i]['r'])
  assert len(sp)==len(rows)+1
  full_e=full_m=D(0);kinds={k:0 for k in [1,2,3]}
  for i,row in rows.items():
   q,r,s=row['q'],row['r'],row['state'];b=prior[i];dt=row['dt'];ports=row['ports'];kinds[row['kind']]+=1;assert q['water0']==b['water']and q['temperature0']==b['temperature']and q['water1']==s['water']and r['temperature']==s['temperature']
   assert s['energy_origin']==b['energy_origin']and s['mass_origin']==b['mass_origin'];a=dict(zip(['shortwave','longwave','seconds','albedo','emissivity','sigma','air_contact','air_t'],row['a']))
   if row['kind']!=3:
    v=good[i];p=v['phase'];assert row['a']==v['context'][3:]and dt==v['context'][1]and q['contact'][0]==0 and q['water_boundary_t'][0]==p['liquid_export_t']and q['water_boundary_available'][0]
    assert abs(10*EX(q['water_face'][0])-EX(p['liquid_export']))<=ML;contact=10000*EX(v['context'][2])*EX(b['temperature'][0]);assert q['heat_into'][0]==float(-contact/10000)
    assert ports==[p['liquid_export']/(10*dt),p['vapor_export']/(10*dt),.025,0.,0.,p['liquid_export_t'],p['liquid_export'],p['vapor_export']]
    assert abs(s['phase_mass_balance']-b['phase_mass_balance']+EX(p['vapor_export'])+EX(p['liquid_export']))<D('1e-27')and s['liquid']==p['candidate'][0]
    assert s['phase_empty']==(row['kind']==2)
    qa,_=atmosphere(a,D(0));vapor=EX(p['vapor_export'])*(2501000+1819*EX(p['vapor_export_t']));qe=outside_soil(q,r['temperature'])+(qa-vapor)/10000
    qm=10*(-EX(q['water_face'][-1])+sum((EX(v)-EX(z)for v,z in zip(q['water_in'],q['water_out'])),D(0)))-EX(p['vapor_export']);owner_qe=qe;owner_qm=qm
   else:
    assert b['phase_empty']and s['phase_empty']and ports[:3]==[0.,0.,.025]and ports[6:]==[0.,0.]and ports[4]==0 and ports[5]==q['contact_t'][0]==q['water_boundary_t'][0]
    ts=EX(ports[5]);qa,_=atmosphere(a,ts);qe=outside_soil(q,r['temperature'])+qa/10000-EX(ports[3])*(D(2501)+EX(1.819)*ts)
    qm=10*(-EX(q['water_face'][-1])+sum((EX(v)-EX(z)for v,z in zip(q['water_in'],q['water_out'])),D(0))-EX(ports[3]));owner_qe=exterior(q,r['temperature'])+EX(q['contact'][0])*(EX(q['contact_t'][0])-EX(r['temperature'][0]));owner_qm=10*(EX(q['water_face'][0])-EX(q['water_face'][-1])+sum((EX(v)-EX(z)for v,z in zip(q['water_in'],q['water_out'])),D(0)))
    assert abs(10*(EX(q['water_face'][0])+EX(ports[3])))<=ML and s['phase_mass_balance']==b['phase_mass_balance']
   u0,u1=energy(q,b),energy(q,s);interval=u1-u0-qe;origin=u1-b['energy_origin']-full_e-qe;wm=mass(q,s)-b['mass_origin']-full_m-qm
   expected_full=[full_e,full_m,qe,qm,full_e+qe,full_m+qm,interval,origin,wm];assert max(abs(v-z)for v,z in zip(row['full'],expected_full))<D('1e-23')
   assert abs(s['energy_exterior']-b['energy_exterior']-owner_qe)<D('1e-23')and abs(s['mass_exterior']-b['mass_exterior']-owner_qm)<D('1e-25')
   assert abs(interval)<=EL and abs(origin)<=EL and abs(wm)<=ML and abs(mass(q,s)-mass(q,b)-qm)<=ML
   assert abs(energy(q,s)-s['energy_origin']-s['energy_exterior'])<=EL and abs(mass(q,s)-s['mass_origin']-s['mass_exterior'])<=ML
   full_e+=qe;full_m+=qm;maxwhole=max(maxwhole,abs(origin));maxinterval=max(maxinterval,abs(interval));maxmass=max(maxmass,abs(wm));witness.append(dict(step=i,kind=row['kind'],day=row['day'],dt=dt,origin_energy_J_cm2=str(origin),interval_energy_J_cm2=str(interval),origin_mass_kg_m2=str(wm),full_energy=str(full_e),full_mass=str(full_m),state_sha256=H(row['body'])))
  assert kinds[1]>1 and kinds[2]==1 and kinds[3]>0;bare_witness,maxbare=bare_parents(hr,rows)
  h1,n1,m1=checkpoint(hot/'accepted-column-1-day-1.zip',identity,binding);h2,n2,m2=checkpoint(hot/'accepted-column-1-day-2.zip',identity,binding);c2,nc,mc=checkpoint(cold/'accepted-column-1-day-2.zip',identity,binding)
  for n in ['result.end','macro.bin']:assert h2[n]==c2[n]
  for packet in [n1,n2,nc]:
   s=packet['state'];row=rows[s['steps']];last=copy.deepcopy(row['state']);assert abs(EX(last['clock'])-EX(s['clock']))<=EX((s['steps']+1)*math.ulp(s['clock']));last['clock']=s['clock'];assert same(last,s)
   assert max(abs(v-z)for v,z in zip([packet['full_energy'],packet['full_mass']],row['full'][4:6]))<D('1e-28')and abs(energy(row['q'],s)-s['energy_origin']-packet['full_energy'])<=EL and abs(mass(row['q'],s)-s['mass_origin']-packet['full_mass'])<=ML
  assert list(cold_rows)==list(range(n1['state']['steps']+1,len(rows)+1))
  for i,row in cold_rows.items():assert same(row,rows[i])
  cold_phase=phases(cr)if(cr/'energy52-phase-parents.txt').exists()else[]
  for v in cold_phase:assert(v['step'],v['stage'],tuple(v['context']),tuple(v['values']),H(v['body']))in fingerprints
  for v in soils(cr):assert any(z['step']==v['step']and z['stage']==v['stage']and same(z['q'],v['q'])and same(z['r'],v['r'])for z in sp)
  cold_bare,_=bare_parents(cr,cold_rows)
  at=[i for i in range(len(before))if before.startswith(b'S5TE5201',i)];assert len(at)==2;embedded=[]
  for off in at:count=struct.unpack_from('<i',before,off-4)[0];embedded.append(owner(before[off:off+8*count],identity))
  assert embedded[0]['steps']==0 and embedded[1]['steps']==1 and same(embedded[1],rows[1]['state'])
  assert(hr/'energy52-probe-result.txt').read_text().split()==['REAL_REFUSAL_AND_NO_RESTORE_RETRY_EXACT','2','5224','5103','3306'];full=(hr/'energy52-probe-full.bin').read_bytes();assert len(full)==64 and full[:32]==full[32:]
 result=dict(status='E52_ACTUAL_WATER_PARTIAL_TERMINAL_BARE_FIXED_ORIGIN_TRUE_FULL_ENERGY_ALL_CELLS_ACTUAL_PARENTS_REFUSAL_RETRY_AND_FULL_NATIVE_COLD_PASS',actual_reader_source=scope['actual_source'],actual_build_and_execution_source=meta['actual_source'],actual_binary_build_source=meta.get('actual_reused_binary_build_source',meta['actual_source']),compiler_sha256=meta['compiler_sha256'],actual_intervals=len(rows),actual_cold_intervals=len(cold_rows),branch_counts=kinds,actual_hot_phase_parents=len(pp),actual_hot_soil_parents=len(sp),actual_hot_bare_parents=len(bare_witness),actual_cold_bare_parents=len(cold_bare),maximum_cell_J_cm2=str(maxcell),maximum_interval_J_cm2=str(maxinterval),maximum_full_origin_J_cm2=str(maxwhole),maximum_origin_mass_kg_m2=str(maxmass),maximum_bare_full_external_J_cm2=str(maxbare),native_state_coverage=coverage(),full_original_native_files={n:dict(bytes=len(h2[n]),sha256=H(h2[n]))for n in ['result.end','macro.bin']},refusal_snapshot=dict(bytes=len(before),sha256=H(before),full_accepted_pending_primary_and_original_public_thermal_bytes_exact=True),all_cold_state_and_actual_parent_bytes_exact=True,all_15_primary_components_preserved=True,manufactured_scope_not_historical_or_field_parameters=True,original_B1_default_unchanged=True,original_B1_numerical_defect_established=False,universal_private_water_crop_rollback_qualified=False,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',witness=witness,phase_witness=phase_witness,bare_witness=bare_witness,old_original_periods_reexecuted=0,model_executions=0,compiler_executions=0,excluded_pair_actual_selections=0)
 output.write_bytes((json.dumps(result,indent=2,ensure_ascii=True)+'\n').encode());print({k:v for k,v in result.items()if k not in ['witness','phase_witness','bare_witness']});return result
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['bundle','hot','cold','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();read(a.bundle,a.hot,a.cold,a.output)
