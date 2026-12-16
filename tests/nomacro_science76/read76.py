"""Independent rational complete balances and declared temporal-resolution read."""
import argparse,json,math
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science75.read_cold75 import parse,binary64,quads,native,quad
from tests.nomacro_science76.build76 import scope,BASE,DRIVER
EL=F(1,10**5);ML=F(1,10**12)

def phase_oracle(theta,temp):
 """100-digit independent physical partition and analytic local sensitivities."""
 with localcontext() as ctx:
  ctx.prec=100;dd=lambda x:D(x.numerator)/D(x.denominator)
  tr,ts,alpha,n,m=map(D.from_float,[.05,.45,2.,1.5,1/3]);rho,dz=map(D.from_float,[1000.,.1])
  g,tm,latent=map(D.from_float,[9.81,273.15,333580.]);cpw,cpi,cpg=map(D,[4180,2100,1005])
  t=dd(temp);th=dd(theta);se=(th-tr)/(ts-tr)
  psi0=-((se**(-1/m)-1)**(1/n))/alpha
  retention=lambda psi:tr+(ts-tr)*(1+(-alpha*psi)**n)**(-m)
  slope=lambda psi:(ts-tr)*m*n*alpha*(-alpha*psi)**(n-1)*(1+(-alpha*psi)**n)**(-m-1)
  threshold=g*tm*psi0/latent;A=latent/(g*(tm+threshold))
  assert t<threshold<0,'Selected temporal oracle requires active frozen branch'
  psi=psi0+A*(t-threshold);liquid=rho*dz*retention(psi);ice=rho*dz*(retention(psi0)-retention(psi))
  gas=D.from_float(1.2)*dz*(ts-th);energy=D(10000)*t+liquid*cpw*t+ice*(cpi*t-latent)+gas*cpg*t
  dliq_dt=slope(psi)*A
  dphasepsi_dref=1-tm/(tm+threshold)-tm*(t-threshold)/(tm+threshold)**2
  dliq_dtheta=slope(psi)*dphasepsi_dref/slope(psi0)
  capacity=D(10000)+liquid*cpw+ice*cpi+gas*cpg+rho*dz*dliq_dt*((cpw-cpi)*t+latent)
  energy_theta=rho*dz*(dliq_dtheta*cpw*t+(1-dliq_dtheta)*(cpi*t-latent))-D.from_float(1.2)*dz*cpg*t
  assert capacity>D(10000) and abs(energy_theta)<D('1e8') and abs(dliq_dtheta)<D('.1')
  return dict(masses=list(map(F,[liquid,ice,gas])),energy=F(energy),capacity=F(capacity),dliq_dt=F(dliq_dt),dliq_dtheta=F(dliq_dtheta),head_dt=F(100*A),head_theta=F(100*dphasepsi_dref/slope(psi0)),reference_theta=F(100/slope(psi0)),inverse_liquid_slope=F(100/slope(psi)))

