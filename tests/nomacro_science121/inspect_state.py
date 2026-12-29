"""Independent actual joint-state bytes,100-digit stocks, ports and prefixes."""
import argparse,json,math,struct
from decimal import Decimal as D,localcontext
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H
from tests.nomacro_science118.cold_fixtures import crc
from tests.nomacro_science120.step_inventory import measure_step
R=Path(__file__).resolve().parents[2]
def clock(k):
 value=29222.0
 for _ in range(k):value+=.04
 return value

def bits_equal(a,b):return struct.pack('<d',a)==struct.pack('<d',b)
def state_fields(body,parameters,fixture):
 assert len(body)>=440 and body[:8]==b'S5JT1211';n,generation=struct.unpack_from('<qq',body,8);assert n==2 and len(body)==440+16*n
 ids=fixture['identities'];fields=[body[i:i+64].decode('ascii') for i in [24,88,152,216]];assert fields==[H(parameters),ids['origin'],ids['column'],ids['clock']]
 clock,water,temperature=struct.unpack_from('<3d',body,280);soil_water=list(struct.unpack_from('<2d',body,304));soil_temperature=list(struct.unpack_from('<2d',body,320));nested=body[-136:];assert nested[:8]==b'S5FT1181' and crc(nested[:128])==int.from_bytes(nested[128:],'little')
 inner_gen=struct.unpack_from('<q',nested,8)[0];cp,mass,dry_t,inner_clock,lo,hi=struct.unpack_from('<6d',nested,16)
 assert generation==inner_gen and generation>=0 and bits_equal(clock,inner_clock)
 assert cp==2 and nested[64:128].decode()==fixture['material']['tissue_identity'] and [lo,hi]==[0,80]
 assert all(math.isfinite(x) for x in [clock,water,temperature,*soil_water,*soil_temperature,cp,mass,dry_t])
 assert mass>=0 and water>=0 and all(0<=x<=.45 for x in soil_water) and all(0<=x<=80 for x in [temperature,dry_t,*soil_temperature])
 return dict(generation=generation,clock=clock,canopy_water=water,canopy_temperature=temperature,soil_water=soil_water,soil_temperature=soil_temperature,dry_mass=mass,dry_temperature=dry_t,cp=cp,sha256=H(body))
def stock(s,params):
 ex=D.from_float;cw=ex(4.18);cg=ex(.001212);solid=ex(1.5);sat=ex(.45)
 return sum(D(dz)*(solid+cw*ex(w)+cg*(sat-ex(w)))*ex(t) for dz,w,t in zip([2,3],s['soil_water'],s['soil_temperature']))+cw*ex(s['canopy_water'])*ex(s['canopy_temperature'])+ex(s['cp'])*ex(s['dry_mass'])*ex(s['dry_temperature'])
