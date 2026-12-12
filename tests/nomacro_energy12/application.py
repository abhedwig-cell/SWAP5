"""Original table constraint, inferred reaction, full physical budget and native state."""
from pathlib import Path
from datetime import date
from decimal import Decimal as D,localcontext
import argparse,copy,json,sys,subprocess,importlib.util
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tests/nomacro_energy08'))
from app.soil_energy08 import original_project as model
from app.soil_energy08.protocol import frames
from app.soil_energy09.transactions import EnergyColumn
from app.soil_energy09.ledger import advance
from audit import audit,ref
spec=importlib.util.spec_from_file_location('energy11_application',ROOT/'tests/nomacro_energy11/application.py');prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
native=prior.native
def constraint_audit(trace,boundary,roles):
 actual=list(frames(trace));rows=[s.split() for s in boundary.read_text().splitlines()];assert len(rows)==len(actual)>0
 epoch=lambda d:D(37256)+(date.fromisoformat(d)-date(2002,1,1)).days
 qt=list(map(epoch,roles['dates']));qv=[D(v)*D(str(roles['GC'])) for v in roles['raw_table_W_m2']]
 tt=list(map(epoch,roles['surface_dates']));tv=list(map(D,roles['surface_temperature_C']))
 maximum=target_error=reaction_error=D(0);signs=set();positions=set();distinct=0
 with localcontext() as ctx:
  ctx.prec=100;exact=lambda x:D.from_float(float(x))
  def table(times,values,x):
   if x<=times[0]:return values[0],1
   if x>times[-1]:return values[-1],2*len(times)-1
   j=next(j for j in range(1,len(times)) if times[j]>=x)
   return values[j-1]+(x-times[j-1])*(values[j]-values[j-1])/(times[j]-times[j-1]),2*(j-1)+1
  for (time,dt,c,r),row in zip(actual,rows):
   assert len(row)==13 and row[0]=='ENERGY12_CONSTRAINT'
   t,duration,surface,flux,distance,k,target,legacy,accepted,reaction=map(float,row[1:-2]);qpos,tpos=map(int,row[-2:])
   assert (t,duration)==(time,dt) and accepted==r['temperature'][0] and c['contact'][0]==0
   assert c['heat_into'][0]==reaction==r['conductive'][0] and legacy==target
   rawq,qp=table(qt,qv,exact(t));rawt,tp=table(tt,tv,exact(t))
   expectedq=rawq*exact(8.64);assert abs(exact(flux)-expectedq)<=D('1e-10') and (qpos,tpos)==(qp,tp)
   assert abs(exact(surface)-rawt)<=D('1e-10')
   expected_target=rawt-exact(distance)/exact(k)*expectedq
   error=abs(exact(accepted)-expected_target);assert error<=D('1e-10')
   target_error=max(target_error,error);positions.add((qp,tp))
   # Independent complete residual operator, with the top source removed,
   # determines the thermostat reaction from the actual physical inventories.
   no_heat=copy.deepcopy(c);no_heat['heat_into'][0]=0
   physical=ref.solve(no_heat,r['temperature']);inferred=D(physical['cell_residual'][0])
   discrepancy=abs(exact(reaction)-inferred);assert discrepancy<=D('1e-9')
   assert max(map(lambda x:abs(D(x)),physical['cell_residual'][1:]))<=D('1e-9')
   reaction_error=max(reaction_error,discrepancy);signs.add(reaction>0)
   if abs(exact(reaction)-expectedq*exact(dt))>D('1e-5'):distinct+=1
 assert signs=={True,False} and len(positions)>1 and distinct>0
 return dict(status='INDEPENDENT_ORIGINAL_TOP4_TABLE_CURSOR_TARGET_AND_FULL_REACTION_ROLE_PASS',frames=len(actual),max_target_error_K=str(target_error),max_reaction_error_J_cm2=str(reaction_error),both_reaction_directions=True,raw_flux_not_double_counted=True,distinct_reaction_and_supplied_flux_steps=distinct,positions=sorted(positions),controlled_inputs_not_field_observations=True)
