"""Independent 100-digit combined-origin, every new bare parent and cold audit."""
import argparse,copy,hashlib,json,pathlib,struct,sys
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy49.source import check,git
from tests.nomacro_energy48.reference import cell
from tests.nomacro_energy39.reference import stock,exterior,atmosphere,EX
from tests.nomacro_energy45.reference import fixed,skin,optical,joint_reference,solve_dense,exterior_without_skin
from tests.nomacro_energy46.reference import full
from tests.nomacro_energy33.reference import Record,inventory
from app.soil_energy08.protocol import read_request,read_result
H=lambda b:hashlib.sha256(b).hexdigest();LIMIT=D('1e-9');MASS=D('1e-12')
def quad(b):
 w=int.from_bytes(b,'little');s=-1 if w>>127 else 1;e=(w>>112)&32767;f=w%(2**112);assert e!=32767
 return D(s)*(D(f) if not e else D(2**112+f))*D(2)**((1-16383-112)if not e else(e-16383-112))
def owned(body):
 assert len(body)%8==0;at=0
 def raw(n):
  nonlocal at
  b=body[at:at+8*n];assert len(b)==8*n;at+=8*n;return b
 def i():return struct.unpack('<q',raw(1))[0]
 def d():return struct.unpack('<d',raw(1))[0]
 def array():
  flag=i();assert flag in [0,1]
  if not flag:return None
  n=i();assert n==2;return list(struct.unpack('<2d',raw(n)))
 def blob():
  n=i();assert 0<=n<=100000;return raw(n)
 assert raw(1)==b'S5PB4901'and i()==1 and i()==2
 ready,bare=i(),i();identity=raw(8).decode('ascii');steps,phase_steps,bare_steps,kind=[i()for _ in range(4)];clock=d();water=array();t=array();lastwater=array();phase=[d()for _ in range(3)];available=i();orig,ext,wm,we=[quad(raw(2))for _ in range(4)];pc,bc=blob(),blob();assert at==len(body)
 if bc:
  assert bc[:8]==b'S5TW4701';assert struct.unpack_from('<4q',bc,8)==(1,2,1,bare_steps);assert struct.unpack_from('<d',bc,40)[0]==clock and bc[48:112].decode('ascii')==identity
  bo,be,bw,bwe,vap=[quad(bc[112+16*j:128+16*j])for j in range(5)]
  assert struct.unpack_from('<2q2d2q2d',bc,192)==(1,2,*water,1,2,*t)
  bare_prefix=dict(origin=bo,exterior=be,water_origin=bw,water_exterior=bwe,vapor=vap)
 else:bare_prefix=None
 return dict(ready=ready,bare=bare,identity=identity,steps=steps,phase_steps=phase_steps,bare_steps=bare_steps,kind=kind,clock=clock,water=water,temperature=t,lastwater=lastwater,phase=phase,available=available,origin=orig,exterior=ext,water_origin=wm,water_exterior=we,phase_cache=pc,bare_prefix=bare_prefix)
