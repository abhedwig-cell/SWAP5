"""Independent actual E43 nonzero-vapor pending snapshots and genuine E08 refusal."""
import argparse,contextlib,hashlib,io,json,pathlib,subprocess,sys,struct
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08.protocol import frames
from tests.nomacro_energy30.read_application import reference
from tests.nomacro_energy33.reference import Record,inventory,graph,near,qualify
from tests.nomacro_energy39.reference import atmosphere
from tests.nomacro_energy43.read_application import OpenStream
H=lambda b:hashlib.sha256(b).hexdigest();ex=D.from_float

def quad(body):
 value=int.from_bytes(body,'little');sign=-1 if value>>127 else 1;e=value>>112&32767;f=value&((1<<112)-1);assert e not in (0,32767) or value==0
 return D(0) if value==0 else D(sign)*D((1<<112)+f)*D(2)**(e-16383-112)
def owned(path):
 b=path.read_bytes();head=struct.Struct('<8s64sii4d');magic,binding,n,days,origin,clock,snow,liquid=head.unpack_from(b);assert magic==b'S5SE4301' and n==3 and days==0
 offset=head.size;ledgers=[quad(b[offset+i*16:offset+(i+1)*16]) for i in range(7)];offset+=112
 phase=list(struct.unpack_from('<3d',b,offset));offset+=24;known=struct.unpack_from('<i',b,offset)[0];offset+=4
 accepted_soil=list(struct.unpack_from('<'+str(2*n)+'d',b,offset));offset+=16*n
 pending,steps,active=struct.unpack_from('<iii',b,offset);offset+=12;work=list(struct.unpack_from('<3d',b,offset));offset+=24;wk=struct.unpack_from('<i',b,offset)[0];offset+=4
 quantities=[quad(b[offset+i*16:offset+(i+1)*16]) for i in range(5)];offset+=80
 physical=list(struct.unpack_from('<'+str(5+2*n)+'d',b,offset));offset+=8*(5+2*n)
 atmosphere_in,ve,vm=[quad(b[offset+i*16:offset+(i+1)*16]) for i in range(3)];offset+=48;rate=struct.unpack_from('<d',b,offset)[0];offset+=8;assert offset==len(b)
 assert pending==active==wk==known==1 and ledgers[4:]==[D(100),D(0),D(0)]
 assert phase==[0.,100.,-40.] and rate==.025 and origin==clock==1.5
 assert abs(ex(work[0])+ex(work[1])+vm-100)<=D('1e-12') and vm>0 and ve>0
 assert abs(physical[1]*10-sum(work[:2]))<=1e-12 and physical[2]*10==work[0]
 return dict(steps=steps,phase=work,elapsed=quantities[0],atmosphere=atmosphere_in,vapor_energy=ve,vapor_mass=vm,rate=rate)