def run(bundle,case,forcing,output):
 output.mkdir(exist_ok=False);roles=json.loads((case.parent/'INPUT_ROLES.json').read_text());events=[]
 result=dict(status='RUNNING',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),events=events,unique_primary_days=3,original_B1_changed=False,physical_model='soil-liquid-gas-energy08-top4-reaction-v1',whole_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_tillage_bottom9_model_and_negative_selections=0)
 def passed(name,details=True):
  events.append(dict(name=name,result=details));(output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(name,'PASS',flush=True)
 assert json.loads((bundle/'BUILD.json').read_text())['model']==result['physical_model']
 model.run(bundle,case,forcing,output/'full',3)
 passed('full_independent_local_column_prefix_energy',audit(output/'full/original/energy08-trace.txt'))
 passed('original_top4_target_and_reaction_role',constraint_audit(output/'full/original/energy08-trace.txt',output/'full/original/energy12-constraint.txt',roles))
 passed('unchanged_original_bottom_temperature',prior.bottom_audit(output/'full/original/energy08-trace.txt',output/'full/original/energy11-bottom.txt',roles))
 original=output/'full/accepted-column-1-day-1.zip';before=model.H(original.read_bytes())
 model.run(bundle,case,forcing,output/'cold',3,restart=original,restart_day=1)
 all_frames=list(frames(output/'full/original/energy08-trace.txt'));cut=all_frames[0][0]+1
 assert [f for f in all_frames if f[0]>=cut-1e-8]==list(frames(output/'cold/original/energy08-trace.txt'))
 for name,stride in [('energy12-constraint.txt',1),('energy11-bottom.txt',2)]:
  lines=(output/'full/original'/name).read_text().splitlines();expected=[]
  for i in range(0,len(lines),stride):
   if float(lines[i].split()[1])>=cut-1e-8:expected.extend(lines[i:i+stride])
  assert expected==(output/'cold/original'/name).read_text().splitlines()
 assert native(output/'full/accepted-column-1-day-3.zip')==native(output/'cold/accepted-column-1-day-3.zip') and model.H(original.read_bytes())==before
 passed('every_frame_target_reaction_bottom_cache_and_full_native_cold_exact',audit(output/'cold/original/energy08-trace.txt'))
 column=EnergyColumn(bundle,case,forcing,output/'transaction');proposal=column.prepare();payload=native(column.pending[1]);ledger=copy.deepcopy(column.pending[4]['energy09']['ledger'])
 column.discard(proposal);assert column.ledger is None and column.day==0
 retry=column.prepare();assert native(column.pending[1])==payload and column.pending[4]['energy09']['ledger']==ledger
 accepted=column.accept(retry);assert native(accepted)==native(original)
 restored=EnergyColumn(bundle,case,forcing,output/'transaction-cold',origin=accepted,day=1);warm=column.prepare();cold=restored.prepare()
 committed=copy.deepcopy(column.ledger)
 time,dt,c,r=next(frames(output/'transaction/trial-3/original/energy08-trace.txt'))
 bad=copy.deepcopy(c);bad['heat_into'][0]+=1.
 try:advance(column.ledger,time,dt,bad,r)
 except ValueError as ex:reason=str(ex)
 else:raise AssertionError('Changed reaction/source role accepted')
 assert column.ledger==committed
 passed('wrong_reaction_amount_refused_without_committed_ledger_mutation',dict(reason=reason,model_executions=0))
 assert native(column.pending[1])==native(restored.pending[1])==native(output/'full/accepted-column-1-day-2.zip')
 assert column.pending[4]['energy09']['ledger']==restored.pending[4]['energy09']['ledger']
 a=column.accept(warm);b=restored.accept(cold);assert native(a)==native(b) and column.ledger==restored.ledger
 passed('guarded_discard_retry_accept_and_cold_native_ledger_exact')
 table=case/'energy12.tss';text=table.read_bytes();origin_hash=model.H(b.read_bytes());old_ledger=copy.deepcopy(restored.ledger)
 try:
  assert b'2001-12-31 24.0' in text;table.write_bytes(text.replace(b'2001-12-31 24.0',b'2001-12-31 24.1'))
  try:restored.prepare()
  except (ValueError,AssertionError) as ex:assert 'Original input changed' in str(ex);reason=str(ex)
  else:raise AssertionError('Changed active TTOP reused accepted origin')
 finally:table.write_bytes(text)
 assert restored.pending is None and restored.ledger==old_ledger and model.H(b.read_bytes())==origin_hash
 passed('changed_active_TTOP_input_refused_before_worker',dict(reason=reason,model_executions=0))
 conflict=output/'conflicting-reservoir.dat';conflict.write_text('ENERGY08_LOCAL_DISPLACEMENT_V1\n1\n20 12 15 10 14 8\n18 12\n')
 try:model.preflight(case,conflict)
 except ValueError as ex:assert 'mode0' in str(ex);reason=str(ex)
 else:raise AssertionError('Conflicting reservoir accepted')
 passed('conflicting_reservoir_refused_before_process',reason)
 result['status']='REAL_ORIGINAL_TOP4_CONSTRAINT_REACTION_FULL_ENERGY_NATIVE_AND_CUMULATIVE_PASS';result['final_guarded_ledger']=column.ledger
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--case',type=Path,required=True);p.add_argument('--forcing',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.bundle,a.case,a.forcing,a.output)