def read(trial,component,fixture,output):
 scope=check();execution=json.loads((trial/'EXECUTION.json').read_bytes());assert execution['status']=='CURRENT_SHARED_OWNER_AND_FRESH_WORKER_WORDS_PASS_NOT_INDEPENDENTLY_QUALIFIED';report=component.parent/'COMPONENT_INDEPENDENT.json';report=report if report.exists()else component.parent/'INDEPENDENT_O0_V1.json';prior=json.loads(report.read_bytes());assert prior['positive_cases']==2 and prior['negative_cases']==8;fm=json.loads((fixture/'FIXTURE.json').read_bytes());assert H((component/'STDOUT.txt').read_bytes())==fm['original_stdout_sha256'];original=(component/'CASE49-1-observed.bin').read_bytes();assert H(original)==fm['fixtures'][0]['original_GNU_sha256'];assert(trial/'continuous/OWNED_PHASE_GNU.bin').read_bytes()==original;assert(trial/'continuous/OWNED_PHASE_CACHE.bin').read_bytes()==(fixture/'CACHE49-1.bin').read_bytes();phase=Record(original).result()
 for s in ['src/process/mod_terminal_liquid_soil49.f90','src/process/mod_soil_energy08.f90','src/process/mod_open_water_phase33.f90','src/process/mod_pure_water_phase31.f90']:
  assert git('cat-file','blob','HEAD:'+s)==git('cat-file','blob',prior['original_actual_build_source']+':'+s)
 a=dict(shortwave=18000.,longwave=25920.,seconds=86.4,albedo=.15,emissivity=.98,sigma=5.67e-8,air_contact=432.,air_t=15.)
 af=dict(shortwave_J_m2=18000.,LWdown_J_m2=25920.,duration_s=86.4,albedo=.15,emissivity=.98,sigma=5.67e-8,air_contact_J_m2_K=432.,Tair_C=15.,soil_contact_J_cm2_K=1e-5,rain_cm=0.,rain_C=0.,evaporation_cm=0.,runoff_cm=0.)
 w=dict(radiation=0.,air_contact=432./10000,air_temperature=15.,soil_contact=1e-5,rain=0.,rain_temperature=0.,evaporation=0.,runoff=0.)
 with localcontext()as ctx:
  ctx.prec=100;states={name:owned((trial/'continuous'/name).read_bytes())for name in ['SEED.bin','PHASE_COLD.bin','AFTER_REFUSAL.bin','BARE_DIRECT.bin','BARE_RETRY.bin','BARE_COLD_ROUNDTRIP.bin']};seed=states['SEED.bin'];first=states['PHASE_COLD.bin'];last=states['BARE_DIRECT.bin'];assert all(s['identity']==execution['context_identity']for s in states.values());assert seed['steps']==seed['phase_steps']==seed['bare_steps']==0 and seed['available']==1;assert first['steps']==first['phase_steps']==1 and first['bare_steps']==0 and first['bare']==1 and not first['available'];assert last['steps']==2 and last['phase_steps']==last['bare_steps']==1 and last['bare']==1 and not last['available'];assert first['phase_cache']==last['phase_cache']==(fixture/'CACHE49-1.bin').read_bytes();assert first['phase']==last['phase']==[0.,0.,0.]
  for x,y in [('PHASE_COLD.bin','AFTER_REFUSAL.bin'),('BARE_DIRECT.bin','BARE_RETRY.bin'),('BARE_DIRECT.bin','BARE_COLD_ROUNDTRIP.bin')]:assert(trial/'continuous'/x).read_bytes()==(trial/'continuous'/y).read_bytes()
  for name in ['BARE_DIRECT.bin','BARE_COLD_ROUNDTRIP.bin']:assert(trial/'continuous'/name).read_bytes()==(trial/'resume'/name).read_bytes()
  expected_phase_calls=prior['reports'][0]['actual_soil_calls']+prior['reports'][0]['actual_phase_calls'];lines=iter((trial/'continuous/STDOUT.txt').read_text().splitlines());assert next(lines).split()==['ACTUAL_PHASE','0','0',str(expected_phase_calls),'T'];reports=[];external=D(0);waterext=D(0);maximum=D(0);maximumcell=D(0);requests={};origin=None;water_origin=None
  for label,state in [('PHASE',first),('BARE',last)]:
   if label=='BARE':h=next(lines).split();assert h[0]=='ACTUAL_BARE' and h[1:3]==['0','0']and h[-1]=='T';bare_calls=int(h[3])
   budget=next(lines).split();assert budget[:2]==['OWNED_BUDGET',label] and len(budget)==7;observed=list(map(D,budget[2:]));q=read_request(lines);requests[label]=q
   if origin is None:origin=stock(q,q['water0'],q['temperature0'])+inventory(seed['phase'],2100)/10000;water_origin=10*sum((EX(d)*EX(v)for d,v in zip(q['dz'],q['water0'])),D(0))+EX(.001)
   assert abs(seed['origin']-origin)<D('1e-28') and abs(seed['water_origin']-water_origin)<D('1e-28')
   if label=='PHASE':
    soil=read_result(lines,2);ts=EX(phase['heated'][2]);actual=copy.deepcopy(q);actual['contact'][0]=1e-5;actual['contact_t'][0]=float(ts);actual['contact_available'][0]=True;actual['water_boundary_t'][0]=float(ts);actual['water_boundary_available'][0]=True;qa,parts=atmosphere(a,ts);vapor=EX(phase['vapor_export'])*(2501000+1819*EX(phase['vapor_export_t']));drain=EX(phase['liquid_export'])*4180*EX(phase['liquid_export_t']);received=EX(q['water_cp'])*EX(q['water_face'][0])*ts;outer=exterior(actual,soil['temperature'])-received+(qa-vapor)/10000;delta=stock(q,q['water1'],soil['temperature'])-stock(q,q['water0'],q['temperature0'])-inventory(seed['phase'],2100)/10000;wx=10*(-EX(q['water_face'][-1])+sum((EX(i)-EX(o)for i,o in zip(q['water_in'],q['water_out'])),D(0)))-EX(phase['vapor_export']);assert abs(state['bare_prefix']['origin']-stock(q,q['water1'],soil['temperature']))<D('1e-28') and state['bare_prefix']['exterior']==0
   else:
    tsrow=next(lines).split();assert tsrow[0]=='BARE_SKIN';ts=EX(float(tsrow[1]));soil=read_result(lines,2);actual=fixed(q,w,ts);delta,outer,gap,parts,air=full(q,w,af,soil['temperature'],ts);wx=D(0);ideal=joint_reference(q,af);err=max(abs(D(x)-EX(y))for x,y in zip(ideal['temperature'],[*soil['temperature'],float(ts)]));assert err<D('1e-8')
   maximumcell=max(maximumcell,cell(actual,soil));assert soil['temperature']==state['temperature'];external+=outer;waterext+=wx;prefix=stock(q,state['water'],state['temperature'])-origin-external;wm=10*sum((EX(d)*EX(v)for d,v in zip(q['dz'],state['water'])),D(0))-water_origin-waterext;true=[delta-outer,prefix,wm,outer,wx];assert max(abs(true[0]),abs(prefix))<=LIMIT and abs(wm)<=MASS;assert all(abs(x-y)<D('1e-25')for x,y in zip(observed,true)),(observed,true);assert abs(state['origin']-origin)<D('1e-28')and abs(state['exterior']-external)<D('1e-28');assert abs(state['water_origin']-water_origin)<D('1e-28')and abs(state['water_exterior']-waterext)<D('1e-28');maximum=max(maximum,abs(prefix));reports.append(dict(mode=label,full_external_J_cm2=str(delta-outer),full_combined_origin_J_cm2=str(prefix),water_origin_kg_m2=str(wm),actual_all_exterior_ports_J_cm2=str(outer)))
  h=next(lines).split();assert h==['ACTUAL_REFUSAL','4924','4704','4504','2','F'];negatives=[]
  for i in range(1,20):h=next(lines).split();assert h[0]=='CODEC_NEGATIVE' and int(h[1])==i and int(h[2])!=0;negatives.append(dict(case=i,status=int(h[2])))
  assert next(lines).split()==['OWNED49_LOCAL_COMPOSITION_PASS_BOUNDED_NOT_GLOBAL'] and next(lines,None)is None
  parents=[];counts={0:0,1:0,2:0};rows=iter((trial/'continuous/BARE_PARENTS.txt').read_text().splitlines());serial=0
  for line in rows:
   h=line.split();assert h[0]=='ACTUAL_BARE_PARENT' and len(h)==6;serial+=1;assert int(h[1])==serial;stage,status=int(h[2]),int(h[3]);produced=h[4]=='T';x=EX(float(h[5]));counts[stage]+=1;f=next(rows).split();assert f[0]=='FORCING'and f[9:]==['T']*4;fw=dict(zip(w,map(float,f[1:9])));q=read_request(rows);assert q==requests['BARE'];aa=dict(af,shortwave_J_m2=10000000.)if stage==1 else af;parts=optical(aa,x);assert abs(EX(fw['radiation'])-(sum(parts[:2])-parts[2])/10000)<LIMIT/16
   if produced:
    assert status==0;b=next(rows).split();assert b[0]=='BARE';ts=EX(float(b[1]));actual=read_request(rows);soil=read_result(rows,2);assert actual==fixed(q,fw,ts);maximumcell=max(maximumcell,cell(actual,soil));freshskin=skin(q,fw,list(map(EX,soil['temperature'])),ts);dense=solve_dense(q,fw);error=max(abs(v-EX(o))for v,o in zip(dense,[*soil['temperature'],float(ts)]));assert error<D('1e-10');assert abs(freshskin)<=LIMIT;fullgap=stock(q,q['water1'],soil['temperature'])-stock(q,q['water0'],q['temperature0'])-exterior_without_skin(q,soil['temperature'])-EX(fw['radiation'])-EX(fw['air_contact'])*(EX(fw['air_temperature'])-ts);assert abs(fullgap)<=LIMIT and abs(EX(float(b[8]))-fullgap)<LIMIT/16
    if stage==1:assert ts>x and ts>50
   else:
    assert status==6 and stage!=1;ideal=solve_dense(q,fw);assert min(ideal)<0
   parents.append(dict(ordinal=serial,stage=stage,status=status,produced=produced))
  assert counts[0]==counts[2]==bare_calls and counts[1]==2
  for name in ['BARE_PARENTS.txt']:assert(trial/'continuous'/name).read_bytes().startswith((trial/'resume'/name).read_bytes())
  result=dict(status='INDEPENDENT_100_DIGIT_SHARED_ORIGIN_PHASE_TO_BARE_ALL_NEW_PARENTS_COLD_REAL_REFUSAL_AND_RETRY_PASS',actual_reader_source=scope['actual_source'],actual_execution_source=execution['actual_execution_source'],actual_build_source=execution['actual_build_source'],original_component_actual_source=prior['original_actual_build_source'],original_component_reader=prior['actual_reader_source'],component_parent_proof_reused_unmodified=True,complete_phase_cache_exact_to_original_GNU_and_word_fixture=True,actual_old_component_soil_parents_reused=prior['actual_soil_parents'],actual_old_component_phase_parents_reused=prior['actual_phase_parents'],new_bare_parents=serial,new_bare_parent_counts=counts,new_bare_parents_roles=parents,maximum_new_cell_J_cm2=str(maximumcell),maximum_shared_full_origin_J_cm2=str(maximum),reports=reports,typed_codec_negatives=negatives,fresh_worker_complete_words_exact=True,genuine_post_acceptance_refusal=True,valid_retry_without_owned_restore_exact=True,native_four_contexts_qualified=False,actual_original_water_transition_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',model_calls=0,compiler_calls=0,original_periods_repeated=0,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items()if k not in ['new_bare_parents_roles','typed_codec_negatives','reports']});return result
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['trial','component','fixture','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();read(a.trial,a.component,a.fixture,a.output)