def read(directory,output):
 direct=directory/'direct';retry=directory/'retry';fixture=json.loads((directory/'FIXTURE.json').read_bytes());assert not fixture['SWTILL1_SWBOTB9_selected'] and fixture['initial_ice_kg_m2']==100 and fixture['initial_phase_T_C']==-40 and fixture['actual_original_PEVA_cm_day']==.025
 for p in (direct,retry):
  assert json.loads((p/'EXECUTION.json').read_bytes())['returncode']==0
  assert (p/'UNWRAPPED_ORIGINAL_MUTATED.bin').read_bytes()!=(p/'THERMAL_BEFORE.bin').read_bytes()
 for a,b in [('THERMAL_BEFORE.bin','THERMAL_AFTER_REFUSAL.bin'),('INPUT_BEFORE.bin','INPUT_AFTER_REFUSAL.bin'),('BEFORE-owned.bin','AFTER_REFUSAL-owned.bin'),('BEFORE-daily-phase.bin','AFTER_REFUSAL-daily-phase.bin'),('BEFORE-complete-contact-cache.bin','AFTER_REFUSAL-complete-contact-cache.bin'),('BEFORE-cache-phase.bin','AFTER_REFUSAL-cache-phase.bin')]:assert (retry/a).read_bytes()==(retry/b).read_bytes()
 final={}
 for n in ['FINAL-owned.bin','FINAL-daily-phase.bin','FINAL-complete-contact-cache.bin','FINAL-cache-phase.bin','THERMAL_FINAL.bin','INPUT_FINAL.bin','energy08-trace.txt','energy43-contact-steps.txt','energy43-phase-intervals.bin','energy43-parent-soil.txt','energy43-parent-phase.bin','energy43-parent-initial.bin','energy43-parent-forcing.txt','energy43-parent-roles.txt']:
  a,b=(direct/n).read_bytes(),(retry/n).read_bytes();assert a==b;final[n]=dict(bytes=len(a),sha256=H(a))
 assert (retry/'TYPED_REFUSAL.txt').read_text().split()==['4202']
 result=(retry/'TEST_CONTACT_RESULT.txt').read_text().split();assert len(result)==8 and result[0]=='4202' and result[-1]=='F' and result[5]=='6'
 parents=list(frames(retry/'TEST_SOIL_PARENTS.txt'));assert len(parents)>=2 and parents[0][3]['produced'] and parents[0][3]['status']==0 and parents[-1][3]['status']==6 and not parents[-1][3]['produced'] and 'temperature' not in parents[-1][3]
 roles=[row.split() for row in (retry/'TEST_PARENT_ROLES.txt').read_text().splitlines()];assert all(len(row)==22 for row in roles)
 counts=[sum(int(row[0])==k for row in roles) for k in [0,1,2]];assert list(map(int,result[1:4]))==counts and counts[0]==1 and counts[1]==len(parents) and counts[2]>=1
 assert [int(r[0]) for r in roles][:3]==[0,1,2]
 maximum=D(0)
 with localcontext() as ctx:
  ctx.prec=100
  snapshot=owned(retry/'BEFORE-owned.bin');assert snapshot['steps']==1 and abs(snapshot['vapor_mass']-ex((10*.025)*.01))<=D('1e-12')
  final_owned=owned(retry/'FINAL-owned.bin');assert final_owned['steps']==2 and abs(final_owned['vapor_mass']-2*ex((10*.025)*.01))<=D('1e-12')
  for _,_,q,r in parents:
   assert q['contact'][0]==1000
   if r['produced']:
    observed=reference.solve(q,r['temperature']);res=max(abs(D(x)) for x in observed['cell_residual']);assert res<=D('1e-9');maximum=max(maximum,res)
   else:
    try:reference.solve(q)
    except ValueError as error:assert str(error)=='candidate outside liquid-only domain'
    else:raise AssertionError('independent reference accepted the negative-domain parent')
  accepted=list(frames(retry/'energy08-trace.txt'));assert len(accepted)==2
  contacts=(retry/'energy43-contact-steps.txt').read_text().splitlines();assert len(contacts)==2
  packets=OpenStream((retry/'energy43-phase-intervals.bin').read_bytes());before=[0.,100.,-40.];maxphase=D(0);maxwhole=D(0);vm_total=ve_total=qa_total=D(0)
  for index,((clock,dt,q,r),line) in enumerate(zip(accepted,contacts),1):
   assert clock==[1.5,1.51][index-1] and dt==.01 and r['produced']
   fresh=reference.solve(q,r['temperature']);res=max(abs(D(x)) for x in fresh['cell_residual']);assert res<=D('1e-9');maximum=max(maximum,res)
   h=line.split();assert len(h)==28 and h[:3]==['E43_CONTACT_STEP',str(index),'1'];v=list(map(float,h[3:]));assert v[:2]==[clock,dt] and v[2:5]==before
   after=v[5:8];k,t,Q,rounding,law,qa_report,s_report,l_report,o_report,h_report,atmos_law,vm,vt,drain,ve_report,mass_report,energy_report=v[8:]
   assert k==dt*.01==q['contact'][0] and t==q['contact_t'][0] and vm==(10*.025)*dt and drain==0
   f=dict(shortwave=14000000.*dt,longwave=25920000.*dt,albedo=.8,emissivity=.98,sigma=5.67e-8,air_contact=432000.*dt,seconds=86400.*dt,air_t=15.)
   qa,parts=atmosphere(f,ex(after[2]));used,_=atmosphere(f,ex(t))
   assert max(abs(ex(a)-b) for a,b in zip([s_report,l_report,o_report,h_report],parts))<=D('1e-5')/16
   physical=ex(k)*(ex(r['temperature'][0])-ex(t))*10000;ve=ex(vm)*(2501000+1819*ex(vt))
   phase_residual=inventory(after,2100)-inventory(before,2100)-physical-qa+ve
   law_residual=ex(k)*10000*(ex(after[2])-ex(t))-(qa-used)
   assert max(abs(phase_residual),abs(law_residual),abs(ex(Q)-physical),abs(ex(rounding)),abs(ex(law)-law_residual),abs(ex(qa_report)-qa),abs(ex(atmos_law)-(qa-used)),abs(ex(ve_report)-ve))<=D('1e-5')
   packet=packets.result();assert packet['status']==0 and packet['candidate_available'] and packet['candidate']==after
   actual_heat=ex(packet['thermal_inverse']['ledger']['net_energy'][0])+ex(packet['allocated_sublimation_heat']);assert abs(actual_heat-ex(float(used+physical)))<=D('1e-5')/16
   c=dict(cp=2100.,tmin=-50.,tmax=50.,known=1,owner=1,liquid=before[0],ice=before[1],t=before[2],tk=1,snow=0.,rain=0.,snow_t=0.,rain_t=0.,heat=float(used+physical),subl=vm,retention=1.,fk=1,fo=1,sk=0,rk=0)
   qualify(dict(name='actual-typed-accepted-interval-'+str(index),status=0,input=c),packet)
   whole=D(fresh['column_residual'])+phase_residual/10000;assert abs(whole)<=D('1e-9')
   maxphase=max(maxphase,abs(phase_residual));maxwhole=max(maxwhole,abs(whole));vm_total+=ex(vm);ve_total+=ve/10000;qa_total+=qa/10000
   if index==1:warmup_after=after[:]
   before=after
  assert packets.at==len(packets.body) and abs(final_owned['vapor_mass']-vm_total)<=D('1e-12') and abs(final_owned['vapor_energy']-ve_total)<=D('1e-9') and abs(final_owned['atmosphere']-qa_total)<=D('1e-9')
  for row in roles:
   stage,serial,soil_status,initial_status,phase_status=map(int,row[:5]);values=list(map(float,row[8:]));assert len(values)==14 and values[:3]==[2100.,-50.,50.] and values[3:6]==warmup_after
   if stage==0:
    v=Record((retry/'TEST_INITIAL.bin').read_bytes()).phase();assert v['status']==initial_status==0 and v['candidate_available'];near(v['candidate'],graph(ex(warmup_after[0])+ex(warmup_after[1]),inventory(warmup_after,2100),2100,-50,50))
   if stage==2:
    q,r=parents[serial-1][2:];assert r['produced'];physical=ex(q['contact'][0])*(ex(r['temperature'][0])-ex(q['contact_t'][0]))*10000;qa,_=atmosphere(f,ex(q['contact_t'][0]));assert values[10]==float(qa+physical)
    packet=Record((retry/('TEST_PHASE-'+str(serial)+'.bin')).read_bytes()).result();assert packet['status']==phase_status and packet['candidate_available']
    c=dict(cp=2100.,tmin=-50.,tmax=50.,known=1,owner=1,liquid=warmup_after[0],ice=warmup_after[1],t=warmup_after[2],tk=1,snow=values[6],rain=values[7],snow_t=values[8],rain_t=values[9],heat=values[10],subl=values[11],retention=values[12],fk=1,fo=1,sk=0,rk=0)
    qualify(dict(name='real-positive-open-phase-before-soil-refusal',status=0,input=c),packet)
  from tests.nomacro_energy44.read_parents import read as all_parents
  normal_parents=all_parents(retry,directory/'TEST_FORCING.dat')
  maximum=max(maximum,D(normal_parents['maximum_soil_cell_J_cm2']))
 result=dict(status='ACTUAL_TYPED_SAME_PROCESS_NONZERO_VAPOR_AFTER_ACCEPTED_INTERVAL_COMPLETE_MASS_ENERGY_PENDING_CACHE_PUBLIC_THERMAL_AND_RETRY_EXACT_PASS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),actual_build_source=json.loads((direct/'EXECUTION.json').read_bytes())['actual_build_source'],original_B1_public_mutation_exercised=True,genuine_E08_warm_and_open_phase_candidate_then_negative_domain_refusal=True,actual_refusal_status=4202,actual_parent_counts=counts,actual_normal_parent_report=normal_parents,owned_new_phase_mass_vapor_energy_and_complete_previous_E42_cache_bytes_unchanged=True,one_actual_radiative_nonzero_vapor_interval_already_accepted_before_refusal=True,original_public_thermal_and_input_bytes_unchanged=True,same_process_retry_without_fixture_owned_state_restore=True,complete_final_owned_original_thermal_input_and_accepted_traces_exact=final,maximum_actual_produced_cell_J_cm2=str(maximum),maximum_accepted_atmosphere_phase_energy_residual_J_m2=str(maxphase),maximum_accepted_combined_energy_residual_J_cm2=str(maxwhole),TEST_instrumented_binary_not_original_release=True,exact_original_body_inverse_required=True,compiler_executions=0,model_periods_executed=0,universal_private_water_crop_rollback_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k!='complete_final_owned_original_thermal_input_and_accepted_traces_exact'});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.directory,a.output)
