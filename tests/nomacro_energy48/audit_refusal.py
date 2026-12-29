"""Read saved real parents at 100 digits; no model, compiler or accepted promotion."""
import argparse,hashlib,json,pathlib,sys
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy48.source import check
from app.soil_energy08.protocol import frames
from tests.nomacro_energy39.reference import stock,exterior,atmosphere,E08
from tests.nomacro_energy33.reference import Record,qualify as phase_qualify,inventory
from tests.nomacro_energy42.reference import phase_input,atmosphere_input
EX=lambda v:D.from_float(float(v));H=lambda b:hashlib.sha256(b).hexdigest()
def audit(trial,output):
 scope=check();execution=json.loads((trial/'EXECUTION.json').read_bytes());assert execution['returncode']!=0 and execution['actual_execution_source']=='9b7c282a4d12f2838ed06067fc7f5b68f7703cc0';matrix=json.loads((trial/'SCENARIOS.json').read_bytes());c=matrix['cases'][0]['input'];assert c['ice']==.001 and c['sublimation']==0 and c['retention']==0
 actual={int(n):(q,r) for n,dt,q,r in frames(trial/'SOIL_PARENT.txt')};rows=[];unavailable=[];maxcell=D(0)
 with localcontext() as ctx:
  ctx.prec=100
  for row in (trial/'OPEN_FORCING.txt').read_text().splitlines():
   w=row.split();case,serial,ordinal=map(int,w[:3]);assert case==0;q,soil=actual[ordinal];assert soil['produced'];fresh=E08.solve(q,soil['temperature']);res=max(abs(D(x)) for x in fresh['cell_residual']);assert res<=D('1e-9');maxcell=max(maxcell,res)
   heat=float(w[7]);assert [float(x) for x in w[3:7]]==[0,0,-5,15] and float(w[8])==float(w[9])==0
   body=(trial/('OPEN48-0-'+str(serial)+'.bin')).read_bytes();p=Record(body).result();phase_case=dict(name='actual-observed-parent-'+str(serial),input=phase_input(c,heat),status=p['status']);old=phase_qualify(phase_case,p)
   if not p['candidate_available']:
    sub=p['after_sublimation'];mass=EX(sub[0])+EX(sub[1]);target=inventory(sub,c['cp'])+EX(p['remaining_heat']);lo=mass*(-333580+EX(c['cp'])*EX(c['tmin']));hi=mass*4180*EX(c['tmax']);assert mass>0 and (target<lo or target>hi);unavailable.append(dict(serial=serial,actual_status=p['status'],parent_status=p['parent_status'],classification='ACTUAL_CALORIC_TARGET_OUTSIDE_DECLARED_STABLE_GRAPH',target_J_m2=str(target),lower_J_m2=str(lo),upper_J_m2=str(hi)));continue
   hot=EX(p['heated'][2]);used=EX(q['contact_t'][0]);k=EX(q['contact'][0]);assert k==EX(c['k']);qa,terms=atmosphere(atmosphere_input(c),hot);qa0,_=atmosphere(atmosphere_input(c),used);contact=10000*k*(EX(soil['temperature'][0])-used);law=10000*k*(hot-used)-(qa-qa0);rounding=EX(heat)-qa0-contact
   phase0=inventory([c['liquid'],c['ice'],c['t']],c['cp']);phase1=D(0) if not p['temperature_available'] else inventory(p['candidate'],c['cp']);drain=EX(p['liquid_export'])*4180*EX(p['liquid_export_t']);whole=10000*(stock(q,q['water1'],soil['temperature'])-stock(q,q['water0'],q['temperature0'])-exterior(q,soil['temperature']))+phase1-phase0-qa+drain
   rows.append(dict(serial=serial,ordinal=ordinal,used_contact_C=str(used),actual_heated_interface_C=str(hot),empty_phase=not p['temperature_available'],liquid_export_kg_m2=p['liquid_export'],actual_parent_record_sha256=H(body),fresh_cell_max_J_cm2=str(res),fresh_law_J_m2=str(law),fresh_rounding_J_m2=str(rounding),fresh_full_external_energy_residual_J_m2=str(whole),original_phase_parent_independent=old))
  assert len(actual)==len(rows)+len(unavailable)==58 and rows;best=min(rows,key=lambda r:abs(D(r['fresh_law_J_m2'])));result=dict(status='ACTUAL_REFUSED_NEW_BASELINE_SAVED_PARENTS_INDEPENDENTLY_READ_NO_PROMOTION',actual_reader_source=scope['actual_source'],original_execution_source=execution['actual_execution_source'],original_EXECUTION_sha256=H((trial/'EXECUTION.json').read_bytes()),actual_soil_parents=len(actual),actual_produced_phase_parents=len(rows),actual_unavailable_phase_parents=len(unavailable),maximum_parent_cell_J_cm2=str(maxcell),best_observed_parent=best,all_observed_produced_parents=rows,all_unavailable_parents=unavailable,numerical_target_J_m2='1e-10',physical_energy_limit_J_m2='1e-5',actual_direct_refusal=(trial/'STDOUT.txt').read_text().splitlines()[0],compiler_executions=0,model_executions=0,accepted_candidate_inferred=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k not in ['all_observed_produced_parents','all_unavailable_parents','best_observed_parent']});print('best observed law J/m2',best['fresh_law_J_m2'],'full external energy J/m2',best['fresh_full_external_energy_residual_J_m2']);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--trial',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();audit(a.trial,a.output)
