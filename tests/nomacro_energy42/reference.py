"""Independent 100-digit cells, all actual phase parents and full open-energy root."""
import argparse,copy,hashlib,json,math,pathlib,subprocess,sys
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy39.reference import request,stock,exterior,dense,atmosphere,same,E08
from app.soil_energy08.protocol import read_result,frames
from tests.nomacro_energy33.reference import Record,qualify as phase_qualify,inventory,graph,near
EX=lambda x:D.from_float(float(x));H=lambda b:hashlib.sha256(b).hexdigest();LIMIT=D('1e-5');MASS=D('1e-12')
def atmosphere_input(c):return dict(shortwave=c['shortwave'],longwave=c['longwave'],seconds=c['seconds'],albedo=c['albedo'],emissivity=c['emissivity'],sigma=c['sigma'],air_contact=c['air_contact'],air_t=c['air_t'])
def phase_input(c,heat):
 return dict(cp=c['cp'],tmin=c['tmin'],tmax=c['tmax'],known=c['phase_known'],owner=c['phase_owner'],liquid=c['liquid'],ice=c['ice'],t=c['t'],tk=c['phase_temperature_known'],snow=c['snow'],rain=c['rain'],snow_t=c['snow_t'],rain_t=c['rain_t'],heat=heat,subl=c['sublimation'],retention=c['retention'],fk=c['open_known'],fo=c['open_owner'],sk=c['snow_t_known'],rk=c['rain_t_known'])
def phase_energy(s,cp):return inventory(s,cp)
def joint(c,q,packet):
 # Independently validated actual mixing and sublimation parent outputs are
 # inputs to a new dense-response/caloric graph equation, not the observed
 # final scalar iterate. Full virtual parent ledgers are rebuilt separately.
 a=copy.deepcopy(q);a['contact_t'][0]=0.;zero=dense(a);a['contact_t'][0]=1.;one=dense(a);slope=[b-a for a,b in zip(zero,one)]
 sub=packet['after_sublimation'];mass=EX(sub[0])+EX(sub[1]);u0=phase_energy(sub,c['cp']);latent=EX(packet['allocated_sublimation_heat']);f=atmosphere_input(c)
 def point(y):
  if y<0:l=D(0);i=mass;t=-y*EX(c['tmin'])
  elif y<=1:l=mass*y;i=mass-l;t=D(0)
  else:l=mass;i=D(0);t=(y-1)*EX(c['tmax'])
  soil=[a+b*t for a,b in zip(zero,slope)];qa,_=atmosphere(f,t);contact=D(10000)*EX(c['k'])*(soil[0]-t)
  value=l*4180*t+i*(-333580+EX(c['cp'])*t)-u0-qa-contact+latent
  return value,[l,i,t],soil
 lo,hi=D(-1),D(2);assert point(lo)[0]<=0<=point(hi)[0]
 for _ in range(384):
  mid=(lo+hi)/2
  if point(mid)[0]<0:lo=mid
  else:hi=mid
 value,hot,soil=point((lo+hi)/2);drain=max(D(0),hot[0]-EX(c['retention'])*hot[1]);candidate=[hot[0]-drain,hot[1],hot[2]]
 assert abs(phase_energy([float(x) for x in candidate],c['cp'])-phase_energy(packet['candidate'],c['cp']))<=LIMIT
 assert max(abs(EX(a)-b) for a,b in zip(packet['heated'],hot))<=MASS+LIMIT/max(D(1),mass*min(D(4180),EX(c['cp'])))
 return dict(heated=list(map(str,hot)),candidate=list(map(str,candidate)),soil_temperature=list(map(str,soil)),liquid_export=str(drain),dense_reference_solves=2,independent_graph_bisections=384,root_residual_J_m2=str(value))
