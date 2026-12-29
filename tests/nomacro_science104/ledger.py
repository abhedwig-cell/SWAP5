"""Independent fixed-origin external-port inventory; no executable/model starts."""
import argparse,copy,hashlib,importlib.util,io,json,subprocess,sys,zipfile
from decimal import Decimal as D,localcontext
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from app.soil_energy08.protocol import frames
from tests.nomacro_energy08.audit import stock
spec=importlib.util.spec_from_file_location('surface104_reference',R/'reference/soil-energy08/oracle.py')
ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)
H=lambda b:hashlib.sha256(b).hexdigest()
E=D('1e-9');M=D('1e-12');T=D('1e-10')
def blob(ref,path):return subprocess.check_output(['git','cat-file','blob',ref+':'+path],cwd=R)

def records(z,prefix):
 soil=list(frames(zipfile.Path(z,prefix+'energy08-trace.txt')))
 skin=z.read(prefix+'energy16-surface.txt').decode().splitlines();assert len(soil)==len(skin)>0
 rows=[]
 for frame,line in zip(soil,skin):
  parts=line.split();assert parts[0]=='ENERGY16_SURFACE' and len(parts)==21
  v=list(map(float,parts[1:]));assert v[:2]==list(frame[:2])
  rows.append((frame,v))
 return rows

def audit(rows,control=None,keep=False):
 with localcontext() as ctx:
  ctx.prec=100;ex=D.from_float;cw=ex(4.18);cv=ex(1.819);l0=ex(2501.)
  first=None;previous=None;external=D(0);waterexternal=D(0);gasexternal=D(0)
  maxcell=maxcolumn=maxskin=maxprefix=maxmass=maxwaterprefix=maxt=D(0);kept=[]
  ports={k:D(0) for k in ['radiation','air','rain','vapor','runoff','bottom_heat','bottom_water','bottom_gas','distributed_water','distributed_gas']}
  for index,((time,dt,c,q),v) in enumerate(rows):
   assert q['produced'] and dt>0 and c['reference']==0 and c['water_cp']==4.18
   assert c['gas_face'][0]==c['heat_into'][0]==0
   if previous:
    pt,pdt,pc,pq=previous
    assert abs(time-(pt+pdt))<=1e-8,'Clock discontinuity'
    assert c['water0']==pc['water1'] and c['temperature0']==pq['temperature'],'State discontinuity'
    for key in ['dz','porosity','solid','water_cp','gas_cp','reference']:assert c[key]==pc[key]
   water0=sum((ex(d)*ex(w) for d,w in zip(c['dz'],c['water0'])),D(0))
   water1=sum((ex(d)*ex(w) for d,w in zip(c['dz'],c['water1'])),D(0))
   if first is None:
    first=stock(c,c['temperature0'],c['water0']);firstwater=water0
    if control=='initial-stock':first+=D('1e-4')
   actual=ref.solve(c,q['temperature']);answer=ref.solve(c)
   cell=max(abs(D(x)) for x in actual['cell_residual']);column=abs(D(actual['column_residual']))
   error=max(abs(ex(a)-D(b)) for a,b in zip(q['temperature'],answer['temperature']))
   assert cell<=E and column<=E and error<=T,'Soil local residual or independent solution'
   radiation,h,ta=v[2:5];rad,air,k,rain,tr,evap,runoff,ts=map(ex,v[5:13])
   assert c['contact'][0]==v[7] and c['contact_t'][0]==c['water_boundary_t'][0]==v[12]
   assert abs(rad-ex(radiation)*ex(dt)/D(10000))<=D('1e-12')
   assert abs(air-ex(h)*ex(dt)*D(86400)/D(10000))<=D('1e-12')
   if control=='radiation-sign':rad=-rad
   if control=='prefix-drift':rad+=D('5e-10')
   if control=='vapor-units':evap*=10
   f=ex(c['water_face'][0]);down=max(f,D(0));up=max(-f,D(0))
   smass=rain+up-down-evap-runoff
   airh=air*(ex(ta)-ts);rainh=cw*rain*tr;vaporh=evap*(l0+cv*ts);runh=cw*runoff*ts
   conduction=k*(ts-ex(q['temperature'][0]));liquid=cw*(down*ts-up*ex(q['temperature'][0]))
   skin=rad+airh+rainh-vaporh-runh-conduction-liquid
   assert abs(smass)*10<=M,'Surface mass'
   assert abs(skin)<=E,'Surface energy'
   p=dict(radiation=rad,air=airh,rain=rainh,vapor=-vaporh,runoff=-runh)
   n=len(q['temperature']);cg=ex(c['gas_cp']);temps=list(map(ex,q['temperature']))
   p['bottom_heat']=ex(c['heat_into'][1])+ex(c['contact'][1])*(ex(c['contact_t'][1])-temps[-1])
   for phase,cp in [('water',cw),('gas',cg)]:
    face=ex(c[phase+'_face'][-1]);donor=ex(c[phase+'_boundary_t'][1]) if face<0 else temps[-1]
    p['bottom_'+phase]=-cp*face*donor
    p['distributed_'+phase]=sum((cp*(ex(c[phase+'_in'][i])*(ex(c[phase+'_source_t'][i])-ex(c['reference']))-ex(c[phase+'_out'][i])*(temps[i]-ex(c['reference']))) for i in range(n)),D(0))
   if control=='omit-vapor':p['vapor']=0
   if control=='omit-gas':p['distributed_gas']=0;p['bottom_gas']=0
   if control=='reverse-vapor':p['vapor']=-p['vapor']
   for key,value in p.items():ports[key]+=value
   step=sum(p.values(),D(0));external+=step
   final=stock(c,q['temperature'],c['water1']);prefix=final-first-external
   assert abs(prefix)<=E,('Fixed-origin system energy',index,str(prefix))
   wexternal=rain-evap-runoff-ex(c['water_face'][-1])+sum((ex(a)-ex(b) for a,b in zip(c['water_in'],c['water_out'])),D(0))
   waterexternal+=wexternal;wprefix=(water1-firstwater-waterexternal)*10
   assert abs(wprefix)<=M,('Fixed-origin liquid mass',index,str(wprefix))
   gmass=sum((ex(a)-ex(b) for a,b in zip(c['gas_in'],c['gas_out'])),D(0))+ex(c['gas_face'][0])-ex(c['gas_face'][-1])
   gasexternal+=gmass
   assert abs((water1-firstwater+gasexternal)*10)<=M,'Fixed-volume dry-gas displacement'
   maxcell=max(maxcell,cell);maxcolumn=max(maxcolumn,column);maxskin=max(maxskin,abs(skin));maxprefix=max(maxprefix,abs(prefix));maxmass=max(maxmass,abs(smass)*10);maxwaterprefix=max(maxwaterprefix,abs(wprefix));maxt=max(maxt,error)
   if keep:kept.append(dict(frame=index,time=time,dt=dt,external_ports_J_cm2={k:str(x) for k,x in p.items()},storage_J_cm2=str(final),prefix_J_cm2=str(prefix),liquid_prefix_kg_m2=str(wprefix),skin_J_cm2=str(skin)))
   previous=(time,dt,c,q)
  assert previous is not None
  return dict(status='PASS',frames=len(rows),max_cell_J_cm2=str(maxcell),max_column_J_cm2=str(maxcolumn),max_skin_J_cm2=str(maxskin),max_system_prefix_J_cm2=str(maxprefix),max_surface_mass_kg_m2=str(maxmass),max_liquid_prefix_kg_m2=str(maxwaterprefix),max_temperature_C=str(maxt),initial_stock_J_cm2=str(first),final_stock_J_cm2=str(final),external_energy_J_cm2=str(external),external_ports_J_cm2={k:str(v) for k,v in ports.items()},final_system_prefix_J_cm2=str(prefix),prefixes=kept)

