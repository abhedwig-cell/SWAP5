"""Read actual bytes once: independent 100-digit cells, phase graph and exterior."""
import argparse,copy,hashlib,json,math,pathlib,sys
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy50.source import check
from app.soil_energy08.protocol import frames,read_request,read_result
from tests.nomacro_energy39.reference import stock,exterior,dense,atmosphere,same
from tests.nomacro_energy42.reference import phase_input,atmosphere_input,joint
from tests.nomacro_energy48.reference import cell
from tests.nomacro_energy33.reference import Record,qualify as phase_qualify,inventory,graph,near
EX=lambda v:D.from_float(float(v));H=lambda b:hashlib.sha256(b).hexdigest()
LIMIT=D('1e-5');MASS=D('1e-12');TARGET=D('1e-10');S=D(10000)
def water(q,c,p):
 return 10*sum((EX(d)*(EX(b)-EX(a))for d,a,b in zip(q['dz'],q['water0'],q['water1'])),D(0))-10*(-EX(q['water_face'][-1])+sum((EX(i)-EX(o)for i,o in zip(q['water_in'],q['water_out'])),D(0)))+EX(p['candidate'][0])+EX(p['candidate'][1])-EX(c['liquid'])-EX(c['ice'])-EX(c['snow'])-EX(c['rain'])+EX(p['vapor_export'])
def no_root(c,q,p):
 # An independent endpoint bound over the entire positive-ice, no-drain
 # caloric graph. Its monotone derivative is nonnegative: soil response
 # slope is in [0,1], emission and air/contact losses rise with temperature.
 a=copy.deepcopy(q);a['contact_t'][0]=0.;z=dense(a);a['contact_t'][0]=1.;o=dense(a)
 assert all(D(0)<=b-v<=D(1)for v,b in zip(z,o))
 sub=p['after_sublimation'];mass=EX(sub[0])+EX(sub[1]);r=EX(c['retention']);maxliquid=mass*r/(1+r)
 maxheat=-(mass-maxliquid)*333580-inventory(sub,c['cp'])+EX(p['allocated_sublimation_heat'])
 qa,_=atmosphere(atmosphere_input(c),D(0));gap=maxheat-qa-S*EX(c['k'])*z[0]
 assert gap<0
 return dict(maximum_admissible_liquid_kg_m2=str(maxliquid),maximum_admissible_phase_heat_J_m2=str(maxheat),upper_domain_source_residual_J_m2=str(gap),monotone='Derivative of caloric stock minus atmosphere/contact is nonnegative for soil response slope in [0,1]; even the maximum retained-liquid endpoint has insufficient caloric capacity for the forcing.',no_root_in_declared_domain=True,dense_solves=2)
