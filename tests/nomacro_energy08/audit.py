"""Independent physical audit of actual application energy frames, including stock telescoping."""
from pathlib import Path
from decimal import Decimal as D, localcontext
import argparse,hashlib,importlib.util,json,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08.protocol import frames
spec=importlib.util.spec_from_file_location('energy_reference',ROOT/'reference/soil-energy08/oracle.py');ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)

def stock(c,t,water):
 return sum((ref.exact(c['dz'][i])*(ref.exact(c['solid'][i])+ref.exact(c['water_cp'])*ref.exact(water[i])+ref.exact(c['gas_cp'])*(ref.exact(c['porosity'][i])-ref.exact(water[i])))*(ref.exact(t[i])-ref.exact(c['reference'])) for i in range(len(t))),D(0))

def audit(path):
 with localcontext() as ctx:
  ctx.prec=100;maxcell=maxcolumn=maxt=maxprefix=D(0);external=changes=D(0);previous=None;first=None;count=0;daily={};activity={k:0 for k in ['water_face','water_in','water_out','gas_in','gas_out','contact']}
  for t,dt,c,r in frames(path):
   assert r['produced'],'Refused frame cannot qualify an accepted trajectory'
   if first is None:first=stock(c,c['temperature0'],c['water0']);start=t
   if previous:
    pt,pdt,pc,pr=previous
    assert abs(t-(pt+pdt))<=1e-8,'Noncontinuous clock'
    assert c['temperature0']==pr['temperature'],'Thermal state discontinuity'
    assert c['water0']==pc['water1'],'Water state discontinuity'
    for k in ['dz','porosity','solid','water_cp','gas_cp','reference']:assert c[k]==pc[k],'Control volume changed'
   exact=ref.solve(c);actual=ref.solve(c,r['temperature'])
   for key,values in actual['ledger'].items():
    assert len(values)==len(r[key])
    assert max(abs(ref.exact(v)-D(w)) for v,w in zip(r[key],values))<=D('1e-9'),'Reported physical ledger differs: '+key
   cell=max(map(lambda v:abs(D(v)),actual['cell_residual']));column=abs(D(actual['column_residual']))
   error=max(abs(ref.exact(v)-D(w)) for v,w in zip(r['temperature'],exact['temperature']))
   assert cell<=D('1e-9') and column<=D('1e-9') and error<=D('1e-10')
   external+=D(actual['external_energy']);changes+=D(actual['storage_change'])
   final=stock(c,r['temperature'],c['water1']);prefix=final-first-external
   assert abs(prefix)<=D('1e-9'),'Cumulative energy does not close'
   assert abs(final-first-changes)<D('1e-80'),'Stocks do not telescope'
   bucket=daily.setdefault(str(int(t-start+1e-8)),dict(frames=0,residual=D(0)))
   bucket['frames']+=1;bucket['residual']+=D(actual['column_residual'])
   for k in activity:activity[k]+=sum(v!=0 for v in c[k])
   maxcell=max(maxcell,cell);maxcolumn=max(maxcolumn,column);maxt=max(maxt,error);maxprefix=max(maxprefix,abs(prefix));previous=(t,dt,c,r);count+=1
  assert count
  return dict(status='PASS',frames=count,actual_source_auditor=__import__('subprocess').check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),trace_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),start=start,end=t+dt,max_cell_J_cm2=str(maxcell),max_column_J_cm2=str(maxcolumn),max_temperature_error_K=str(maxt),max_cumulative_J_cm2=str(maxprefix),final_cumulative_J_cm2=str(prefix),storage_change_J_cm2=str(final-first),external_energy_J_cm2=str(external),daily={k:dict(frames=v['frames'],residual_J_cm2=str(v['residual'])) for k,v in daily.items()},activity=activity,reference='E08-REF-v1; fixed liquid/gas soil volume only',whole_SWAP_energy_qualified=False)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('trace',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();result=audit(a.trace);a.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result))