def run(output):
 pin=json.loads((R/'tests/nomacro_science104/PROSPECTIVE_SURFACE104_V1.json').read_bytes())
 raw=blob(pin['data'],pin['archive']);assert H(raw)==pin['sha256']
 z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;m=json.loads(z.read('MANIFEST.json'))
 assert m['original_source']==pin['original_source'] and m['scientific_workflow_conclusion']=='success'
 observations={};negatives={}
 for aid in pin['original_HTTPs']:
  name='audit/'+str(aid)+'.zip';body=z.read(name);row=m['files'][name];assert len(body)==row['bytes'] and H(body)==row['sha256']
  a=zipfile.ZipFile(io.BytesIO(body));assert a.testzip() is None
  original=json.loads(a.read('qualification/RESULT.json'));assert original['actual_source']==pin['original_source'] and original['all_mass_and_energy_limits_unchanged'] and original['excluded_pair_actual_selections']==0
  full=records(a,'qualification/native/full/original/');cold=records(a,'qualification/native/cold/original/')
  assert [r for r in full if r[0][0]>=full[0][0][0]+1-1e-8]==cold,'Own raw physical cold suffix differs'
  for kind in ['result.end','macro.bin']:
   def native(part):
    checkpoint=zipfile.ZipFile(io.BytesIO(a.read('qualification/native/'+part+'/accepted-column-1-day-2.zip')));assert checkpoint.testzip() is None;return checkpoint.read(kind)
   assert native('full')==native('cold')
  tag=str(aid);observations[tag]=dict(original_HTTP_sha256=H(body),original_source=original['actual_source'],optimization=original['optimization'],full=audit(full,keep=True),cold=audit(cold,keep=True),own_complete_native_cold_exact=True)
  negatives[tag]={}
  for control in ['initial-stock','radiation-sign','omit-vapor','reverse-vapor','vapor-units','omit-gas','prefix-drift']:
   try:audit(full,control)
   except AssertionError as e:negatives[tag][control]=str(e)
   else:raise AssertionError(('Undiscriminating read control',tag,control))
 report=dict(status='SURFACE104_ORIGINAL_FOUR_NATIVE_FIXED_ORIGIN_FULL_DECLARED_SYSTEM_ENERGY_PASS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),pin=pin,observations=observations,read_controls=negatives,negative_controls=sum(map(len,negatives.values())),model_executions=0,compiler_executions=0,current_public_runtime_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8');print(json.dumps({k:report[k] for k in ['status','negative_controls','model_executions','whole_SWAP_energy_qualified']}));return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);run(p.parse_args().output)
