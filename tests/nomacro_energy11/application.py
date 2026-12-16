"""Actual nodal bottom contact, original end-time table, energy and transactions."""
from pathlib import Path
from datetime import date
from decimal import Decimal as D,localcontext
import argparse,copy,json,sys,subprocess,importlib.util
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tests/nomacro_energy08'))
from app.soil_energy08 import original_project as model
from app.soil_energy08.protocol import frames
from app.soil_energy09.transactions import EnergyColumn
from audit import audit
spec=importlib.util.spec_from_file_location('energy10_application',ROOT/'tests/nomacro_energy10/application.py');prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
native=prior.native

def bottom_audit(trace,boundary,roles):
 actual=list(frames(trace));lines=boundary.read_text().splitlines();assert len(lines)==2*len(actual)>0
 times=[D(37256)+(date.fromisoformat(d)-date(2002,1,1)).days for d in roles['bottom_dates']];values=list(map(D,roles['bottom_temperature_C']))
 kerr=contacterr=tableerr=D(0);cursors=set();signs=set();distinguishing=0
 with localcontext() as ctx:
  ctx.prec=100;exact=lambda x:D.from_float(float(x))
  def table(x):
   if x<=times[0]:return values[0],1
   if x>times[-1]:return values[-1],2*len(times)-1
   i=next(i for i in range(1,len(times)) if times[i]>=x)
   return values[i-1]+(x-times[i-1])*(values[i]-values[i-1])/(times[i]-times[i-1]),2*(i-1)+1
  for index,(t,dt,c,r) in enumerate(actual):
   row=lines[2*index].split();face=list(map(float,lines[2*index+1].split()))
   assert len(row)==8 and row[0]=='ENERGY11_BOTTOM' and len(face)==len(c['dz'])
   time,duration,k,dz,temp,tbot=map(float,row[1:-1]);cursor=int(row[-1])
   assert (time,duration)==(t,dt) and temp==r['temperature'][-1] and dz==c['dz'][-1]
   # Exact original heacon is k1 followed by averages. Reconstruct the nodal
   # sequence independently; using the last face as the bottom k would fail.
   nodal=exact(face[0])
   for f in face[1:]:nodal=2*exact(f)-nodal
   ek=abs(nodal-exact(k));assert ek<=D('1e-9');kerr=max(kerr,ek)
   expected_contact=exact(dt)*nodal/(D('.5')*exact(dz))
   ec=abs(exact(c['contact'][1])-expected_contact);assert ec<=D('1e-9');contacterr=max(contacterr,ec)
   q,position=table(exact(t)+exact(dt));et=abs(exact(tbot)-q);assert et<=D('1e-10') and cursor==position
   assert c['contact_t'][1]==tbot and c['heat_into'][1]==0 and c['contact'][1]>0
   tableerr=max(tableerr,et);cursors.add(cursor);signs.add(tbot-temp>0)
   start,_=table(exact(t));distinguishing+=int(abs(q-start)>D('1e-5'))
 assert len(cursors)>1 and distinguishing>0 and signs=={True,False}
 return dict(status='INDEPENDENT_ORIGINAL_NODAL_BOTTOM_CONTACT_ENDTIME_TABLE_CURSOR_PASS',frames=len(actual),max_nodal_conductivity_error=str(kerr),max_integrated_contact_error=str(contacterr),max_table_temperature_error_K=str(tableerr),endtime_distinguishing_steps=distinguishing,both_bottom_heat_directions=True,positions=sorted(cursors))

