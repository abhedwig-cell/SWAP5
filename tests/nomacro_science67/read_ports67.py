"""Independent endpoint inventory versus native equation; no solver/model invocation."""
import argparse,hashlib,json,math,subprocess
from decimal import Decimal as D,localcontext
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest();EX=lambda v:D.from_float(float(v))
def main(repo,directory,reader_ref,output):
 def git(*a):return subprocess.check_output(['git',*a],cwd=repo)
 assert Path(__file__).read_bytes().replace(b'\r\n',b'\n')==git('show',reader_ref+':tests/nomacro_science67/read_ports67.py')
 build=json.loads((directory/'DIAGNOSTIC_BUILD.json').read_bytes());base=build['actual_production_source'];assert base==build['actual_diagnostic_source']
 assert build['status']=='ACTUAL_TWO_PORT_AND_POISON_EXECUTED_INDEPENDENT_READ_PENDING' and build['actual_component_processes']==7 and build['actual_workspace_warmup_solves']==1
 assert all(e['returncode']==0 for e in build['events']) and H((directory/'water67.exe').read_bytes())==build['executable_sha256']
 for path,pin in build['source_pins'].items():
  b=git('show',pin['source']+':'+path);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
 result=[];ML=D('1e-12')
 with localcontext() as ctx:
  ctx.prec=70
  for name,n,flux,bottom,poison in [('N1-in', 1, -100, 0, 0), ('N1-out', 1, 100, 0, 0), ('N1-bottom', 1, 0, -25, 0), ('N1-both', 1, -100, -25, 0), ('N1-balanced', 1, -25, -25, 0), ('N1-poison', 1, -100, -25, 1), ('N2-top', 2, -100, 0, 0)]:
   folder=directory/name;lines=(folder/'actual-water67.txt').read_text().splitlines();assert lines[0]=='SCIENCE67_CURRENT_TWO_PORT_AND_INACTIVE_SCRATCH_V1'
   rows={p[0]:p[1:] for l in lines[1:] if (p:=l.split())};status=rows.pop('STATUS');assert int(status[0])==n and int(status[1])==1 and int(status[4])==1
   values={k:list(map(EX,v)) for k,v in rows.items()};dt=values['DT'][0];dz=values['DZ'];w0=values['W0'];w1=values['W1'];qtop,qbot=values['BOUNDARY']
   assert dt==EX(1e-4) and qtop==flux and qbot==bottom and len(dz)==len(w0)==len(w1)==n
   assert all(map(math.isfinite,[float(v) for k,row in values.items() if k!='GRADIENT' for v in row]))
   assert all(math.isfinite(float(v)) for v in values['GRADIENT'][1:n])
   if poison:assert all(math.isnan(float(v)) for v in values['GRADIENT'])
   assert all(v==0 for v in values['SOURCE']+values['SINK'])
   faces=[-10*dt*qtop]+[10*dt*values['KMEAN'][j]*values['GRADIENT'][j] for j in range(1,n)]+[-10*dt*qbot]
   local=[10*dz[j]*(w1[j]-w0[j])-faces[j]+faces[j+1] for j in range(n)]
   native=[10*dt*v for v in values['NATIVE_RATE']];assert len(native)==n
   column=sum(local,D(0));coherence=max(abs(a-b) for a,b in zip(local,native))
   assert all(abs(rate)<=D('1e-10') for rate in values['NATIVE_RATE'])
   assert int(status[2])==0 and status[3]=='T' and max(map(abs,local))<=ML and abs(column)<=ML and coherence<=ML
   if flux!=bottom:assert values['H0']!=values['H1'] and w0!=w1
   else:assert values['H0']==values['H1'] and w0==w1
   before=(folder/'input-before-solve.bin').read_bytes();after=(folder/'input-after-solve.bin').read_bytes();a=(folder/'before-observer.bin').read_bytes();b=(folder/'after-observer.bin').read_bytes()
   assert before==after and a==b
   result.append(dict(name=name,nodes=n,actual_solve_status=int(status[1]),actual_observer_status=int(status[2]),actual_observer_ready=status[3]=='T',headcalc_calls=int(status[4]),nonlinear_iterations=int(status[5]),
    actual_column_inventory_residual_kg_m2=str(column),actual_local_inventory_residual_kg_m2=list(map(str,local)),actual_native_integrated_residual_kg_m2=list(map(str,native)),actual_inventory_native_disagreement_kg_m2=str(coherence),
    selected_base_input_before_after_exact=True,selected_result_and_workspace_before_after_observer_exact=True,base_input_sha256=H(before),selected_observer_beforeimage_sha256=H(a)))
 r=dict(status='ACTUAL_TWO_PORT_AND_POISON_INDEPENDENT_MASS_READ_PASS',actual_production_source=base,actual_diagnostic_source=build['actual_diagnostic_source'],actual_independent_reader=reader_ref,
   rows=result,previous_counterexample_retained=True,corrected_N1_inventory_and_native_equation_agree=True,signed_top_and_bottom_and_balanced_controls_pass=True,inactive_N1_scratch_poison_ignored=True,
   original_B1_heat_defect_established=False,new_N1_positive_qualification=False,private_crop_or_universal_rollback_claimed=False,
   original_periods_reexecuted=0,reader_compiler_executions=0,reader_model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--directory',type=Path,required=True);p.add_argument('--reader-ref',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.repo.resolve(),a.directory.resolve(),a.reader_ref,a.output)