def read_trajectory(read,prefix,first,last,fixture):
 parameters=read(prefix+'/PARAMETERS.bin');assert parameters[:8]==b'S5PC1211' and len(parameters)==240 and struct.unpack_from('<q',parameters,8)[0]==2
 assert parameters[16:80].decode()==fixture['identities']['material'] and parameters[80:144].decode()==fixture['identities']['geometry']
 for i,dz in enumerate([2.,3.]):assert list(struct.unpack_from('<6d',parameters,144+i*48))==[.45,1.5,4.18,.001212,0.,dz]
 lines=read(prefix+'/run.stdout').decode().splitlines();rows=iter(lines);assert next(rows).split()==['PARAMETER121',H(parameters)];controls=[];steps=[]
 with localcontext() as ctx:
  ctx.prec=100;limit=D('1e-9');external=0
  base=state_fields(read(prefix+'/STATE_'+str(first-1)+'.bin'),parameters,fixture);initial_stock=stock(base,parameters)
  while True:
   line=next(rows,None)
   if line is None:break
   h=line.split()
   if h[0]=='CONTROL121':controls.append(h[1:]);continue
   if h[0]=='RESTORE121':assert first==5 and h==['RESTORE121','0'];continue
   assert h==['JOINT121',str(first+len(steps)),'0','T','T','T','0','0'],h;k=int(h[1]);time=next(rows).split();assert time[0]=='TIME121' and len(time)==3;t0,t1=map(float,time[1:]);assert bits_equal(t0,clock(k-1)) and bits_equal(t1,t0+.04)
   observation=measure_step(rows,k);marker=next(rows).split();assert marker[0:2]==['STATE121',str(k)] and len(marker)==6 and int(marker[5])==int(marker[4])+1
   before=state_fields(read(prefix+'/STATE_'+str(k-1)+'.bin'),parameters,fixture);after=state_fields(read(prefix+'/STATE_'+str(k)+'.bin'),parameters,fixture);assert marker[2:4]==[before['sha256'],after['sha256']] and [before['generation'],after['generation']]==[k-1,k]
   assert bits_equal(before['clock'],t0) and bits_equal(after['clock'],t1)
   actual=observation['actual_input_rows'];nodal=actual['nodal'];leaf=actual['tissue'];temperature=actual['temperature'];assert bits_equal(actual['forcing'][0],.04) and not bits_equal(actual['forcing'][0],t1-t0)
   pairs=[*zip(before['soil_water'],nodal[2:4]),*zip(before['soil_temperature'],nodal[6:8]),*zip(after['soil_water'],nodal[4:6]),*zip(after['soil_temperature'],temperature[2:]),(before['canopy_water'],leaf[7]),(before['canopy_temperature'],leaf[9]),(after['canopy_water'],leaf[8]),(after['canopy_temperature'],temperature[1]),(before['dry_mass'],leaf[1]),(before['dry_temperature'],leaf[5]),(after['dry_mass'],leaf[2]),(after['dry_temperature'],temperature[1])]
   assert all(bits_equal(a,b) for a,b in pairs),'A serialized stock is not the actual production input/result'
   du=stock(after,parameters)-stock(before,parameters);assert abs(du-(D(observation['stock1'])-D(observation['stock0'])))<D('1e-85')
   local=du-D(observation['external_full']);assert abs(local)<=limit and abs(local-D(observation['complete_external_residual']))<D('1e-85')
   external+=D(observation['external_full']);cumulative=stock(after,parameters)-initial_stock-external;assert abs(cumulative)<=limit
   steps.append(dict(index=k,time0=t0,time1=t1,before=before,after=after,observation=observation,actual_runtime_epochs=list(map(int,marker[4:])),independent_state_stock_change_J_cm2=str(du),independent_local_full_energy_residual_J_cm2=str(local),independent_cumulative_energy_residual_J_cm2=str(cumulative)))
 assert [x['index'] for x in steps]==list(range(first,last+1))
 if first==1:
  expected={'DISCARDED','FOREIGN_SOIL','FOREIGN_WATER','FOREIGN_COLUMN','FOREIGN_CLOCK','REAL_ABA_RESTORE','WRONG_TRUSTED_DIGEST','REINITIALIZE','IMMUTABLE_PARAMETERS','FOREIGN_PARAMETER_BODY','SOIL_T0','SOIL_WATER0','CANOPY_WATER0','CANOPY_T0','GEOMETRY','MATERIAL_BODY','LATE_MATERIAL_PORT','LATE_UNDECLARED_CHEMISTRY','LATE_ROOT_MASS','LATE_TISSUE_CALORICS','WRONG_CLOCK','NO_PARTIAL_PUBLICATION'};assert len(controls)==len(expected)==22 and {r[0] for r in controls}==expected
  for row in controls:
   if row[0].startswith('LATE_'):assert row[1:]==['11906','T']
  aba=next(x for x in controls if x[0]=='REAL_ABA_RESTORE');assert aba[1:]==['12005','1','2']
 else:assert not controls and read(prefix+'/STATE_RESTORED.bin')==read(prefix+'/STATE_4.bin')
 return dict(controls=controls,steps=steps,accepted_physical_prefixes=len(steps),maximum_absolute_cumulative_energy_residual_J_cm2=str(max(abs(D(x['independent_cumulative_energy_residual_J_cm2'])) for x in steps)))