def read_dataset(name,scenario,refinement,records,read_image,limit,coarse=False,duration_scale=1):
 n=2;cp=[F(4180),F(2100),F(1005)];href=[F(0),F(-333580),F(0)];enthalpy=lambda p,t:cp[p]*t+href[p]
 def row(r,key,count):
  values=binary64(r[key]);assert len(values)==count,(name,key,len(values),count);return values
 def qrow(r,key,count):
  values=quads(r[key]);assert len(values)==count;return values
 endpoint=None;trace=[];donor_refusals=0;previous=None
 for step,r in sorted(records.items()):
  macro=(step-1)//refinement+1;substep=(step-1)%refinement+1
  if not coarse:assert r['TEMPORAL_CONFIG']==[str(refinement),str(macro),str(substep),scenario]
  if duration_scale!=1:assert r['DURATION_SCALE76']==[str(duration_scale)]
  assert r['n']==n and r['generation']==step-1 and r['STATUS'][:4]==['0','1','0','0']
  before,after=[read_image(step,kind) for kind in ['before','accepted']]
  if previous is not None:assert before==previous,'Discontinuous committed temporal state'
  previous=after
  bw,bi,bp,bc,bv=native(before,n);aw,ai,ap,ac,av=native(after,n);assert bi==ai and bc[3]==step-1 and ac[3]==step
  dt=row(r,'DT',1)[0];assert dt==F(float(duration_scale*1e-4))/refinement
  clock=.125
  for _ in range(step-1):clock+=float(dt)
  assert bv(4)==F(clock) and av(4)==F(clock+float(dt))
  t0=row(r,'T0',n);t1=row(r,'T1',n);th0=row(r,'THETA0',n);th1=row(r,'THETA1',n)
  head0=row(r,'HEAD0',n);head1=row(r,'HEAD1',n);ref0=row(r,'REFERENCE0',n);ref1=row(r,'REFERENCE1',n);ice0=row(r,'ICE0',n);ice1=row(r,'ICE1',n)
  assert bp==head0+ref0+ice0 and ap==head1+ref1+ice1
  assert all(t<0 for t in t0+t1) and all(v>0 for v in ice0+ice1)
  assert [bv(25+9*j) for j in range(n)]==t0 and [av(25+9*j) for j in range(n)]==t1
  assert [bv(27+9*j) for j in range(n)]==th0 and [av(27+9*j) for j in range(n)]==th1
  face=row(r,'FACE',3);rate=F(float(.1*macro))*(1 if scenario=='extraction' else -1)
  assert face[0]==F(float(-10*float(dt)*float(rate))) and face[-1]==0
  kmean=row(r,'KMEAN',3);grad=row(r,'GRADIENT',1);limit('actual_native_face_product',face[1]-10*dt*kmean[1]*grad[0],ML/16)
  local=qrow(r,'LOCAL_WATER',2);nl=qrow(r,'NATIVE_LOCAL_WATER',2)
  for j in range(2):
   residual=100*(th1[j]-th0[j])-face[j]+face[j+1];assert residual==local[j]
   limit('local_actual_water',residual,ML);limit('native_vs_inventory_local_water',nl[j]-residual,ML)
  m0=row(r,'CALORIC_M0',6);m1=row(r,'CALORIC_M1',6);solid=row(r,'CALORIC_SOLID',2);assert solid==[F(10000)]*2
  assert row(r,'CALORIC_T0',2)==t0 and row(r,'CALORIC_T1',2)==t1
  pf=row(r,'CALORIC_FACE',9);sin=row(r,'CALORIC_SOURCE_IN',6);sout=row(r,'CALORIC_SOURCE_OUT',6);st=row(r,'CALORIC_SOURCE_T',6);bt=row(r,'CALORIC_BOUNDARY_T',6)
  conduction=row(r,'CALORIC_CONDUCTION',3);heat=row(r,'CALORIC_HEAT',2)
  assert heat==[F(duration_scale*[500,-200,300][macro-1])/refinement]*2 and conduction[0]==conduction[-1]==0
  limit('fixed_rate_interior_contact',conduction[1]-F(2*duration_scale,refinement)*(t1[0]-t1[1]),EL/1024)
  for j in range(3):assert pf[3*j:3*j+3]==[face[j],F(0),F(0)]
  flux=[]
  for j in range(3):
   donor=j-1 if face[j]>0 else j;temp=bt[0] if donor<0 else bt[3] if donor==2 else t1[donor]
   flux.append(face[j]*enthalpy(0,temp))
  cells0=qrow(r,'CELL_EXTERIOR0',6);cells1=qrow(r,'CELL_EXTERIOR1',6);origin=qrow(r,'ORIGINS',6);ext=qrow(r,'EXTERIOR1',3)
  assert ext==[quad(ac,19+2*j) for j in range(3)]
  energies0=[];energies1=[];nets=[];floors={k:[] for k in ['T','theta','head','reference','ice']}
  for j in range(2):
   a=3*j;e0=solid[j]*t0[j]+sum(m0[a+p]*enthalpy(p,t0[j]) for p in range(3));e1=solid[j]*t1[j]+sum(m1[a+p]*enthalpy(p,t1[j]) for p in range(3))
   net=flux[j]-flux[j+1]+conduction[j]-conduction[j+1]+heat[j]+sum(sin[a+p]*enthalpy(p,st[a+p])-sout[a+p]*enthalpy(p,t1[j]) for p in range(3))
   energies0.append(e0);energies1.append(e1);nets.append(net)
   u0=row(r['cells'][j],'U0',1)[0];u1=row(r['cells'][j],'U1',1)[0];ln=row(r['cells'][j],'NET',1)[0]
   limit('caloric_u0_rounding',u0-e0,EL/64);limit('caloric_u1_rounding',u1-e1,EL/64);limit('interface_energy_consistency',ln-net,EL/1024)
   limit('local_complete_energy',e1-e0-net,EL);limit('local_cumulative_complete_energy',e1-origin[a]-cells1[a],EL)
   assert cells1[a]-cells0[a]==ln
   for channel,mass0,mass1,transport in [(1,sum(m0[a:a+2]),sum(m1[a:a+2]),face[j]-face[j+1]),(2,m0[a+2],m1[a+2],sin[a+2]-sout[a+2])]:
    limit('local_phase_'+str(channel)+'_mass',mass1-mass0-transport,ML);limit('local_cumulative_'+str(channel)+'_mass',mass1-origin[a+channel]-cells1[a+channel],ML)
   for side,theta,ice,temp,reference,head,mm in [(0,th0[j],ice0[j],t0[j],ref0[j],head0[j],m0),(1,th1[j],ice1[j],t1[j],ref1[j],head1[j],m1)]:
    oracle=phase_oracle(theta,temp)
    for p in range(3):limit('independent_phase_inventory_'+str(p),F(oracle['masses'][p])-mm[a+p],ML/16)
    limit('hydraulic_thermal_total_inventory',sum(mm[a:a+2])-100*theta,ML/16);limit('fixed_ice_feedback_inventory',mm[a+1]-100*ice,ML/16)
   oracle=phase_oracle(th1[j],t1[j]);limit('phase_caloric_representation',oracle['energy']-e1,EL/64)
   assert abs(sin[a+2]-sout[a+2]-F(float(F(1.2)*F(.1)*(th0[j]-th1[j]))))<=ML/16
   assert sin[a]==sin[a+1]==sout[a]==sout[a+1]==0 and st[a+2]==F(-.02)
   for p in range(3):assert quad(ac,28+9*j+2*p)==cells1[a+p]
   # A conservative observed-resolution diagnostic, never a continuum error
   # theorem or an alteration of EL/ML. Near-floor fields remain unresolved.
   ulp=lambda x:F(math.ulp(float(x)))
   thfloor=abs(100*th1[j]-origin[a+1]-cells1[a+1])/100+8*ulp(th1[j])
   efloor=abs(oracle['energy']-origin[a]-cells1[a])+abs(ln-net)+abs(u1-e1)+F(10**8)*thfloor
   tfloor=2*efloor/(oracle['capacity']/2)+8*ulp(t1[j])
   floors['theta'].append(thfloor);floors['T'].append(tfloor)
   floors['ice'].append(abs(1-oracle['dliq_dtheta'])*thfloor+oracle['dliq_dt']*tfloor+abs(oracle['masses'][1]/100-ice1[j])+8*ulp(ice1[j]))
   floors['head'].append(abs(oracle['head_dt'])*tfloor+abs(oracle['head_theta'])*thfloor+oracle['inverse_liquid_slope']*F(1,10**16)+8*ulp(head1[j]))
   floors['reference'].append(oracle['reference_theta']*(thfloor+F(1,10**16))+8*ulp(ref1[j]))
  limit('column_complete_interval_energy',sum(energies1)-sum(energies0)-sum(nets),EL)
  limit('column_cumulative_complete_energy',sum(energies1)-sum(origin[::3])-ext[0],EL)
  limit('complete_exterior_energy',sum(nets)-qrow(r,'ENERGY_EXTERIOR',1)[0],EL/64)
  if coarse:assert r['STALE_AND_FORGED_REFUSALS']==['1','3']
  else:assert r['STALE_COMMIT_REFUSAL']==['1']
  if not coarse and scenario=='extraction' and step==2:
   assert r['ACTIVE_GAS_DONOR_REFUSAL_AND_DIRECT_RETRY']==['7514','6205'] and sin[2]>0;donor_refusals+=1
  endpoint=dict(T=t1,theta=th1,head=head1,reference=ref1,ice=ice1,floors=floors,time=av(4),generation=ac[3],source_image_sha256=H(after))
  trace.append(dict(step=step,macro=macro,refinement=refinement,scenario=scenario,before_sha256=H(before),accepted_sha256=H(after)))
 return endpoint,trace,donor_refusals

