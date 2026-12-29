"""Independent actual cells, caloric stages, explicit drain and phase-heat root."""
import argparse,copy,hashlib,json,math,pathlib,sys
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy48.source import check
from app.soil_energy08.protocol import frames,read_request,read_result
from tests.nomacro_energy39.reference import stock,exterior,atmosphere,same,E08
from tests.nomacro_energy42.reference import phase_input,atmosphere_input,joint
from tests.nomacro_energy33.reference import Record,qualify as phase_qualify,inventory,graph,near
EX=lambda v:D.from_float(float(v));H=lambda b:hashlib.sha256(b).hexdigest();LIMIT=D('1e-5');MASS=D('1e-12');TARGET=D('1e-10')
def phase_stock(s,cp):return D(0) if not s[0] and not s[1] else inventory(s,cp)
def water(q,c,p):
 soil=10*sum((EX(dz)*(EX(b)-EX(a)) for dz,a,b in zip(q['dz'],q['water0'],q['water1'])),D(0))
 port=10*(EX(q['water_face'][0])-EX(q['water_face'][-1])+sum((EX(a)-EX(b) for a,b in zip(q['water_in'],q['water_out'])),D(0)))
 phase=EX(p['candidate'][0])+EX(p['candidate'][1])-EX(c['liquid'])-EX(c['ice'])-EX(c['snow'])-EX(c['rain'])+EX(p['vapor_export'])+EX(p['liquid_export'])
 return soil-port+phase
def cell(q,r):
 assert r['produced'];v=E08.solve(q,r['temperature']);res=max(abs(D(x)) for x in v['cell_residual']);assert res<=D('1e-9') and abs(D(v['column_residual']))<=D('1e-9')
 for actual,key in [('storage','storage'),('external','external'),('conductive','conductive'),('water','water'),('gas','gas'),('residual','residual')]:
  for a,b in zip(r[actual],v['ledger'][key]):assert abs(EX(a)-D(b))<=EX(4*math.ulp(a))+D('1e-20')
 return res