def read_profile(read,prefix):
 fixture=json.loads(git('show','HEAD:tests/nomacro_science120/STATE_FIXTURE120_V1.json'));fixture['identities']['clock']='9785950225d8693ba732393a78057ecedd11cf7ef762b07d6652c806d4fd5112';warm=read_trajectory(read,prefix+'/warm',1,8,fixture);cold=read_trajectory(read,prefix+'/cold',5,8,fixture)
 for k in range(4,9):assert read(prefix+'/warm/STATE_'+str(k)+'.bin')==read(prefix+'/cold/STATE_'+str(k)+'.bin')
 for a,b in zip(warm['steps'][4:],cold['steps']):
  assert a['before']==b['before'] and a['after']==b['after'] and a['observation']==b['observation'] and a['independent_local_full_energy_residual_J_cm2']==b['independent_local_full_energy_residual_J_cm2']
 omitted=read(prefix+'/omitted/run.stdout').decode().splitlines();last=omitted[-1].split();assert last[0:2]==['OMITTED121','12004'] and last[2]==last[3] and last[2]==H(read(prefix+'/omitted/STATE_INITIAL.bin'));assert read(prefix+'/omitted/STATE_INITIAL.bin')==read(prefix+'/omitted/STATE_OMITTED_AFTER.bin')
 fixtures=json.loads(read(prefix+'/COLD_FIXTURES121.json'));refused=[];accepted=[]
 for row in fixtures:
  base=prefix+'/decode/'+row['name'];body=read(base+'/INPUT.bin');assert len(body)==row['bytes'] and H(body)==row['sha256'];lines=read(base+'/run.stdout').decode().splitlines();restore=[x.split() for x in lines if x.startswith('RESTORE121')];assert restore==[['RESTORE121',str(row['expected_status'])]]
  after=read(base+'/STATE_DECODE_AFTER.bin');initial=read(base+'/STATE_INITIAL.bin');event=[x.split() for x in lines if x.startswith('DECODE121')];assert len(event)==1 and event[0][1:3]==[H(initial),H(after)] and int(event[0][3])==1
  if row['expected_status']:
   assert after==initial and event[0][4]=='1';refused.append(row['name'])
  else:
   assert after==body and event[0][4]=='2';state_fields(after,read(base+'/PARAMETERS.bin'),fixture);accepted.append(row['name'])
   if row['name']=='generation-max':assert any(x.split()==['EXHAUSTED121','12006'] for x in lines)
 return dict(status='INDEPENDENT_ACTUAL121_COMPLETE_THERMAL_STATE_ATOMIC_REFUSAL_ABA_COLD_AND_PREFIX_ENERGY_PASS',warm=warm,cold=cold,actual_omitted_live_restore=dict(status=12004,live_state_unchanged=True,request_context_was_separately_decoded_not_published=True),directed_cold_refusals=len(refused),directed_cold_accepted=len(accepted),refused_inputs=refused,accepted_inputs=accepted,thermal_prefixes=12,whole_swap_energy_qualified=False,joint_original_application_native_publication_qualified=False)
def inspect(raw,output):
 assert not git('status','--porcelain') and not output.exists();read=lambda p:(raw/p).read_bytes();profiles={opt:read_profile(read,opt) for opt in ['O0','O2']}
 q=dict(status='INDEPENDENT_LOCAL121_TWO_PROFILE_JOINT_STATE_ATOMIC_REFUSAL_ABA_EXACT_COLD_AND_PREFIX_ENERGY_PASS',actual_reader_source=git('rev-parse','HEAD').decode().strip(),profiles=profiles,thermal_prefixes=24,directed_cold_refusals=sum(p['directed_cold_refusals'] for p in profiles.values()),directed_cold_accepted=sum(p['directed_cold_accepted'] for p in profiles.values()),compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,joint_original_application_native_publication_qualified=False)
 output.write_text(json.dumps(q,indent=2,allow_nan=False)+'\n');print(json.dumps({k:v for k,v in q.items() if k!='profiles'}));return q
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();inspect(a.raw,a.output)
