"""Literal independently specified bare arithmetic; new runtime actor labels only."""
import copy
from decimal import Decimal as D
from app.soil_energy08.protocol import read_request,read_result
from tests.nomacro_energy46.reference import EX,stock,fields,cells,fixed,skin,optical
from tests.nomacro_energy45.reference import exterior_without_skin
from tests.nomacro_energy47.read_application import linear_parent
LIMIT=D('1e-9');TARGET=D('1e-10')
def read(directory,records,execution):
 parent_counts={};serial=0;roles={};best={};refusal=[];maxcell=D(0)
 with (directory/'original/energy49-parents.txt').open() as lines:
  for line in lines:
   h=line.split();assert len(h)==9 and h[0]=='PARENT49';index,stage,number,status=map(int,h[1:5]);produced=h[5]=='T';x=EX(float(h[6]));assert number==serial+1 and stage in [0,1];serial=number;rec=records[index];assert list(map(float,h[7:]))==[rec['clock'],rec['dt']];parent_counts[index,stage]=parent_counts.get((index,stage),0)+1
   at=next(lines).split();expected=rec['atmos'][:]
   if stage:assert execution['probe_step']==index;expected[0]=10000000.
   assert at[0]=='ATMOS46' and list(map(float,at[1:]))==expected;af=fields(dict(atmosphere=expected,bare_water=[0,15,rec['w']['evaporation'],0,rec['w']['soil_contact']]))
   fw=next(lines).split();assert fw[0]=='FORCING' and fw[9:]==['T']*4;w=dict(zip(['radiation','air_contact','air_temperature','soil_contact','rain','rain_temperature','evaporation','runoff'],map(float,fw[1:9])));c=read_request(lines);expected_c=copy.deepcopy(rec['c'])
   for key in ['contact','contact_t','water_boundary_t']:expected_c[key][0]=0.
   for key in ['contact_available','water_boundary_available']:expected_c[key][0]=False
   assert c==expected_c;assert {k:v for k,v in w.items() if k not in ['radiation','air_contact','air_temperature']}=={k:v for k,v in rec['w'].items() if k not in ['radiation','air_contact','air_temperature']};assert w['air_contact']==expected[6]/10000 and w['air_temperature']==15;opt=optical(af,x);qa=sum(opt[:2])-opt[2];assert abs(EX(w['radiation'])-qa/10000)<=LIMIT/16
   if produced:
    assert status==0;b=next(lines).split();assert b[0]=='BARE' and len(b)==9;ts,air,rain,vap,runoff,mass,sk,total=map(EX,map(float,b[1:]));actual=read_request(lines);soil=read_result(lines,len(c['dz']));assert actual==fixed(c,w,ts) and soil['produced'];t=soil['temperature'];maxcell=max(maxcell,cells(actual,t));fresh=skin(c,w,list(map(EX,t)),ts);delta=stock(c,c['water1'],t)-stock(c,c['water0'],c['temperature0']);outer=exterior_without_skin(c,t)+EX(w['radiation'])+EX(w['air_contact'])*(EX(w['air_temperature'])-ts)+EX(c['water_cp'])*EX(w['rain'])*EX(w['rain_temperature'])-EX(w['evaporation'])*(D(2501)+EX(1.819)*ts)-EX(c['water_cp'])*EX(w['runoff'])*ts;assert abs(fresh)<=LIMIT and abs(delta-outer)<=LIMIT and abs(sk-fresh)<=LIMIT/16 and abs(total-(delta-outer))<=LIMIT/16
    actualopt=optical(af,ts);gap=abs(sum(actualopt[:2])-actualopt[2]-qa)
    if stage==0 and (index not in best or gap<best[index]['gap']):best[index]=dict(gap=gap,soil=soil,skin=ts,trial=x)
    if stage:refusal.append(dict(index=index,trial_skin_C=str(x),returned_skin_C=str(ts)))
   else:
    assert status==6 and stage==0 and parent_counts[index,stage]>1;proof=linear_parent(c,w);assert min(proof)<0 and proof[0]-x<0
   role=str(status)+('_produced' if produced else '_unavailable');roles[role]=roles.get(role,0)+1
 for index,rec in records.items():
  if rec['kind']!=2:continue
  assert parent_counts[index,0]==rec['calls'];assert best[index]['soil']==rec['r'] and best[index]['skin']==EX(rec['c']['contact_t'][0]) and best[index]['gap']<=TARGET
 if execution['probe_step']:assert len(refusal)==2 and parent_counts[execution['probe_step'],1]==2 and all(D(q['returned_skin_C'])>D(q['trial_skin_C']) for q in refusal)
 return dict(actual_bare_parents=serial,parent_roles=roles,maximum_cell_J_cm2=str(maxcell),refusal_parents=refusal,best=best,parent_counts=parent_counts)
