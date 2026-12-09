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
 for a,b in [('THERMAL_BEFORE.bin','THERMAL_AFTER_REFUSAL.bin'),('INPUT_BEFORE.bin','INPUT_AFTER_REFUSAL.bin'),('BEFORE-owned.bin','AFTER_REFUSAL-owned.bin'),('BEFORE-daily-phase.bin','AFTER_REFUSAL-daily-phase.bin'),('BEFORE-complete-contact-cache.bin','AFTER_REFUSAL-complete-contact-cache.bin')]:assert (retry/a).read_bytes()==(retry/b).read_bytes()
 final={}
 for n in ['FINAL-owned.bin','FINAL-daily-phase.bin','FINAL-complete-contact-cache.bin','THERMAL_FINAL.bin','INPUT_FINAL.bin','energy08-trace.txt','energy40-contact-steps.txt','energy40-phase-intervals.bin']:
  a,b=(direct/n).read_bytes(),(retry/n).read_bytes();assert a==b;final[n]=dict(bytes=len(a),sha256=H(a))
 assert (retry/'TYPED_REFUSAL.txt').read_text().split()==['3902'] and (retry/'TEST_CONTACT_RESULT.txt').read_text().split()==['3902','2','2','6','0','F']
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
  # Both accepted intervals are actual coupled radiative work. The managed
  # refusal occurs between them, with no pending/cache restoration.
  from tests.nomacro_energy39.reference import atmosphere
  from tests.nomacro_energy33.reference import Record
  accepted=list(frames(retry/'energy08-trace.txt'));assert len(accepted)==2
  contacts=(retry/'energy40-contact-steps.txt').read_text().splitlines();assert len(contacts)==2
  packets=Record((retry/'energy40-phase-intervals.bin').read_bytes());before=[0.,100.,-40.];maxphase=D(0);maxwhole=D(0)
  for index,((clock,dt,q,r),line) in enumerate(zip(accepted,contacts),1):
   assert clock==[1.5,1.51][index-1] and dt==.01 and r['produced']
   fresh=reference.solve(q,r['temperature']);res=max(abs(D(x)) for x in fresh['cell_residual']);assert res<=D('1e-9');maximum=max(maximum,res)
   h=line.split();assert len(h)==22 and h[:3]==['E40_CONTACT_STEP',str(index),'1'];v=list(map(float,h[3:]));assert v[:2]==[clock,dt] and v[2:5]==before
   after=v[5:8];k,t,Q,rounding,law,qa_report,s_report,l_report,o_report,h_report,atmos_law=v[8:]
   assert k==dt*.01==q['contact'][0] and t==q['contact_t'][0]
   f=dict(shortwave=14000000.*dt,longwave=25920000.*dt,albedo=.8,emissivity=.98,sigma=5.67e-8,air_contact=432000.*dt,seconds=86400.*dt,air_t=15.)
   qa,parts=atmosphere(f,ex(after[2]));used,_=atmosphere(f,ex(t))
   assert max(abs(ex(a)-b) for a,b in zip([s_report,l_report,o_report,h_report],parts))<=D('1e-5')/16
   physical=ex(k)*(ex(r['temperature'][0])-ex(t))*10000
   phase_residual=inventory(after,2100)-inventory(before,2100)-physical-qa
   law_residual=ex(k)*10000*(ex(after[2])-ex(t))-(qa-used)
   assert max(abs(phase_residual),abs(law_residual),abs(ex(Q)-physical),abs(ex(rounding)),abs(ex(law)-law_residual),abs(ex(qa_report)-qa),abs(ex(atmos_law)-(qa-used)))<=D('1e-5')
   packet=packets.phase();assert packet['status']==0 and packet['candidate_available'] and packet['candidate']==after
   actual_heat=ex(packet['ledger']['net_energy'][0]);assert actual_heat==ex(float(used+physical))
   near(after,graph(D(100),inventory(before,2100)+actual_heat,2100,-50,50))
   caloric=inventory(after,2100)-inventory(before,2100)-actual_heat;assert abs(caloric)<=D('1e-5')
   assert abs(ex(packet['ledger']['energy_column'])-caloric)<D('1e-20')
   whole=D(fresh['column_residual'])+phase_residual/10000;assert abs(whole)<=D('1e-9')
   maxphase=max(maxphase,abs(phase_residual));maxwhole=max(maxwhole,abs(whole))
   if index==1:warmup_after=after[:]
   before=after
  assert packets.at==len(packets.body)
  # The refused phase parent's prior is the actual already accepted warmup.
  v=list(map(float,roles[2][6:]));assert v[:3]==[2100.,-50.,50.] and v[3:6]==warmup_after
  prior=v[3:6];amount=v[6];phase=v[7:10];q,r=parents[0][2:]
  physical=ex(q['contact'][0])*(ex(r['temperature'][0])-ex(q['contact_t'][0]))*10000
  qa,_=atmosphere(f,ex(q['contact_t'][0]));assert ex(amount)==ex(float(qa+physical))
  near(phase,graph(D(100),inventory(prior,2100)+ex(amount),2100,-50,50))
 result=dict(status='ACTUAL_TYPED_SAME_PROCESS_RADIATIVE_REFUSAL_AFTER_ACCEPTED_INTERVAL_COMPLETE_PENDING_CACHE_PUBLIC_THERMAL_AND_RETRY_EXACT_PASS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),actual_build_source=json.loads((direct/'EXECUTION.json').read_bytes())['actual_build_source'],original_B1_public_mutation_exercised=True,genuine_E08_warm_candidate_then_negative_domain_refusal=True,actual_refusal_status=3902,actual_parent_soil_calls=2,owned_pending_accepted_and_complete_previous_E39_cache_bytes_unchanged=True,one_actual_radiative_interval_already_accepted_before_refusal=True,original_public_thermal_and_input_bytes_unchanged=True,same_process_retry_without_fixture_owned_state_restore=True,complete_final_owned_original_thermal_input_and_accepted_traces_exact=final,maximum_actual_produced_cell_J_cm2=str(maximum),maximum_accepted_atmosphere_phase_energy_residual_J_m2=str(maxphase),maximum_accepted_combined_energy_residual_J_cm2=str(maxwhole),accepted_contact_law_residual_J_m2=str(law_residual),TEST_instrumented_binary_not_original_release=True,exact_original_body_inverse_required=True,compiler_executions=0,model_periods_executed=0,universal_private_water_crop_rollback_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k!='complete_final_owned_original_thermal_input_and_accepted_traces_exact'});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.directory,a.output)