def main(directory,output):
 b=json.loads((directory/'BUILD.json').read_bytes());scale=b.get('duration_scale',1);assert scale in [1,10]
 actor=scope(scale==10)
 assert b['status']=='TEMPORAL76_EXECUTED_INDEPENDENT_BALANCE_AND_CONVERGENCE_READ_PENDING'
 assert (b['actual_compiles'],b['actual_links'],b['actual_model_processes'])==(1,1,7 if scale==10 else 6)
 assert b['selected_main_hot_intervals']==(42 if scale==10 else 39) and b['targeted_cold_replay_intervals']==1 and b['unmodified_coarse_infiltration_periods_repeated']==0
 assert len(b['source_sha256'])==31 and len(b['reused_objects'])==30
 assert {p:H(v) for p,v in blobs(actor,b['source_sha256']).items()}==b['source_sha256']
 assert {p:H(v) for p,v in blobs(b['actual_source'],b['source_sha256']).items()}==b['source_sha256']
 assert H((directory/'temporal76.exe').read_bytes())==b['executable_sha256']
 if b.get('native_actor',False):
  from tests.nomacro_science76.native_cache76 import OriginalNative75Cache
  ar=OriginalNative75Cache(b['optimization'],b['retained_provider']['original75_artifact']);assert ar.pin==b['retained_provider']
 else:ar=RetainedArchive(b['retained_provider'])
 prefix=b['provider_prefix']
 for row in b['reused_objects'].values():assert H(ar.read(row['member']))==row['sha256']
 reused=json.loads((directory/'REUSED_COARSE75.json').read_bytes());assert reused['no_model_replay']
 for row in reused['members'].values():assert H(ar.read(row['member']))==row['sha256']
 for event in b['events']:
  assert event['returncode']==0
  for channel in ['stdout','stderr']:
   body=(directory/(event['kind']+'.'+channel)).read_bytes();assert H(body)==event[channel+'_sha256']
   if channel=='stderr':assert not body
 criteria=json.loads(git('show',actor+':tests/nomacro_science76/READ_CRITERIA_V1.json'))
 assert criteria['energy_J_m2']==1e-5 and criteria['water_gas_kg_m2']==1e-12 and criteria['budgets_unchanged']
 assert criteria['empirical_ratio_acceptance']==[1.75,2.25] and criteria['minimum_fine_difference_to_combined_observed_numeric_floor']==8
 maxima={};traces=[];endpoints={'infiltration':{},'extraction':{}};negative=0
 def limit(name,value,tolerance):
  value=abs(value);assert value<=tolerance,(name,float(value),float(tolerance));maxima[name]=max(maxima.get(name,F(0)),value)
 if scale==1:
  coarse=parse(ar.read(prefix+'N2_hot.stdout').decode());assert set(coarse)=={1,2,3}
  endpoint,rows,count=read_dataset('retained75-coarse','infiltration',1,coarse,lambda step,kind:ar.read(prefix+f'N2-hot/step{step}-{kind}.bin'),limit,coarse=True)
  endpoints['infiltration'][1]=endpoint;traces+=rows
 for scenario,levels in [('infiltration',[1,2,4] if scale==10 else [2,4]),('extraction',[1,2,4])]:
  for k in levels:
   name=scenario+'_r'+str(k);records=parse((directory/(name+'.stdout')).read_text());assert set(records)==set(range(1,3*k+1))
   d=directory/name
   endpoint,rows,count=read_dataset(name,scenario,k,records,lambda step,kind:(d/f'step{step}-{kind}.bin').read_bytes(),limit,duration_scale=scale)
   assert (d/'step1-before.bin').read_bytes()==ar.read(prefix+'N2-hot/step1-before.bin')
   endpoints[scenario][k]=endpoint;traces+=rows;negative+=count
 name='extraction_r4_cold_step2';d=directory/name;records=parse((directory/(name+'.stdout')).read_text());assert set(records)=={2}
 endpoint,rows,count=read_dataset(name,'extraction',4,records,lambda step,kind:(d/f'step{step}-{kind}.bin').read_bytes(),limit,duration_scale=scale);traces+=rows;negative+=count
 for kind in ['before','accepted']:assert (d/f'step2-{kind}.bin').read_bytes()==(directory/'extraction_r4'/f'step2-{kind}.bin').read_bytes()
 assert negative==4 and len(traces)==43
 comparisons={};unresolved=[]
 for scenario,levels in endpoints.items():
  fields={}
  for field in ['T','theta','head','reference','ice']:
   a,c,d=[levels[k][field] for k in [1,2,4]]
   first=max(abs(x-y) for x,y in zip(a,c));second=max(abs(x-y) for x,y in zip(c,d))
   floor=max(x+y for x,y in zip(levels[2]['floors'][field],levels[4]['floors'][field]))
   ratio=first/second if second else None;resolved=second>8*floor
   order_pass=ratio is not None and F(7,4)<=ratio<=F(9,4)
   qualified=resolved and order_pass
   fields[field]=dict(coarse_to_half=float(first),half_to_quarter=float(second),observed_ratio=float(ratio) if ratio is not None else None,combined_observed_numeric_floor=float(floor),fine_difference_to_floor_ratio=float(second/floor) if floor else None,resolved_above_eight_times_floor=resolved,first_order_window_pass=order_pass,qualified_for_selected_case=qualified,role='RESOLVED_EMPIRICAL_FIRST_ORDER_TREND' if qualified else 'NOT_RESOLVED_OR_OUTSIDE_DECLARED_ORDER_WINDOW')
   if not qualified:unresolved.append(scenario+':'+field)
  comparisons[scenario]=fields
 def serial(value):
  if isinstance(value,F):return float(value)
  if isinstance(value,dict):return {str(k):serial(v) for k,v in value.items()}
  if isinstance(value,list):return [serial(v) for v in value]
  return value
 result=dict(status='TEMPORAL76_COMPLETE_BALANCES_PASS' if not unresolved else 'TEMPORAL76_COMPLETE_BALANCES_PASS_WITH_UNRESOLVED_TEMPORAL_FIELDS',actual_reader=actor,actual_producer=b['actual_source'],optimization=b['optimization'],duration_scale=scale,counts=dict(new_hot_intervals=42 if scale==10 else 39,targeted_cold_replay_intervals=1,reused_coarse_intervals_without_model_execution=0 if scale==10 else 3,independently_read_intervals=43,local_cells=86,actual_active_gas_donor_refusals=4,exact_direct_retry_images=4),maxima=serial(maxima),endpoint_states=serial(endpoints),temporal_comparisons=comparisons,unresolved_temporal_fields=unresolved,selected_complete_energy_and_local_mass_balances_qualified=True,selected_active_gas_donor_refusal_and_direct_retry_qualified=True,selected_full_endpoint_temporal_first_order_trend_qualified=not unresolved,temporal_resolution_assessment='CONSERVATIVE_OBSERVED_NUMERIC_FLOOR_DIAGNOSTIC_NOT_RIGOROUS_CONTINUUM_ERROR_CERTIFICATE',absolute_continuum_accuracy_certified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',production_B1_heat_defect_established=False,excluded_pair_actual_selections=0,compiler_executions=0,model_executions=0)
 result['native_actor']=b.get('native_actor',False)
 output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:result[k] for k in ['status','actual_reader','actual_producer','optimization','counts','maxima','temporal_comparisons','unresolved_temporal_fields']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
