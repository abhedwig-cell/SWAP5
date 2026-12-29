"""Independent 100-digit internal liquid transfer, full exterior and real parents."""
import argparse,copy,hashlib,json,math,pathlib,sys
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy49.source import check
from app.soil_energy08.protocol import frames,read_request,read_result
from tests.nomacro_energy39.reference import stock,exterior,dense,atmosphere,same
from tests.nomacro_energy42.reference import phase_input,atmosphere_input
from tests.nomacro_energy48.reference import cell
from tests.nomacro_energy33.reference import Record,qualify as phase_qualify,inventory,graph,near
EX=lambda v:D.from_float(float(v));H=lambda b:hashlib.sha256(b).hexdigest();LIMIT=D('1e-5');MASS=D('1e-12');TARGET=D('1e-10');S=D(10000)
def global_water(q,c,p):
 return 10*sum((EX(d)*(EX(b)-EX(a))for d,a,b in zip(q['dz'],q['water0'],q['water1'])),D(0))-10*(-EX(q['water_face'][-1])+sum((EX(i)-EX(o)for i,o in zip(q['water_in'],q['water_out'])),D(0)))+EX(p['candidate'][0])+EX(p['candidate'][1])-EX(c['liquid'])-EX(c['ice'])-EX(c['snow'])-EX(c['rain'])+EX(p['vapor_export'])
def ideal_complete(c,q,p,allow_no_root=False):
 # Both actual contact and liquid donor vary with the independently solved
 # interface temperature; using only contact would omit advective coupling.
 a=copy.deepcopy(q);a['contact'][0]=c['k'];a['contact_available'][0]=True;a['water_boundary_available'][0]=True
 a['contact_t'][0]=a['water_boundary_t'][0]=0.;z=dense(a)
 a['contact_t'][0]=a['water_boundary_t'][0]=1.;o=dense(a);slope=[b-v for v,b in zip(z,o)];assert all(D(0)<=x<=D(1)for x in slope)
 sub=p['after_sublimation'];mass=EX(sub[0])+EX(sub[1]);u=inventory(sub,c['cp']);latent=EX(p['allocated_sublimation_heat']);f=atmosphere_input(c)
 def point(t):
  soil=[v+s*t for v,s in zip(z,slope)];qa,_=atmosphere(f,t);contact=S*EX(c['k'])*(soil[0]-t);heat=mass*4180*t-u+latent;return heat-qa-contact,soil,heat
 lo,hi=D(0),EX(c['tmax']);fl=point(lo)[0];fh=point(hi)[0]
 if fl>0:
  assert allow_no_root and fh>fl
  return dict(complete_root_available=False,full_branch_lower_residual_J_m2=str(fl),full_branch_upper_residual_J_m2=str(fh),monotone='Derivative is mass*4180 + 4*emissivity*sigma*seconds*K^3 + air_contact + 10000*k*(1-soil_temperature_slope), all nonnegative and strictly positive here.',dense_solves=2)
 assert fl<=0<=fh
 for _ in range(384):
  mid=(lo+hi)/2
  if point(mid)[0]<0:lo=mid
  else:hi=mid
 t=(lo+hi)/2;gap,soil,heat=point(t);assert abs(EX(p['heated'][2])-t)<D('1e-9')
 return dict(complete_root_available=True,interface_C=str(t),soil_temperature=list(map(str,soil)),phase_heat_J_m2=str(heat),root_residual_J_m2=str(gap),dense_solves=2,bisections=384)