def run(bundle,case,forcing,output):
 output.mkdir(exist_ok=False);roles=json.loads((case.parent/'INPUT_ROLES.json').read_text());events=[]
 result=dict(status='RUNNING',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),events=events,unique_primary_days=3,original_B1_changed=False,whole_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_tillage_bottom9_model_and_negative_selections=0)
 def passed(name,details=True):
  events.append(dict(name=name,result=details));(output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(name,'PASS',flush=True)
 model.run(bundle,case,forcing,output/'full',3)
 passed('full_independent_local_column_prefix_energy',audit(output/'full/original/energy08-trace.txt'))
 passed('original_nodal_bottom_endtime_table',bottom_audit(output/'full/original/energy08-trace.txt',output/'full/original/energy11-bottom.txt',roles))
 passed('unchanged_original_top_flux_cache',prior.boundary_audit(output/'full/original/energy08-trace.txt',output/'full/original/energy10-boundary.txt',roles))
 original=output/'full/accepted-column-1-day-1.zip';before=model.H(original.read_bytes())
 model.run(bundle,case,forcing,output/'cold',3,restart=original,restart_day=1)
 all_frames=list(frames(output/'full/original/energy08-trace.txt'));cut=all_frames[0][0]+1
 assert [f for f in all_frames if f[0]>=cut-1e-8]==list(frames(output/'cold/original/energy08-trace.txt'))
 for name,stride in [('energy10-boundary.txt',1),('energy11-bottom.txt',2)]:
  lines=(output/'full/original'/name).read_text().splitlines();expected=[]
  for i in range(0,len(lines),stride):
   if float(lines[i].split()[1])>=cut-1e-8:expected.extend(lines[i:i+stride])
  assert expected==(output/'cold/original'/name).read_text().splitlines()
 assert native(output/'full/accepted-column-1-day-3.zip')==native(output/'cold/accepted-column-1-day-3.zip') and model.H(original.read_bytes())==before
 passed('every_frame_top_bottom_cache_and_full_native_cold_exact',audit(output/'cold/original/energy08-trace.txt'))
 column=EnergyColumn(bundle,case,forcing,output/'transaction');proposal=column.prepare();payload=native(column.pending[1]);ledger=copy.deepcopy(column.pending[4]['energy09']['ledger'])
 column.discard(proposal);assert column.ledger is None and column.day==0
 retry=column.prepare();assert native(column.pending[1])==payload and column.pending[4]['energy09']['ledger']==ledger
 accepted=column.accept(retry);assert native(accepted)==native(original)
 restored=EnergyColumn(bundle,case,forcing,output/'transaction-cold',origin=accepted,day=1);warm=column.prepare();cold=restored.prepare()
 assert native(column.pending[1])==native(restored.pending[1])==native(output/'full/accepted-column-1-day-2.zip')
 assert column.pending[4]['energy09']['ledger']==restored.pending[4]['energy09']['ledger']
 a=column.accept(warm);b=restored.accept(cold);assert native(a)==native(b) and column.ledger==restored.ledger
 passed('guarded_discard_retry_accept_and_cold_native_ledger_exact')
 text=(case/'swap.swp').read_bytes();origin_hash=model.H(b.read_bytes());old_ledger=copy.deepcopy(restored.ledger)
 try:
  assert b'2001-12-31 16.0' in text
  (case/'swap.swp').write_bytes(text.replace(b'2001-12-31 16.0',b'2001-12-31 16.1'))
  try:restored.prepare()
  except (ValueError,AssertionError) as ex:assert 'Original input changed' in str(ex);reason=str(ex)
  else:raise AssertionError('Changed bottom input reused origin')
 finally:(case/'swap.swp').write_bytes(text)
 assert restored.pending is None and restored.ledger==old_ledger and model.H(b.read_bytes())==origin_hash
 passed('changed_active_TBOT_input_refused_before_worker',dict(reason=reason,model_executions=0))
 conflict=output/'conflicting-reservoir.dat';conflict.write_text('ENERGY08_LOCAL_DISPLACEMENT_V1\n1\n20 12 15 10 14 8\n18 12\n')
 try:model.preflight(case,conflict)
 except ValueError as ex:assert 'mode0' in str(ex);reason=str(ex)
 else:raise AssertionError('Conflicting reservoir accepted')
 passed('conflicting_reservoir_refused_before_process',reason)
 result['status']='REAL_BOTTOM_TEMPERATURE_NODAL_FULL_ENERGY_NATIVE_AND_CUMULATIVE_PASS';result['final_guarded_ledger']=column.ledger
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--case',type=Path,required=True);p.add_argument('--forcing',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.bundle,a.case,a.forcing,a.output)