def read(directory,output):
 scope=check();execution=json.loads((directory/'EXECUTION.json').read_bytes());assert execution['returncode']==0 and execution['actual_reported_cases']==16
 suite=json.loads((directory/'SCENARIOS.json').read_bytes());assert H((directory/'SCENARIOS.json').read_bytes())==execution['scenario_sha256'];cases=suite['cases'];assert len(cases)==16 and suite['positive']==4 and suite['negative']==12
 lines=iter((directory/'STDOUT.txt').read_text().splitlines());reports=[];finals={};maximum=D(0);maxwhole=D(0)
 with localcontext()as ctx:
  ctx.prec=100
  for index,case in enumerate(cases,1):
   c=case['input'];h=next(lines).split();assert len(h)==13 and h[0]=='CASE'
   ident,mode,status,ni,ns,np,it,li,ls,lp=map(int,h[1:11]);assert ident==index and mode==c['mode']and status==case['expected_status']and(h[11]=='T')==case['expected_produced']and h[12]=='F'
   q0=read_request(lines);assert q0['dz']==[5.,10.]and q0['water0']==[.25,.25]
   assert q0['temperature0']==([-1.,15.]if mode==8 else[15.,15.])
   for d,w0,w1,gi,go in zip(q0['dz'],q0['water0'],q0['water1'],q0['gas_in'],q0['gas_out']):assert gi==max(-d*(w1-w0),0.)and go==max(d*(w1-w0),0.)
   raw=(directory/f'CASE50-{index}-observed.bin').read_bytes();assert raw==(directory/f'CASE50-{index}-plain.bin').read_bytes()and(directory/f'CASE50-{index}-retry.bin').read_bytes()==(directory/'DIRECT_REFERENCE_PHASE.bin').read_bytes()
   p=Record(raw).result();report=dict(case=index,name=case['name'],status=status,produced=h[11]=='T',actual_initial_calls=ni,actual_soil_calls=ns,actual_phase_calls=np,scalar_iterations=it,last_initial=li,last_soil=ls,last_phase=lp)
   if not report['produced']:
    assert raw==(directory/f'CASE50-{index}-failed_default.bin').read_bytes()and not p['candidate_available'];reports.append(report);continue
   inter=next(lines).split();assert len(inter)==9 and inter[:5]==['INTERFACE50','T','F','T','T'];ts=EX(float(inter[5]));wm=D(inter[6]);heat=float(inter[7]);closure=D(inter[8])
   transfer=next(lines).split();assert transfer[0]=='TRANSFER50'and len(transfer)==5;observed_receive,observed_exterior=map(EX,map(float,transfer[1:3]));observed_mass,observed_heat=map(D,transfer[3:])
   h=next(lines).split();assert h[0]=='JOINT'and len(h)==23;v=list(map(float,h[1:]));q=read_request(lines);soil=read_result(lines,2)
   wanted=copy.deepcopy(q0);wanted['contact'][0]=c['k'];wanted['contact_t'][0]=float(ts);wanted['contact_available'][0]=True;assert same(q,wanted);maximum=max(maximum,cell(q,soil))
   assert p['candidate']==v[:3]and p['candidate'][1]>0 and p['temperature_available']and p['heated'][2]==float(ts)and p['liquid_export']==0 and q['water_face'][0]==0
   pd=inventory(p['candidate'],c['cp'])-inventory([c['liquid'],c['ice'],c['t']],c['cp'])
   sd=S*(stock(q,q['water1'],soil['temperature'])-stock(q,q['water0'],q['temperature0']));soil_boundary=S*exterior(q,soil['temperature'])
   qa,parts=atmosphere(atmosphere_input(c),ts);contact=S*EX(c['k'])*(EX(soil['temperature'][0])-ts)
   incoming=EX(c['snow'])*(-333580+EX(c['cp'])*EX(c['snow_t']))+EX(c['rain'])*4180*EX(c['rain_t']);vapor=EX(p['vapor_export'])*(2501000+1819*EX(p['vapor_export_t']))
   phase_boundary=qa+incoming-vapor;true_exterior=soil_boundary+phase_boundary;whole=sd+pd-true_exterior;fresh_closure=EX(heat)-qa-contact;whole_water=water(q,c,p)
   assert abs(whole)<=LIMIT and abs(sd-soil_boundary+contact)<=LIMIT and abs(pd-phase_boundary-contact)<=LIMIT and abs(fresh_closure)<=TARGET and abs(whole_water)<=MASS
   assert abs(closure-fresh_closure)<D('1e-24')and abs(wm-whole_water)<D('1e-28');assert observed_mass==observed_heat==observed_receive==0
   assert abs(observed_exterior-true_exterior)<=EX(4*math.ulp(float(true_exterior)))+D('1e-20');maxwhole=max(maxwhole,abs(whole))
   fresh=[contact,D(0),D(0),sd,pd,soil_boundary,qa,whole,*parts,D(0),D(0),incoming,vapor,D(0),phase_boundary];assert len(fresh)==18
   for actual,wanted in zip(v[4:],fresh):assert abs(EX(actual)-wanted)<=EX(4*math.ulp(actual))+D('1e-20'),(index,actual,str(wanted))
   semantic=phase_qualify(dict(name=case['name']+'-actual-final',status=0,input=phase_input(c,heat)),p);ideal=joint(c,q,p);assert D(ideal['liquid_export'])<=MASS
   report.update(independent_full_external_energy_J_m2=str(whole),independent_global_water_kg_m2=str(whole_water),independent_phase_heat_closure_J_m2=str(fresh_closure),actual_final_phase_parent=semantic,independent_dense_caloric_graph=ideal)
   finals[index]=(q,soil,raw,heat);reports.append(report)
  assert next(lines,None)is None
  soils={int(n):(q,r)for n,dt,q,r in frames(directory/'SOIL_PARENT.txt')}
  for q,r in soils.values():assert r['produced'];maximum=max(maximum,cell(q,r))
  roles=[r.split()for r in(directory/'PARENT_ROLES.txt').read_text().splitlines()];forcings={int(w[1]):w for line in(directory/'OPEN_FORCING.txt').read_text().splitlines()if(w:=line.split())};seen=[];phase_reports=[];phase_packets={};initials=[];bound=None
  for row in roles:
   assert len(row)==10;ci,stage,serial,pi,ss,initial_status,ps=map(int,row[:7]);assert 0<=ci<=16 and stage in [0,1,2,3,4];c=cases[max(ci,1)-1]['input']
   if stage==0:
    assert serial==0;record=Record((directory/f'INITIAL49-{ci}.bin').read_bytes());p=record.phase();assert record.at==len(record.body)and p['status']==initial_status
    if ci==10:assert initial_status==3101 and not p['candidate_available']and not p['evaluated']
    else:
     assert initial_status==0 and p['candidate_available'];near(p['candidate'],graph(EX(c['liquid'])+EX(c['ice']),inventory([c['liquid'],c['ice'],c['t']],c['cp']),c['cp'],c['tmin'],c['tmax']))
    initials.append(ci);continue
   if stage==1:
    assert serial>0 and soils[serial][1]['status']==ss and soils[serial][1]['produced']==(row[7]=='T');seen.append(serial);continue
   f=forcings[pi];assert list(map(int,f[:3]))==[ci,pi,serial];values=list(map(float,f[3:10]));assert values[:4]==[c['snow'],c['rain'],c['snow_t'],c['rain_t']]and values[5:]==[c['sublimation'],c['retention']]and f[10:]==['T'if c[k]else'F'for k in ['open_known','snow_t_known','rain_t_known']]
   body=(directory/f'OPEN49-{ci}-{pi}.bin').read_bytes();p=Record(body).result();assert p['status']==ps and p['candidate_available']==(row[9]=='T');heat=values[4]
   semantic=phase_qualify(dict(name=f'case{ci}-parent{pi}',status=ps,input=phase_input(c,heat)),p);classification=None;wr=qr=None
   if stage==3:
    assert serial==0 and row[7]=='F'and not p['candidate_available']
    if ps==3306:
     assert p['parent_status']==3105;sub=p['after_sublimation'];mass=EX(sub[0])+EX(sub[1]);target=inventory(sub,c['cp'])+EX(p['remaining_heat']);lo=mass*(-333580+EX(c['cp'])*EX(c['tmin']));hi=mass*4180*EX(c['tmax']);assert target<lo or target>hi;classification='UNAVAILABLE_CALORIC_RANGE_NO_SOIL_CALL'
    else:
     assert ps==3305 and c['sublimation']>0;mix=p['mixed'];needed=EX(c['sublimation'])*(2501000+1819*EX(mix[2])+333580-EX(c['cp'])*EX(mix[2]));assert c['sublimation']>mix[1]or EX(heat)<needed;classification='ACTUAL_SUBLIMATION_UNAVAILABLE_NO_SOIL_CALL'
   elif stage==4:
    assert serial==0 and row[7]=='F'and ps==0 and p['candidate_available']and(p['liquid_export']>0 or p['candidate'][1]<=0 or not p['temperature_available']);classification='ACTUAL_AVAILABLE_PHASE_OUTSIDE_ZERO_EXPORT_POSITIVE_ICE_DOMAIN_NO_SOIL_CALL'
   else:
    assert serial>0 and ps==0 and p['candidate'][1]>0 and p['temperature_available']and p['liquid_export']==0;q,r=soils[serial];assert q['contact_t'][0]==p['heated'][2]and q['water_face'][0]==0 and not q['water_boundary_available'][0]
    qa,_=atmosphere(atmosphere_input(c),EX(p['heated'][2]));contact=S*EX(c['k'])*(EX(r['temperature'][0])-EX(p['heated'][2]));qr=EX(heat)-qa-contact;wr=water(q,c,p);assert abs(wr)<=MASS
    if ci==12 and bound is None:bound=no_root(c,q,p)
   phase_reports.append(dict(case=ci,phase_ordinal=pi,stage=stage,soil_ordinal=serial,actual_status=ps,actual_produced=p['candidate_available'],role=classification,independent_global_water_kg_m2=str(wr)if wr is not None else None,independent_phase_source_closure_J_m2=str(qr)if qr is not None else None,independent=semantic));phase_packets[pi]=(ci,serial,body,heat)
  assert seen==list(range(1,len(soils)+1))and bound is not None
  for i,report in enumerate(reports,1):
   subset=[r for r in roles if int(r[0])==i];assert[sum(int(r[1])==0 for r in subset),sum(int(r[1])==1 for r in subset),sum(int(r[1])in[2,3,4]for r in subset)]==[report[k]for k in ['actual_initial_calls','actual_soil_calls','actual_phase_calls']]
   for stages,key,col in [([0],'last_initial',5),([1],'last_soil',4),([2,3,4],'last_phase',6)]:
    actual=[r for r in subset if int(r[1])in stages];assert report[key]==(int(actual[-1][col])if actual else-1)
   if i in finals:
    q,r,raw,heat=finals[i];assert any(ci==i and serial in soils and body==raw and h==heat and same(soils[serial][0],q)and same(soils[serial][1],r)for ci,serial,body,h in phase_packets.values())
  result=dict(status='INDEPENDENT_100_DIGIT_PERSISTENT_PHASE_TRUE_STOCK_EXTERIOR_ALL_REAL_PARENTS_AND_DECLARED_NEGATIVES_PASS',actual_reader_source=scope['actual_source'],original_actual_build_source=execution['actual_build_source'],original_actual_execution_source=execution['actual_execution_source'],original_scenario_sha256=execution['scenario_sha256'],positive_cases=4,negative_cases=12,actual_initial_parents=len(initials),actual_soil_parents=len(soils),actual_phase_parents=len(phase_reports),phase_only_unavailable_parents=sum(r['stage']==3 for r in phase_reports),phase_only_available_outside_domain_parents=sum(r['stage']==4 for r in phase_reports),maximum_parent_cell_J_cm2=str(maximum),maximum_full_external_energy_J_m2=str(maxwhole),reports=reports,phase_parents=phase_reports,independent_excessive_heat_no_root_bound=bound,original_periods_repeated=0,compiler_executions=0,model_executions=0,actual_original_water_runtime_qualified=False,whole_transition_owner_or_native_codec_qualified=False,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+chr(10));print({k:v for k,v in result.items()if k not in ['reports','phase_parents']});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.directory,a.output)
