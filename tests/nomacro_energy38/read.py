"""Independent actual failed/accepted parents and same-process semantic snapshots."""
import argparse,contextlib,hashlib,io,json,pathlib,subprocess,sys
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08.protocol import frames
from tests.nomacro_energy30.read_application import reference
from tests.nomacro_energy33.reference import inventory,graph,near
H=lambda b:hashlib.sha256(b).hexdigest();ex=D.from_float

def read(directory,output):
 direct=directory/'direct';retry=directory/'retry';fixture=json.loads((directory/'FIXTURE.json').read_bytes());assert not fixture['SWTILL1_SWBOTB9_selected'] and fixture['initial_ice_kg_m2']==100 and fixture['initial_phase_T_C']==-40
 for p in (direct,retry):
  assert json.loads((p/'EXECUTION.json').read_bytes())['returncode']==0
  assert (p/'UNWRAPPED_ORIGINAL_MUTATED.bin').read_bytes()!=(p/'THERMAL_BEFORE.bin').read_bytes()
 for a,b in [('THERMAL_BEFORE.bin','THERMAL_AFTER_REFUSAL.bin'),('INPUT_BEFORE.bin','INPUT_AFTER_REFUSAL.bin'),('BEFORE-owned.bin','AFTER_REFUSAL-owned.bin'),('BEFORE-daily-phase.bin','AFTER_REFUSAL-daily-phase.bin')]:assert (retry/a).read_bytes()==(retry/b).read_bytes()
 final={}
 for n in ['FINAL-owned.bin','FINAL-daily-phase.bin','THERMAL_FINAL.bin','INPUT_FINAL.bin','energy08-trace.txt','energy37-contact-steps.txt']:
  a,b=(direct/n).read_bytes(),(retry/n).read_bytes();assert a==b;final[n]=dict(bytes=len(a),sha256=H(a))
 assert (retry/'TYPED_REFUSAL.txt').read_text().split()==['3202'] and (retry/'TEST_CONTACT_RESULT.txt').read_text().split()==['3202','2','2','6','0','F']
 parents=list(frames(retry/'TEST_SOIL_PARENTS.txt'));assert len(parents)==2 and parents[0][3]['produced'] and parents[0][3]['status']==0 and parents[1][3]['status']==6 and not parents[1][3]['produced'] and 'temperature' not in parents[1][3]
 roles=[row.split() for row in (retry/'TEST_PARENT_ROLES.txt').read_text().splitlines()];assert [list(map(int,r[:4])) for r in roles]==[[0,0,1,0],[1,1,0,3101],[2,1,0,0],[1,2,6,3101]]
 assert [r[4:6] for r in roles]==[['F','T'],['T','F'],['T','T'],['F','F']]
 maximum=D(0)
 with localcontext() as ctx:
  ctx.prec=100
  for _,_,q,r in parents:
   assert q['contact'][0]==1000
   if r['produced']:
    ref=reference.solve(q)
    observed=reference.solve(q,r['temperature']);res=max(abs(D(x)) for x in observed['cell_residual']);assert res<=D('1e-9');maximum=max(maximum,res)
   else:
    try:reference.solve(q)
    except ValueError as error:assert str(error)=='candidate outside liquid-only domain'
    else:raise AssertionError('independent reference accepted the negative-domain parent')
  # Actual stage2 caloric parent follows the produced warm soil probe.
  v=list(map(float,roles[2][6:]));assert v[:6]==[2100.,-50.,50.,0.,100.,-40.]
  prior=v[3:6];amount=v[6];phase=v[7:10];q,r=parents[0][2:];physical=ex(q['contact'][0])*(ex(r['temperature'][0])-ex(q['contact_t'][0]))*10000
  assert abs(ex(amount)-physical)<=D('1e-5');near(phase,graph(D(100),inventory(prior,2100)+ex(amount),2100,-50,50))
  accepted=list(frames(retry/'energy08-trace.txt'));assert len(accepted)==1;clock,dt,q,r=accepted[0];assert clock==1.5 and dt==.01 and r['produced']
  fresh=reference.solve(q,r['temperature']);res=max(abs(D(x)) for x in fresh['cell_residual']);assert res<=D('1e-9');maximum=max(maximum,res)
  line=(retry/'energy37-contact-steps.txt').read_text().split();assert len(line)==16 and line[:3]==['E37_CONTACT_STEP','1','1'];v=list(map(float,line[3:]));assert v[:2]==[clock,dt]
  before,after=v[2:5],v[5:8];k,t,Q,rounding,law=v[8:];assert before==[0.,100.,-40.] and k==dt*.01==q['contact'][0] and t==q['contact_t'][0]
  physical=ex(k)*(ex(r['temperature'][0])-ex(t))*10000;phase_residual=inventory(after,2100)-inventory(before,2100)-physical;law_residual=ex(k)*10000*(ex(after[2])-ex(t))
  assert max(abs(phase_residual),abs(law_residual),abs(ex(Q)-physical),abs(ex(rounding)),abs(ex(law)))<=D('1e-5')
  near(after,graph(D(100),inventory(before,2100)+ex(Q),2100,-50,50))
 result=dict(status='ACTUAL_TYPED_SAME_PROCESS_PENDING_PHASE_SOIL_REFUSAL_PUBLIC_THERMAL_AND_OWNED_BYTES_EXACT_RETRY_FULL_STATE_AND_TRACES_EXACT_PASS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),actual_build_source=json.loads((direct/'EXECUTION.json').read_bytes())['actual_build_source'],original_B1_public_mutation_exercised=True,genuine_E08_warm_candidate_then_negative_domain_refusal=True,actual_refusal_status=3202,actual_parent_soil_calls=2,owned_pending_and_accepted_bytes_unchanged=True,original_public_thermal_and_input_bytes_unchanged=True,same_process_retry_without_fixture_owned_state_restore=True,complete_final_owned_original_thermal_input_and_accepted_traces_exact=final,maximum_actual_produced_cell_J_cm2=str(maximum),accepted_contact_phase_residual_J_m2=str(phase_residual),accepted_contact_law_residual_J_m2=str(law_residual),TEST_instrumented_binary_not_original_release=True,exact_original_body_inverse_required=True,compiler_executions=0,model_periods_executed=0,universal_private_water_crop_rollback_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k!='complete_final_owned_original_thermal_input_and_accepted_traces_exact'});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.directory,a.output)