def read(directory,output):
 scope=check();execution=json.loads((directory/'EXECUTION.json').read_bytes());assert execution['returncode']==0 and execution['actual_reported_cases']==9;matrix=json.loads((directory/'SCENARIOS.json').read_bytes());cases=matrix['cases'];assert len(cases)==9;rows=iter((directory/'STDOUT.txt').read_text().splitlines());reports=[];finals={};maximum=D(0);maxwhole=D(0)
 with localcontext() as ctx:
  ctx.prec=100
  for index,case in enumerate(cases,1):
   c=case['input'];h=next(rows).split();assert len(h)==13 and h[0]=='CASE';ident,mode,status,ni,ns,np,it,li,ls,lp=map(int,h[1:11]);assert ident==index and mode==c['mode'] and status==case['expected_status'] and (h[11]=='T')==case['expected_produced'] and h[12]=='F';q0=read_request(rows);assert q0['dz']==[5.,10.] and q0['temperature0']==[15.,15.] and q0['water0']==[.25,.25]
   raw=(directory/f'CASE48-{index}-observed.bin').read_bytes();assert raw==(directory/f'CASE48-{index}-plain.bin').read_bytes() and (directory/f'CASE48-{index}-retry.bin').read_bytes()==(directory/'DIRECT_REFERENCE_PHASE.bin').read_bytes();p=Record(raw).result();report=dict(case=index,name=case['name'],status=status,produced=h[11]=='T',actual_initial_calls=ni,actual_soil_calls=ns,actual_phase_calls=np,scalar_iterations=it,last_initial=li,last_soil=ls,last_phase=lp)
   if not report['produced']:
    assert raw==(directory/f'CASE48-{index}-failed_default.bin').read_bytes() and not p['candidate_available'];reports.append(report);continue
   f=next(rows).split();assert len(f)==9 and f[0]=='INTERFACE48' and f[1]=='T' and f[3]=='T';available,empty=f[4]=='T',f[2]=='T';surface=float(f[5]);wm=D(f[6]);heat=float(f[7]);closure=D(f[8]);assert empty==case['expected_empty_phase'] and available!=empty
   h=next(rows).split();assert h[0]=='JOINT' and len(h)==23;v=list(map(float,h[1:]));q=read_request(rows);soil=read_result(rows,len(q['dz']));wanted=copy.deepcopy(q0);wanted['contact'][0]=c['k'];wanted['contact_t'][0]=surface;wanted['contact_available'][0]=True;assert same(q,wanted);maximum=max(maximum,cell(q,soil));assert p['candidate_available'] and p['export_available'] and p['candidate']==v[:3] and p['temperature_available']==available and surface==p['heated'][2]
   if empty:assert p['candidate']==[0.,0.,0.]
   phase0=phase_stock([c['liquid'],c['ice'],c['t']],c['cp']);phase1=phase_stock(p['candidate'],c['cp']);pd=phase1-phase0;sd=10000*(stock(q,q['water1'],soil['temperature'])-stock(q,q['water0'],q['temperature0']));se=10000*exterior(q,soil['temperature']);qa,parts=atmosphere(atmosphere_input(c),EX(surface));used,_=atmosphere(atmosphere_input(c),EX(v[3]));contact=10000*EX(c['k'])*(EX(soil['temperature'][0])-EX(surface));incoming=EX(c['snow'])*(-333580+EX(c['cp'])*EX(c['snow_t']))+EX(c['rain'])*4180*EX(c['rain_t']);vapor=EX(p['vapor_export'])*(2501000+1819*EX(p['vapor_export_t']));drain=EX(p['liquid_export'])*4180*EX(p['liquid_export_t']);pe=qa+incoming-vapor-drain;whole=sd+pd-se-pe;fresh_closure=EX(heat)-qa-contact;fresh_water=water(q,c,p)
   assert abs(whole)<=LIMIT and abs(sd-se+contact)<=LIMIT and abs(pd-pe-contact)<=LIMIT and abs(fresh_closure)<=TARGET and abs(fresh_water)<=MASS;assert abs(closure-fresh_closure)<D('1e-24') and abs(wm-fresh_water)<D('1e-30');maxwhole=max(maxwhole,abs(whole));contact_law=10000*EX(c['k'])*(EX(surface)-EX(v[3]));temp_law=contact_law-(qa-used);fresh=[contact,contact_law,D(0),sd,pd,se,qa,whole,*parts,qa-used,temp_law,incoming,vapor,drain,pe];assert len(fresh)==18
   for a,b in zip(v[4:],fresh):assert abs(EX(a)-b)<=EX(4*math.ulp(a))+D('1e-20'),(index,a,str(b))
   semantic=phase_qualify(dict(name=case['name']+'-actual-final',status=0,input=phase_input(c,heat)),p);ideal=joint(c,q,p);report.update(empty_bulk_temperature_unavailable=empty,actual_interface_temperature_C=surface,actual_phase_heat_J_m2=heat,independent_phase_heat_closure_J_m2=str(fresh_closure),independent_full_external_energy_J_m2=str(whole),independent_global_water_kg_m2=str(fresh_water),actual_final_phase_parent=semantic,independent_dense_caloric_graph=ideal);finals[index]=(q,soil,raw,heat);reports.append(report)
  assert next(rows,None) is None
  soils={int(n):(q,r) for n,dt,q,r in frames(directory/'SOIL_PARENT.txt')}
  for q,r in soils.values():maximum=max(maximum,cell(q,r))
  roles=[r.split() for r in (directory/'PARENT_ROLES.txt').read_text().splitlines()];forcing={int(w[1]):w for line in (directory/'OPEN_FORCING.txt').read_text().splitlines() if (w:=line.split())};seen=[];phase_reports=[];phase_packets={};initials=[]
  for row in roles:
   assert len(row)==10;ci,stage,serial,pi,ss,initial_status,ps=map(int,row[:7]);assert 0<=ci<=9 and stage in [0,1,2,3];c=cases[max(ci,1)-1]['input']
   if stage==0:
    assert serial==0;record=Record((directory/f'INITIAL48-{ci}.bin').read_bytes());v=record.phase();assert record.at==len(record.body) and v['status']==initial_status==0 and v['candidate_available'];near(v['candidate'],graph(EX(c['liquid'])+EX(c['ice']),phase_stock([c['liquid'],c['ice'],c['t']],c['cp']),c['cp'],c['tmin'],c['tmax']));initials.append(ci);continue
   if stage==1:
    assert serial>0;assert soils[serial][1]['status']==ss and soils[serial][1]['produced']==(row[7]=='T');seen.append(serial);continue
   f=forcing[pi];assert list(map(int,f[:3]))==[ci,pi,serial];values=list(map(float,f[3:10]));assert values[:4]==[c['snow'],c['rain'],c['snow_t'],c['rain_t']] and values[5:]==[c['sublimation'],c['retention']];assert f[10:]==['T' if c[k] else 'F' for k in ['open_known','snow_t_known','rain_t_known']];body=(directory/f'OPEN48-{ci}-{pi}.bin').read_bytes();p=Record(body).result();assert p['status']==ps and p['candidate_available']==(row[9]=='T');heat=values[4];semantic=phase_qualify(dict(name=f'case{ci}-parent{pi}',status=ps,input=phase_input(c,heat)),p);classification=None;wr=None;qr=None
   if stage==3:
    assert serial==0 and row[7]=='F' and not p['candidate_available'] and ps==3306
    sub=p['after_sublimation'];mass=EX(sub[0])+EX(sub[1]);target=phase_stock(sub,c['cp'])+EX(p['remaining_heat'])
    if mass==0:
     assert ci==7 and p['completed_stages']==2 and p['remaining_heat']!=0;classification='EXHAUSTED_BEFORE_NONZERO_REMAINING_HEAT_NO_SOIL_CALL'
    else:
     lo=mass*(-333580+EX(c['cp'])*EX(c['tmin']));hi=mass*4180*EX(c['tmax']);assert p['parent_status']==3105 and (target<lo or target>hi);classification='THERMAL_TARGET_OUTSIDE_DECLARED_STABLE_GRAPH_NO_SOIL_CALL'
   else:
    assert serial>0 and p['candidate_available'] and p['heated'][0]+p['heated'][1]>0;q,r=soils[serial];assert r['produced'] and q['contact_t'][0]==p['heated'][2];qa,_=atmosphere(atmosphere_input(c),EX(p['heated'][2]));contact=10000*EX(c['k'])*(EX(r['temperature'][0])-EX(p['heated'][2]));qr=EX(heat)-qa-contact;wr=water(q,c,p)
    if ci==8:assert abs(wr)>MASS
    else:assert abs(wr)<=MASS
   phase_reports.append(dict(case=ci,phase_ordinal=pi,stage=stage,soil_ordinal=serial,actual_status=ps,actual_produced=p['candidate_available'],unavailable_classification=classification,independent_global_water_kg_m2=str(wr) if wr is not None else None,independent_phase_source_closure_J_m2=str(qr) if qr is not None else None,independent=semantic));phase_packets[pi]=(ci,serial,body,heat)
  assert seen==list(range(1,len(soils)+1))
  for i,report in enumerate(reports,1):
   rr=[r for r in roles if int(r[0])==i];assert [sum(int(r[1])==0 for r in rr),sum(int(r[1])==1 for r in rr),sum(int(r[1]) in [2,3] for r in rr)]==[report[k] for k in ['actual_initial_calls','actual_soil_calls','actual_phase_calls']]
   for stages,key,col in [([0],'last_initial',5),([1],'last_soil',4),([2,3],'last_phase',6)]:
    actual=[r for r in rr if int(r[1]) in stages];assert report[key]==(int(actual[-1][col]) if actual else -1)
   if i in finals:
    q,r,raw,heat=finals[i];assert any(ci==i and serial in soils and body==raw and h==heat and same(soils[serial][0],q) and same(soils[serial][1],r) for ci,serial,body,h in phase_packets.values())
  result=dict(status='INDEPENDENT_100_DIGIT_TERMINAL_DRAIN_COMPONENT_ALL_REAL_PARENTS_AND_DECLARED_NEGATIVES_PASS',actual_reader_source=scope['actual_source'],original_actual_build_source=execution['actual_build_source'],original_actual_execution_source=execution['actual_execution_source'],original_scenario_sha256=execution['scenario_sha256'],positive_cases=2,negative_cases=7,actual_initial_parents=len(initials),actual_soil_parents=len(soils),actual_phase_parents=len(phase_reports),phase_only_no_soil_parents=sum(r['stage']==3 for r in phase_reports),maximum_parent_cell_J_cm2=str(maximum),maximum_full_external_energy_J_m2=str(maxwhole),reports=reports,phase_parents=phase_reports,original_model_periods_repeated=0,compiler_executions=0,model_executions=0,actual_original_water_transition_qualified=False,whole_transition_owner_or_native_codec_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k not in ['reports','phase_parents']});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.directory,a.output)
