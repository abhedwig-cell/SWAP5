"""Independent exact caloric ports and100-digit leaf/phase composition; no models."""
import argparse,json,math,struct
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science75.read_cold75 import binary64,quads,quad
from tests.nomacro_science89.build_leaf89 import R,scope
from tests.nomacro_science89.retained_roots89 import RetainedRoots89,physical
EL=F(1,10**5);ML=F(1,10**12);PRODUCER='4690deb06c0070f77fee619174f739eb200b3064'
REQUEST_MAGIC=0x5335435251303839;RESULT_MAGIC=0x5335435253303839
def words(body):
 assert len(body)%8==0;return list(struct.unpack('<'+'Q'*(len(body)//8),body))
def floats(w):return [struct.unpack('<d',struct.pack('<Q',v))[0] for v in w]
def rational(w):
 v=floats(w);assert all(map(math.isfinite,v));return list(map(F,v))
def request(body):
 w=words(body);assert w[:3]==[REQUEST_MAGIC,1,2] and w[3]==len(w)-4 and len(w)>=23
 flags=w[4:11];assert all(v in [0,1] for v in flags);sizes=[v if v<2**63 else v-2**64 for v in w[11:15]];assert all(-1<=v<=256 for v in sizes)
 at=23;arrays=[]
 for count in sizes[:3]:arrays.append(None if count==-1 else w[at:at+count]);at+=max(0,count)
 phase=None if sizes[3]==-1 else w[at:at+sizes[3]];at+=max(0,sizes[3]);assert at==len(w)
 if phase is not None:assert all(v in [0,1] for v in phase)
 return dict(words=w,flags=flags,sizes=sizes,scalar=w[15:23],root=arrays[0],soil=arrays[1],donor=arrays[2],phase=phase)
def result(body):
 w=words(body);assert len(w)==22 and w[:4]==[RESULT_MAGIC,1,2,18]
 assert all(v in [0,1] for v in w[6:11]+w[12:16])
 return dict(words=w,status=w[4],parent_status=w[5],produced=w[6],complete=w[7],warm=w[8],whole_crop=w[9],whole_swap=w[10],leaf_words=w[11:],leaf_values=rational(w[16:]))
def limit(maxima,name,value,bound):
 value=abs(value);assert value<=bound,(name,float(value),float(bound));maxima[name]=max(maxima.get(name,F(0)),value)
def leaf_balance(req,res):
 assert req['flags']==[1,1,1,1,1,0,1] and req['sizes']==[2]*4 and req['phase']==[1,1]
 assert res['words'][4:8]==[0,0,1,1] and res['words'][9:16]==[0,0,0,1,1,0,0]
 q,hair,ta,evap,tlo,thi,dlo,dhi=rational(req['scalar']);x=rational(req['root']);soil=rational(req['soil']);donors=rational(req['donor'])
 assert [tlo,thi,dlo,dhi]==list(map(F,[0,50,-20,20])) and all(dlo<=v<=dhi for v in donors) and all(0<=a<=b for a,b in zip(x,soil))
 assert bool(res['warm'])==all(tlo<=v<=thi for v in donors)
 assert hair>=0 and evap>=0
 maximum={};mass=sum(x)-evap;scale=sum(x)+evap
 limit(maximum,'leaf_native_mass_cm',mass,min(F(1,10**10),128*F(2)**-52*max(F(float.fromhex('0x1p-1022')),scale)))
 limit(maximum,'leaf_water_mass_kg_m2',10*mass,ML/16)
 t,root_out,air_out,vapor_out,mass_out,residual_out=res['leaf_values'];assert tlo<=t<=thi
 root=F(4.18)*sum(a*b for a,b in zip(x,donors));air=hair*(ta-t);vapor=evap*(2501+F(1.819)*t);residual=q+air+root-vapor
 for name,published,independent in [('root',root_out,root),('air',air_out,air),('vapor',vapor_out,vapor),('residual',residual_out,residual)]:limit(maximum,'leaf_actual_'+name+'_J_m2',10000*(published-independent),EL/1024)
 limit(maximum,'leaf_actual_mass_report_kg_m2',10*(mass_out-mass),ML/16)
 limit(maximum,'leaf_complete_energy_J_m2',10000*residual,EL/1024)
 with localcontext() as ctx:
  ctx.prec=100;dd=lambda v:D(v.numerator)/D(v.denominator)
  qd,hd,tad,ed=map(dd,[q,hair,ta,evap]);rd=D.from_float(4.18)*sum(dd(a)*dd(b) for a,b in zip(x,donors));lo,hi=dd(tlo),dd(thi)
  balance=lambda z:qd+hd*(tad-z)+rd-ed*(D(2501)+D.from_float(1.819)*z)
  assert hd+D.from_float(1.819)*ed>0 and balance(lo)>=0 and balance(hi)<=0
  for _ in range(500):
   if float(lo)==float(hi):break
   mid=(lo+hi)/2
   if balance(mid)>0:lo=mid
   else:hi=mid
  assert float(lo)==float(hi)==float(t),'Independent100digit monotone leaf bracket disagrees with actual published binary64'
 return dict(maxima=maximum,temperature=t,root_enthalpy_J_m2=10000*root,leaf_own_exterior_J_m2=10000*(q+air-vapor),transpiration_kg_m2=10*evap,root_cm=x,donor_temperature=donors)

def soil_leaf_balance(case,leaf,cumulative):
 row=case['row'];m={};h=lambda p,t:[4180*t,2100*t-333580,1005*t][p]
 def rv(key,n):
  v=binary64(row[key]);assert len(v)==n;return v
 def qv(key,n):
  v=quads(row[key]);assert len(v)==n;return v
 t0=rv('T0',2);t1=rv('T1',2);m0=rv('CALORIC_M0',6);m1=rv('CALORIC_M1',6);solid=rv('CALORIC_SOLID',2);assert solid==[F(10000)]*2
 root=case['root'];assert t1==leaf['donor_temperature'] and len(root)==2
 assert all(m1[3*j]>root[j] for j in range(2))
 for j in range(2):limit(m,'actual_root_mass_unit_binding_kg_m2',10*leaf['root_cm'][j]-root[j],ML/16)
 limit(m,'actual_root_transpiration_unit_binding_kg_m2',leaf['transpiration_kg_m2']-sum(root),ML/16)
 sin=rv('CALORIC_SOURCE_IN',6);sout=rv('CALORIC_SOURCE_OUT',6);st=rv('CALORIC_SOURCE_T',6);heat=rv('CALORIC_HEAT',2);conduction=rv('CALORIC_CONDUCTION',3);face=rv('FACE',3)
 assert heat==[F([500,-200,300][case['binding']['step']-1])]*2 and conduction[2]==face[2]==0
 assert sin[0::3]==sin[1::3]==sout[1::3]==[F(0)]*2 and sout[0::3]==root
 th0=rv('THETA0',2);th1=rv('THETA1',2);ref0=rv('REFERENCE0',2);ref1=rv('REFERENCE1',2);head0=rv('HEAD0',2);head1=rv('HEAD1',2)
 for j in range(2):
  for theta,t,ref,head,masses in [(th0[j],t0[j],ref0[j],head0[j],m0),(th1[j],t1[j],ref1[j],head1[j],m1)]:
   p=physical(theta,t,ref,head)
   for channel in range(3):limit(m,'unchanged_independent100digit_phase_mass_kg_m2',p['masses'][channel]-masses[3*j+channel],ML/16)
 stock0=[solid[j]*t0[j]+sum(m0[3*j+p]*h(p,t0[j]) for p in range(3)) for j in range(2)];stock1=[solid[j]*t1[j]+sum(m1[3*j+p]*h(p,t1[j]) for p in range(3)) for j in range(2)]
 bs,as_=case['bs'],case['as_'];skin0=rational(list(bs[24:27]));skin1=rational(list(as_[24:27]));assert skin0[1]==skin1[1]==0 and skin0[0]>0 and skin1[0]>0
 skin_t=rv('SKIN_T',1)[0];assert skin_t==skin1[2] and 0<skin_t<=20
 skin_energy0=skin0[0]*4180*skin0[2];skin_energy1=skin1[0]*4180*skin1[2]
 liquid_faces=[face[0]*4180*skin_t,face[1]*4180*(t1[0] if face[1]>0 else t1[1]),F(0)]
 for j in range(2):
  net=liquid_faces[j]-liquid_faces[j+1]+conduction[j]-conduction[j+1]+heat[j]+sum(sin[3*j+p]*h(p,st[3*j+p])-sout[3*j+p]*h(p,t1[j]) for p in range(3))
  limit(m,'unchanged_every_soil_cell_energy_J_m2',stock1[j]-stock0[j]-net,EL)
 rain,infil,bare,pond_vapor,runoff=rv('ACTUAL_SURFACE_MASS',7)[2:];assert bare==0 and infil==face[0]
 seconds=(case['av'](4)-case['bv'](4))*86400;assert qv('ACTUAL_DURATION_SECONDS',1)==[seconds]
 forcing=rv('ATMOSPHERE_FORCING',3);rates=rv('ATMOSPHERE_RATES_W_M2',2);assert rates==[F([1.,2.,.5][case['binding']['step']-1]),F(310)]
 assert forcing==[F(float(rates[0]*seconds)),F(float(rates[1]*seconds)),F(0)]
 atmosphere=(1-F(.2))*forcing[0]+F(.95)*forcing[1]-F(.95)*F(5.670374419e-8)*F(float(seconds))*(skin_t+F(27315,100))**4+F(float(5*seconds))*(forcing[2]-skin_t)
 limit(m,'unchanged_actual_atmosphere_energy_J_m2',atmosphere-qv('ATMOSPHERE_HEAT',1)[0],EL/1024)
 rain_t=rv('RAIN_TEMPERATURE',1)[0];assert rain_t==10
 rain_heat=rain*4180*rain_t;vapor_heat=pond_vapor*(2501000+1819*skin_t);runoff_heat=runoff*4180*skin_t
 contact=qv('SKIN_CONTACT',1)[0];assert contact==conduction[0]
 limit(m,'unchanged_liquid_skin_energy_J_m2',skin_energy1-skin_energy0-rain_heat+liquid_faces[0]+runoff_heat+vapor_heat-atmosphere+contact,EL/1024)
 root_heat=sum(root[j]*4180*t1[j] for j in range(2));gas_energy=sum(sin[3*j+2]*1005*st[3*j+2]-sout[3*j+2]*1005*t1[j] for j in range(2))
 limit(m,'actual_signed_root_enthalpy_unit_binding_J_m2',leaf['root_enthalpy_J_m2']-root_heat,EL/1024)
 without_root=atmosphere+rain_heat-vapor_heat-runoff_heat+sum(heat)+gas_energy
 old_exterior=without_root-root_heat;combo_exterior=without_root+leaf['leaf_own_exterior_J_m2']
 origins=qv('GLOBAL_ORIGINS',3);old0=qv('GLOBAL_EXTERIOR0',3);old1=qv('GLOBAL_EXTERIOR1',3)
 assert origins==[quad(as_,11+2*p) for p in range(3)] and old1==[quad(as_,17+2*p) for p in range(3)] and old0==[quad(bs,17+2*p) for p in range(3)]
 limit(m,'unchanged_actual_soil_skin_exterior_J_m2',old1[0]-old0[0]-old_exterior,EL/64)
 energy0=sum(stock0)+skin_energy0;energy1=sum(stock1)+skin_energy1
 limit(m,'complete_soil_skin_leaf_interval_energy_J_m2',energy1-energy0-combo_exterior,EL)
 if case['binding']['step']==1:
  cumulative.update(energy=F(0),water=F(0),gas=F(0),root_heat=F(0),leaf_own=F(0),origins=origins)
  limit(m,'unchanged_energy_origin_J_m2',energy0-origins[0],EL/64)
 else:assert cumulative['origins']==origins
 water_increment=rain-pond_vapor-runoff-leaf['transpiration_kg_m2'];gas_increment=sum(sin[2::3])-sum(sout[2::3])
 cumulative['energy']+=combo_exterior;cumulative['water']+=water_increment;cumulative['gas']+=gas_increment;cumulative['root_heat']+=root_heat;cumulative['leaf_own']+=leaf['leaf_own_exterior_J_m2']
 limit(m,'complete_fixed_origin_soil_skin_leaf_energy_J_m2',energy1-origins[0]-cumulative['energy'],EL)
 limit(m,'complete_fixed_origin_water_kg_m2',sum(m1[3*j]+m1[3*j+1] for j in range(2))+skin1[0]-origins[1]-cumulative['water'],ML)
 limit(m,'unchanged_fixed_origin_gas_kg_m2',sum(m1[2::3])-origins[2]-cumulative['gas'],ML)
 limit(m,'original_exterior_root_internal_cancellation_J_m2',old1[0]+cumulative['root_heat']+cumulative['leaf_own']-cumulative['energy'],EL/64)
 return dict(maxima=m,root_signed_enthalpy_J_m2=float(root_heat),combined_true_exterior_increment_J_m2=float(combo_exterior),combined_independent_fixed_origin_exterior_J_m2=float(cumulative['energy']),leaf_temperature_C=float(leaf['temperature']))

def inventory(directory):
 files={}
 for p in directory.rglob('*'):
  assert not p.is_symlink()
  if p.is_file():files[p.relative_to(directory).as_posix()]=H(p.read_bytes())
 return files
def main(directory,output):
 actor=scope();original_inventory=inventory(directory);b=json.loads((directory/'BUILD.json').read_bytes());native=b.get('native_actor',False)
 assert b['status']==('NATIVE89_' if native else 'LOCAL89_')+'COLD_ROOT_WARM_DRY_LEAF_EXECUTED_INDEPENDENT_FULL_ENERGY_READ_PENDING'
 assert b['actual_source']==(actor if native else PRODUCER) and b['actual_compiles']==3 and b['actual_links']==b['actual_model_processes']==1
 assert b['actual_new_leaf_calls']==73 and b['actual_old_leaf_calls']==7 and b['actual_refusals']==b['exact_direct_retries']==33 and b['new_soil_skin_heat_periods']==0
 assert {p:H(v) for p,v in blobs(actor,b['source_sha256']).items()}==b['source_sha256']=={p:H(v) for p,v in blobs(b['actual_source'],b['source_sha256']).items()}
 assert H((directory/'cold_root_leaf89.exe').read_bytes())==b['executable_sha256']
 assert [e['kind'] for e in b['events']]==['compile_0','compile_1','compile_2','link','model']
 for event in b['events']:
  assert event['returncode']==0
  for stream in ['stdout','stderr']:assert H((directory/(event['kind']+'.'+stream)).read_bytes())==event[stream+'_sha256']
 lines=(directory/'model.stdout').read_text().splitlines();assert [int(s.split()[1]) for s in lines if s.startswith('ACTUAL_NEW_LEAF_CALL ')]==list(range(1,74))
 assert [int(s.split()[1]) for s in lines if s.startswith('ACTUAL_OLD_WARM_LEAF_CALL ')]==list(range(1,8)) and lines[-2].split()==['ACTUAL89_COUNTS','73','7','33','33','6','1']
 assert len(list(directory.glob('*.bin')))==161
 path='tests/nomacro_science89/ROOT_PACKET_BINDINGS_V1.json';bindings_body=git('show',actor+':'+path);assert bindings_body==git('show',b['actual_source']+':'+path);bindings=json.loads(bindings_body)
 context=b['input_context'];source=bindings['contexts'][context];raw=(directory/'INPUT89.bin').read_bytes();assert H(raw)==source['sha256']==b['input_sha256'] and raw==git('show',actor+':'+source['path'])==git('show',b['actual_source']+':'+source['path'])
 w=words(raw);assert len(w)==76 and w[:4]==[0x533543524c303839,1,2,6]
 roots=RetainedRoots89(context,bindings);maxima={};rows=[];cumulative={}
 for index in range(6):
  stem='case'+str(index+1);before=(directory/(stem+'-before.bin')).read_bytes();after=(directory/(stem+'-after.bin')).read_bytes();assert before==after
  req=request(before);res=result((directory/(stem+'-result.bin')).read_bytes());leaf=leaf_balance(req,res);case=roots.case(index)
  at=4+12*index;v=rational(w[at+2:at+12]);assert w[at:at+2]==[case['binding']['scenario_id'],case['binding']['step']]
  assert v[:2]==case['root'] and v[4:6]==case['temp'] and v[7:]==list(map(F,[.1,.01,15]))
  assert rational(req['root'])==rational(req['soil'])==v[2:4] and rational(req['donor'])==v[4:6] and rational(req['scalar'])[:4]==[v[7],v[8],v[9],v[6]]
  legacy=words((directory/(stem+'-legacy.bin')).read_bytes());assert len(legacy)==11
  if any(t<0 for t in case['temp']):assert legacy==[1902,0,0,0,0]+[0]*6 and res['warm']==0
  else:assert legacy==res['leaf_words'] and res['warm']==1
  combined=soil_leaf_balance(case,leaf,cumulative)
  for group in [leaf['maxima'],combined['maxima']]:
   for k,value in group.items():maxima[k]=max(maxima.get(k,F(0)),value)
  rows.append(dict(scenario=case['binding']['scenario'],step=case['binding']['step'],actual_old_correct_domain_status=legacy[0],actual_new_legacy_warm_delegation=bool(res['warm']),original_root_mass_kg_m2=list(map(float,case['root'])),actual_root_donor_temperature_C=list(map(float,case['temp'])),original_before_sha256=H(case['before']),original_accepted_sha256=H(case['after']),**{k:v for k,v in combined.items() if k!='maxima'}))
 # Actual negative request semantics are checked separately from unchanged hashes.
 from tests.nomacro_science89.negative_requests89 import validate_negatives
 negative=validate_negatives(directory)
 warm_before=(directory/'warm-before.bin').read_bytes();assert warm_before==(directory/'warm-after.bin').read_bytes();warm=request(warm_before);wr=result((directory/'warm-result.bin').read_bytes());old=words((directory/'warm-legacy.bin').read_bytes());assert wr['warm']==1 and old==wr['leaf_words'];leaf_balance(warm,wr)
 expected=request((directory/'case1-before.bin').read_bytes());expected['words'][27:29]=[struct.unpack('<Q',struct.pack('<d',v))[0] for v in [10.,15.]];assert expected['words']==warm['words']
 assert original_inventory==inventory(directory) and actor==scope()
 r=dict(status='BOUNDED89_COLD_LIQUID_ROOT_WARM_DRY_LEAF_AND_RETAINED_SOIL_SKIN_COMPLETE_ENERGY_READ_PASS',actual_reader=actor,actual_producer=b['actual_source'],native_actor=native,optimization=b['optimization'],input_context=context,source_sha256=b['source_sha256'],original_input_sha256=H(raw),counts=dict(actual_root_leaf_cases=6,independent_soil_cells=12,actual_new_leaf_calls=73,actual_old_leaf_calls=7,actual_invalid_input_refusals=33,exact_direct_retry_images=33,exact_old_warm_result_preservation_pairs=1),maxima={k:float(v) for k,v in maxima.items()},rows=rows,negative_requests=negative,actual_prior_soil_skin_heat_periods_repeated=0,all_original_source_and_raw_bytes_unchanged=True,root_liquid_mass_and_signed_enthalpy_internal_once=True,bounded_retained_soil_skin_stateless_leaf_composition_qualified=True,persistent_joint_worker_qualified=False,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',production_B1_heat_defect_established=False,original_default_B1_heat_source_changed=False,universal_private_rollback_qualified=False,runtime_robustness_qualified=False,compiler_executions=0,model_executions=0,new_heat_periods=0,excluded_pair_actual_selections=0)
 if output is not None:
  assert not output.resolve().is_relative_to(R);body=(json.dumps(r,indent=2)+'\n').encode()
  if output.exists() and output.resolve().is_relative_to(directory.resolve()):assert output.read_bytes()==body
  else:output.write_bytes(body)
 print(r['status']);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