def read(directory,output):
 scope=check();execution=json.loads((directory/'EXECUTION.json').read_bytes());assert execution['returncode']==0 and execution['actual_reported_cases']==10;suite=json.loads((directory/'SCENARIOS.json').read_bytes());assert H((directory/'SCENARIOS.json').read_bytes())==execution['scenario_sha256'];cases=suite['cases'];assert len(cases)==10 and suite['positive']==2 and suite['negative']==8;lines=iter((directory/'STDOUT.txt').read_text().splitlines());reports=[];finals={};requests={};maximum=D(0);maxwhole=D(0)
 with localcontext()as ctx:
  ctx.prec=100
  for index,case in enumerate(cases,1):
   c=case['input'];h=next(lines).split();assert len(h)==13 and h[0]=='CASE';ident,mode,status,ni,ns,np,it,li,ls,lp=map(int,h[1:11]);assert ident==index and mode==c['mode']and status==case['expected_status']and(h[11]=='T')==case['expected_produced']and h[12]=='F';q0=read_request(lines);requests[index]=q0;assert q0['dz']==[5.,10.]and q0['temperature0']==[15.,15.]and q0['water0']==[.25,.25]
   for d,w0,w1,gi,go in zip(q0['dz'],q0['water0'],q0['water1'],q0['gas_in'],q0['gas_out']):assert gi==max(-d*(w1-w0),0.)and go==max(d*(w1-w0),0.)
   raw=(directory/f'CASE49-{index}-observed.bin').read_bytes();assert raw==(directory/f'CASE49-{index}-plain.bin').read_bytes()and(directory/f'CASE49-{index}-retry.bin').read_bytes()==(directory/'DIRECT_REFERENCE_PHASE.bin').read_bytes();p=Record(raw).result();report=dict(case=index,name=case['name'],status=status,produced=h[11]=='T',actual_initial_calls=ni,actual_soil_calls=ns,actual_phase_calls=np,scalar_iterations=it,last_initial=li,last_soil=ls,last_phase=lp)
   if not report['produced']:
    assert raw==(directory/f'CASE49-{index}-failed_default.bin').read_bytes()and not p['candidate_available'];reports.append(report);continue
   inter=next(lines).split();assert len(inter)==9 and inter[:5]==['INTERFACE49','T','T','T','F'];ts=EX(float(inter[5]));wm=D(inter[6]);heat=float(inter[7]);closure=D(inter[8]);transfer=next(lines).split();assert transfer[0]=='TRANSFER49'and len(transfer)==5;observed_receive,observed_exterior=map(EX,map(float,transfer[1:3]));observed_mass,observed_heat=map(D,transfer[3:]);h=next(lines).split();assert h[0]=='JOINT'and len(h)==23;v=list(map(float,h[1:]));q=read_request(lines);soil=read_result(lines,2);wanted=copy.deepcopy(q0);wanted['contact'][0]=c['k'];wanted['contact_t'][0]=float(ts);wanted['contact_available'][0]=True;wanted['water_boundary_t'][0]=p['liquid_export_t'];wanted['water_boundary_available'][0]=True;assert same(q,wanted);maximum=max(maximum,cell(q,soil));assert p['candidate']==v[:3]==[0.,0.,0.]and not p['temperature_available']and p['heated'][2]==float(ts)==p['liquid_export_t']
   pd=-inventory([c['liquid'],c['ice'],c['t']],c['cp']);sd=S*(stock(q,q['water1'],soil['temperature'])-stock(q,q['water0'],q['temperature0']));soil_boundary=S*exterior(q,soil['temperature']);qa,parts=atmosphere(atmosphere_input(c),ts);contact=S*EX(c['k'])*(EX(soil['temperature'][0])-ts);incoming=EX(c['snow'])*(-333580+EX(c['cp'])*EX(c['snow_t']))+EX(c['rain'])*4180*EX(c['rain_t']);vapor=EX(p['vapor_export'])*(2501000+1819*EX(p['vapor_export_t']));drain=EX(p['liquid_export'])*4180*EX(p['liquid_export_t']);receive=S*EX(q['water_cp'])*EX(q['water_face'][0])*(ts-EX(q['reference']));phase_boundary=qa+incoming-vapor-drain;true_exterior=soil_boundary-receive+qa+incoming-vapor;whole=sd+pd-true_exterior;fresh_closure=EX(heat)-qa-contact;mass_transfer=10*EX(q['water_face'][0])-EX(p['liquid_export']);heat_transfer=receive-drain;whole_water=global_water(q,c,p)
   assert abs(whole)<=LIMIT and abs(sd-soil_boundary+contact)<=LIMIT and abs(pd-phase_boundary-contact)<=LIMIT and abs(fresh_closure)<=TARGET and abs(whole_water)<=MASS and abs(mass_transfer)<=MASS and abs(heat_transfer)<=LIMIT;assert abs(closure-fresh_closure)<D('1e-24')and abs(wm-whole_water)<D('1e-28');assert abs(observed_mass-mass_transfer)<D('1e-28')and abs(observed_heat-heat_transfer)<D('1e-24');assert abs(observed_receive-receive)<=EX(4*math.ulp(float(receive)))+D('1e-20')and abs(observed_exterior-true_exterior)<=EX(4*math.ulp(float(true_exterior)))+D('1e-20');maxwhole=max(maxwhole,abs(whole));fresh=[contact,D(0),D(0),sd,pd,soil_boundary,qa,whole,*parts,D(0),D(0),incoming,vapor,drain,phase_boundary];assert len(fresh)==18
   for actual,wanted in zip(v[4:],fresh):assert abs(EX(actual)-wanted)<=EX(4*math.ulp(actual))+D('1e-20'),(index,actual,str(wanted))
   semantic=phase_qualify(dict(name=case['name']+'-actual-final',status=0,input=phase_input(c,heat)),p);ideal=ideal_complete(c,q,p);report.update(independent_full_external_energy_J_m2=str(whole),independent_global_water_kg_m2=str(whole_water),independent_internal_mass_kg_m2=str(mass_transfer),independent_received_liquid_heat_J_m2=str(receive),independent_exported_liquid_heat_J_m2=str(drain),independent_internal_heat_gap_J_m2=str(heat_transfer),independent_displaced_gas_heat_J_m2=str(-S*sum((EX(o)*EX(q['gas_cp'])*(EX(t)-EX(q['reference']))for o,t in zip(q['gas_out'],soil['temperature'])),D(0))),independent_phase_heat_closure_J_m2=str(fresh_closure),actual_final_phase_parent=semantic,independent_dense_complete_graph=ideal);finals[index]=(q,soil,raw,heat);reports.append(report)
  assert next(lines,None)is None
  soils={int(n):(q,r)for n,dt,q,r in frames(directory/'SOIL_PARENT.txt')}
  for q,r in soils.values():assert r['produced'];maximum=max(maximum,cell(q,r))
  roles=[r.split()for r in(directory/'PARENT_ROLES.txt').read_text().splitlines()];forcings={int(w[1]):w for line in(directory/'OPEN_FORCING.txt').read_text().splitlines()if(w:=line.split())};seen=[];phase_reports=[];phase_packets={};initials=[];no_root_proof=None
  for row in roles:
   assert len(row)==10;ci,stage,serial,pi,ss,initial_status,ps=map(int,row[:7]);assert 0<=ci<=10 and stage in [0,1,2,3,4];c=cases[max(ci,1)-1]['input']
   if stage==0:
    assert serial==0;record=Record((directory/f'INITIAL49-{ci}.bin').read_bytes());p=record.phase();assert record.at==len(record.body)and p['status']==initial_status==0 and p['candidate_available'];near(p['candidate'],graph(EX(c['liquid'])+EX(c['ice']),inventory([c['liquid'],c['ice'],c['t']],c['cp']),c['cp'],c['tmin'],c['tmax']));initials.append(ci);continue
   if stage==1:
    assert serial>0 and soils[serial][1]['status']==ss and soils[serial][1]['produced']==(row[7]=='T');seen.append(serial);continue
   f=forcings[pi];assert list(map(int,f[:3]))==[ci,pi,serial];values=list(map(float,f[3:10]));assert values[:4]==[c['snow'],c['rain'],c['snow_t'],c['rain_t']]and values[5:]==[c['sublimation'],c['retention']]and f[10:]==['T'if c[k]else'F'for k in ['open_known','snow_t_known','rain_t_known']];body=(directory/f'OPEN49-{ci}-{pi}.bin').read_bytes();p=Record(body).result();assert p['status']==ps and p['candidate_available']==(row[9]=='T');heat=values[4];semantic=phase_qualify(dict(name=f'case{ci}-parent{pi}',status=ps,input=phase_input(c,heat)),p);classification=None;wr=qr=None
   if stage==3:
    assert serial==0 and row[7]=='F'and not p['candidate_available']
    if ps==3306:
     assert p['parent_status']==3105;sub=p['after_sublimation'];mass=EX(sub[0])+EX(sub[1]);target=inventory(sub,c['cp'])+EX(p['remaining_heat']);lo=mass*(-333580+EX(c['cp'])*EX(c['tmin']));hi=mass*4180*EX(c['tmax']);assert target<lo or target>hi;classification='UNAVAILABLE_CALORIC_RANGE_NO_SOIL_CALL'
    else:
     assert ps==3305 and c['sublimation']>0;mix=p['mixed'];needed=EX(c['sublimation'])*(2501000+1819*EX(mix[2])+333580-EX(c['cp'])*EX(mix[2]));assert EX(heat)<needed;classification='INSUFFICIENT_ACTUAL_SUBLIMATION_HEAT_NO_SOIL_CALL'
   elif stage==4:
    assert serial==0 and row[7]=='F'and ps==0 and p['candidate_available']and p['candidate'][0]+p['candidate'][1]>0;classification='ACTUAL_AVAILABLE_PHASE_OUTSIDE_COMPLETE_DRAIN_BRANCH_NO_SOIL_CALL'
   else:
    assert serial>0 and ps==0 and p['candidate']==[0.,0.,0.]and not p['temperature_available']and p['liquid_export']>0;q,r=soils[serial];assert q['contact_t'][0]==q['water_boundary_t'][0]==p['liquid_export_t']==p['heated'][2]and q['water_boundary_available'][0];qa,_=atmosphere(atmosphere_input(c),EX(p['heated'][2]));contact=S*EX(c['k'])*(EX(r['temperature'][0])-EX(p['heated'][2]));qr=EX(heat)-qa-contact;wr=global_water(q,c,p)
    if ci==6:assert abs(wr)>MASS
    else:assert abs(wr)<=MASS
    if ci==7 and no_root_proof is None:no_root_proof=ideal_complete(c,q,p,allow_no_root=True);assert not no_root_proof['complete_root_available']
   phase_reports.append(dict(case=ci,phase_ordinal=pi,stage=stage,soil_ordinal=serial,actual_status=ps,actual_produced=p['candidate_available'],role=classification,independent_global_water_kg_m2=str(wr)if wr is not None else None,independent_phase_source_closure_J_m2=str(qr)if qr is not None else None,independent=semantic));phase_packets[pi]=(ci,serial,body,heat)
  assert seen==list(range(1,len(soils)+1))and no_root_proof is not None
  for i,report in enumerate(reports,1):
   subset=[r for r in roles if int(r[0])==i];assert[sum(int(r[1])==0 for r in subset),sum(int(r[1])==1 for r in subset),sum(int(r[1])in[2,3,4]for r in subset)]==[report[k]for k in ['actual_initial_calls','actual_soil_calls','actual_phase_calls']]
   for stages,key,col in [([0],'last_initial',5),([1],'last_soil',4),([2,3,4],'last_phase',6)]:
    actual=[r for r in subset if int(r[1])in stages];assert report[key]==(int(actual[-1][col])if actual else-1)
   if i in finals:
    q,r,raw,heat=finals[i];assert any(ci==i and serial in soils and body==raw and h==heat and same(soils[serial][0],q)and same(soils[serial][1],r)for ci,serial,body,h in phase_packets.values())
  result=dict(status='INDEPENDENT_100_DIGIT_COMPLETE_INTERNAL_LIQUID_SOIL_TRANSFER_TRUE_EXTERIOR_DISPLACED_GAS_ALL_REAL_PARENTS_AND_DECLARED_NEGATIVES_PASS',actual_reader_source=scope['actual_source'],original_actual_build_source=execution['actual_build_source'],original_actual_execution_source=execution['actual_execution_source'],original_scenario_sha256=execution['scenario_sha256'],positive_cases=2,negative_cases=8,actual_initial_parents=len(initials),actual_soil_parents=len(soils),actual_phase_parents=len(phase_reports),phase_only_unavailable_parents=sum(r['stage']==3 for r in phase_reports),phase_only_available_incomplete_parents=sum(r['stage']==4 for r in phase_reports),maximum_parent_cell_J_cm2=str(maximum),maximum_full_external_energy_J_m2=str(maxwhole),reports=reports,phase_parents=phase_reports,independent_insufficient_energy_full_branch_refusal=no_root_proof,original_periods_repeated=0,compiler_executions=0,model_executions=0,actual_original_water_runtime_qualified=False,whole_transition_owner_or_native_codec_qualified=False,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items()if k not in ['reports','phase_parents']});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.directory,a.output)