def read(directory,output):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 execution=json.loads((directory/'EXECUTION.json').read_bytes());assert execution['returncode']==0
 suite=json.loads((directory/'SCENARIOS.json').read_bytes());cases=suite['cases'];assert len(cases)==suite['positive_cases']+suite['negative_cases'] and sum(c['expected_status']==0 for c in cases)==suite['positive_cases']
 rows=iter((directory/'STDOUT.txt').read_text().splitlines());observations={};reports=[];maximum=D(0);maxwhole=D(0);maxphase=D(0)
 with localcontext() as ctx:
  ctx.prec=100
  for index,case in enumerate(cases,1):
   c=case['input'];h=next(rows).split();assert len(h)==13 and h[0]=='CASE';ident,mode,status,initial_calls,soil_calls,phase_calls,iterations,last_initial,last_soil,last_phase=map(int,h[1:11]);assert ident==index and mode==c['mode'] and status==case['expected_status']
   produced=h[11]=='T';assert produced==(status==0) and h[12]=='F';q0=request(rows)
   packet=Record((directory/f'CASE42-{index}-observed.bin').read_bytes()).result();assert (directory/f'CASE42-{index}-observed.bin').read_bytes()==(directory/f'CASE42-{index}-plain.bin').read_bytes()
   assert (directory/f'CASE42-{index}-retry.bin').read_bytes()==(directory/'DIRECT_REFERENCE_PHASE.bin').read_bytes()
   report=dict(case=index,name=case['name'],status=status,produced=produced,actual_initial_calls=initial_calls,actual_soil_calls=soil_calls,actual_phase_calls=phase_calls,last_initial=last_initial,last_soil=last_soil,last_phase=last_phase)
   if not produced:
    assert (directory/f'CASE42-{index}-observed.bin').read_bytes()==(directory/f'CASE42-{index}-failed_default.bin').read_bytes() and not packet['candidate_available']
   else:
    h=next(rows).split();assert len(h)==23 and h[0]=='JOINT';v=list(map(float,h[1:]));q=request(rows);soil=read_result(rows,3);assert soil['produced'] and soil['status']==0 and q['contact'][0]==c['k'] and q['contact_t'][0]==v[3]
    wanted=copy.deepcopy(q0);wanted['contact'][0]=c['k'];wanted['contact_t'][0]=v[3];wanted['contact_available'][0]=True;assert same(q,wanted)
    observed=E08.solve(q,soil['temperature']);res=max(abs(D(x)) for x in observed['cell_residual']);assert res<=D('1e-9') and abs(D(observed['column_residual']))<=D('1e-9');maximum=max(maximum,res)
    assert packet['candidate_available'] and packet['export_available'] and packet['candidate']==v[:3] and v[1]>0
    u0=phase_energy([c['liquid'],c['ice'],c['t']],c['cp']);u1=phase_energy(v[:3],c['cp']);phase_change=u1-u0
    soil_change=D(10000)*(stock(q,q['water1'],soil['temperature'])-stock(q,q['water0'],q['temperature0']));soil_ext=D(10000)*exterior(q,soil['temperature'])
    qa,parts=atmosphere(atmosphere_input(c),EX(v[2]));used,_=atmosphere(atmosphere_input(c),EX(v[3]));contact=D(10000)*EX(c['k'])*(EX(soil['temperature'][0])-EX(v[3]))
    incoming=(EX(c['snow'])*(-333580+EX(c['cp'])*EX(c['snow_t'])) if c['snow'] else D(0))+(EX(c['rain'])*4180*EX(c['rain_t']) if c['rain'] else D(0))
    vapor=EX(packet['vapor_export'])*(2501000+1819*EX(packet['vapor_export_t']));drain=EX(packet['liquid_export'])*4180*EX(packet['liquid_export_t']);phase_ext=qa+incoming-vapor-drain;whole=soil_change+phase_change-soil_ext-phase_ext
    mass=EX(v[0])+EX(v[1])+EX(packet['vapor_export'])+EX(packet['liquid_export'])-EX(c['liquid'])-EX(c['ice'])-EX(c['snow'])-EX(c['rain']);assert abs(mass)<=MASS
    assert abs(soil_change-soil_ext+contact)<=LIMIT and abs(phase_change-phase_ext-contact)<=LIMIT and abs(whole)<=LIMIT;maxwhole=max(maxwhole,abs(whole))
    contact_law=D(10000)*EX(c['k'])*(EX(v[2])-EX(v[3]));law=contact_law-(qa-used)
    assert max(abs(contact_law),abs(qa-used),abs(law),abs(EX(v[6])))<=LIMIT
    fresh=[contact,contact_law,EX(v[6]),soil_change,phase_change,soil_ext,qa,whole,*parts,qa-used,law,incoming,vapor,drain,phase_ext]
    assert len(fresh)==18
    for a,b in zip(v[4:],fresh):assert abs(EX(a)-b)<=LIMIT/16,(index,a,str(b))
    actual_heat=EX(packet['thermal_inverse']['ledger']['net_energy'][0])+EX(packet['allocated_sublimation_heat']);assert abs(actual_heat-EX(float(used+contact)))<=LIMIT/16
    semantic=phase_qualify(dict(name=case['name']+'-actual-final-open-parent',status=0,input=phase_input(c,float(used+contact))),packet)
    independent=joint(c,q,packet);report.update(independent_mass_residual_kg_m2=str(mass),independent_full_external_residual_J_m2=str(whole),independent_phase_external_J_m2=str(phase_ext),independent_atmospheric_parts_J_m2=list(map(str,parts)),independent_actual_final_open_parent=semantic,independent_joint=independent)
    observations[index]=(q,soil,packet,v)
   reports.append(report)
  assert next(rows,None) is None
  parents=[];parent_lines=iter((directory/'SOIL_PARENT.txt').read_text().splitlines())
  for line in parent_lines:
   h=line.split();assert h[0]=='ENERGY08_STEP' and len(h)==3 and h[2]=='1' and int(h[1])==len(parents)+1
   q=request(parent_lines);r=read_result(parent_lines,3);parents.append((int(h[1]),1,q,r))
  soil_frames={} 
  for serial,(_,_,q,r) in enumerate(parents,1):
   soil_frames[serial]=(q,r)
   if r['produced']:
    value=E08.solve(q,r['temperature']);res=max(abs(D(x)) for x in value['cell_residual']);assert res<=D('1e-9') and abs(D(value['column_residual']))<=D('1e-9');maximum=max(maximum,res)
   elif r['status']==6:assert q['phase_change_active'] or any(t<0 for t in q['temperature0'])
   elif r['status']==4:assert any(v>0 and not known for v,known in zip(q['water_in'],q['water_source_available']))
   else:raise AssertionError(('unverified actual soil refusal',r['status']))
  roles=[r.split() for r in (directory/'PARENT_ROLES.txt').read_text().splitlines()];forcing=[r.split() for r in (directory/'OPEN_FORCING.txt').read_text().splitlines()];forcing={int(r[1]):r for r in forcing};initial_count=phase_count=0;seen=[];phase_reports=[]
  for row in roles:
   assert len(row)==10;case_id,stage,serial,phase_id,soil_status,initial_status,phase_status=map(int,row[:7]);c=cases[case_id-1]['input'];assert stage in [0,1,2]
   if stage==0:
    initial_count+=1;assert serial==0
    record=Record((directory/f'INITIAL42-{case_id}.bin').read_bytes());v=record.phase();assert record.at==len(record.body) and v['status']==initial_status
    if v['candidate_available']:
     assert v['status']==0 and v['evaluated'];prior=[c['liquid'],c['ice'],c['t']];near(v['candidate'],graph(EX(c['liquid'])+EX(c['ice']),phase_energy(prior,c['cp']),c['cp'],c['tmin'],c['tmax']));pe=phase_energy(v['candidate'],c['cp'])-phase_energy(prior,c['cp']);assert abs(pe)<=LIMIT and abs(EX(v['ledger']['energy_column'])-pe)<D('1e-20')
    else:assert not c['phase_known'] or not c['phase_owner']
   elif stage==1:
    q,r=soil_frames[serial];assert r['status']==soil_status and r['produced']==(row[7]=='T');seen.append(serial)
   else:
    phase_count+=1;q,r=soil_frames[serial];assert r['produced'];f=forcing[phase_id];assert list(map(int,f[:3]))==[case_id,phase_id,serial]
    raw=list(map(float,f[3:10]));assert raw[:4]==[c['snow'],c['rain'],c['snow_t'],c['rain_t']] and raw[5:]==[c['sublimation'],c['retention']]
    assert f[10:]==['T' if c[k] else 'F' for k in ['open_known','snow_t_known','rain_t_known']]
    qa,_=atmosphere(atmosphere_input(c),EX(q['contact_t'][0]));contact=D(10000)*EX(c['k'])*(EX(r['temperature'][0])-EX(q['contact_t'][0]));assert EX(raw[4])==EX(float(qa+contact))
    packet=Record((directory/f'OPEN42-{case_id}-{phase_id}.bin').read_bytes()).result();assert packet['status']==phase_status and packet['candidate_available']==(row[9]=='T')
    semantic=phase_qualify(dict(name=cases[case_id-1]['name']+'-actual-parent-'+str(phase_id),status=phase_status,input=phase_input(c,raw[4])),packet)
    if packet['candidate_available']:maxphase=max(maxphase,abs(D(semantic['independent_full_energy_residual_J_m2'])))
    phase_reports.append(dict(case=case_id,phase_ordinal=phase_id,soil_ordinal=serial,actual_status=phase_status,actual_produced=packet['candidate_available'],independent=semantic))
  assert seen==list(range(1,len(parents)+1))
  for index,report in enumerate(reports,1):
   subset=[r for r in roles if int(r[0])==index];counts=[sum(int(r[1])==s for r in subset) for s in [0,1,2]];assert counts==[report[k] for k in ['actual_initial_calls','actual_soil_calls','actual_phase_calls']]
   for stage,key in [(0,'last_initial'),(1,'last_soil'),(2,'last_phase')]:
    last=[r for r in subset if int(r[1])==stage];wanted=int(last[-1][{0:5,1:4,2:6}[stage]]) if last else -1;assert report[key]==wanted
   if report['produced']:
    q,r,packet,v=observations[index];matches=[soil_frames[int(line[2])] for line in subset if int(line[1])==1 and soil_frames[int(line[2])][1]['produced'] and same(soil_frames[int(line[2])][0],q) and same(soil_frames[int(line[2])][1],r)];assert matches
  result=dict(status='INDEPENDENT_100_DIGIT_OPEN_RADIATIVE_PHASE_SOIL_ALL_REAL_INITIAL_SOIL_OPEN_PARENTS_FULL_MASS_EXTERIOR_ENERGY_AND_DENSE_CALORIC_ROOT_PASS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),positive_cases=sum(r['produced'] for r in reports),negative_cases=sum(not r['produced'] for r in reports),actual_initial_parents=initial_count,actual_soil_parents=len(parents),actual_open_phase_parents=phase_count,maximum_soil_cell_J_cm2=str(maximum),maximum_open_parent_energy_J_m2=str(maxphase),maximum_whole_external_energy_J_m2=str(maxwhole),reports=reports,phase_parents=phase_reports,compiler_executions=0,model_periods_executed=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k not in ['reports','phase_parents']});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.directory,a.output)
