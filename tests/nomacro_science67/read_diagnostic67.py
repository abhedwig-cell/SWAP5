"""Independent endpoint inventory versus native equation; no solver/model invocation."""
import argparse,hashlib,json,math,subprocess
from decimal import Decimal as D,localcontext
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest();EX=lambda v:D.from_float(float(v))
def main(repo,directory,reader_ref,output):
 def git(*a):return subprocess.check_output(['git',*a],cwd=repo)
 assert Path(__file__).read_bytes()==git('show',reader_ref+':tests/nomacro_science67/read_diagnostic67.py')
 build=json.loads((directory/'DIAGNOSTIC_BUILD.json').read_bytes());base=build['actual_production_source'];assert base=='b6dd6ddb11b0ac8096c2dbd33f771d6e4cf4ffdc'
 assert build['status']=='ACTUAL_UNCHANGED_SOURCE_N1_N2_DIAGNOSTIC_EXECUTED_INDEPENDENT_READ_PENDING' and build['actual_component_processes']==3
 assert all(e['returncode']==0 for e in build['events']) and H((directory/'water67.exe').read_bytes())==build['executable_sha256']
 for path,pin in build['source_pins'].items():
  b=git('show',pin['source']+':'+path);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
 result=[];ML=D('1e-12')
 with localcontext() as ctx:
  ctx.prec=70
  for name,n,flux in [('N1-top',1,-100),('N1-zero',1,0),('N2-top',2,-100)]:
   folder=directory/name;lines=(folder/'actual-water67.txt').read_text().splitlines();assert lines[0]=='SCIENCE67_ACTUAL_UNCHANGED_REFERENCE_N1_N2_DIAGNOSTIC_V1'
   rows={p[0]:p[1:] for l in lines[1:] if (p:=l.split())};status=rows.pop('STATUS');assert int(status[0])==n and int(status[1])==1 and int(status[4])==1
   values={k:list(map(EX,v)) for k,v in rows.items()};dt=values['DT'][0];dz=values['DZ'];w0=values['W0'];w1=values['W1'];qtop,qbot=values['BOUNDARY']
   assert dt==EX(1e-4) and qtop==flux and qbot==0 and len(dz)==len(w0)==len(w1)==n
   assert all(map(math.isfinite,[float(v) for row in values.values() for v in row]))
   assert all(v==0 for v in values['SOURCE']+values['SINK'])
   faces=[-10*dt*qtop]+[10*dt*values['KMEAN'][j]*values['GRADIENT'][j] for j in range(1,n)]+[-10*dt*qbot]
   local=[10*dz[j]*(w1[j]-w0[j])-faces[j]+faces[j+1] for j in range(n)]
   native=[10*dt*v for v in values['NATIVE_RATE']];assert len(native)==n
   column=sum(local,D(0));coherence=max(abs(a-b) for a,b in zip(local,native))
   assert all(abs(rate)<=D('1e-10') for rate in values['NATIVE_RATE'])
   if name=='N1-top':
    assert values['H0']==values['H1'] and w0==w1
    assert int(status[2])==6603 and status[3]=='F' and abs(column)>D('.099') and coherence>D('.099')
    assert abs(column+faces[0])<D('1e-25')
   else:assert int(status[2])==0 and status[3]=='T' and max(map(abs,local))<=ML and abs(column)<=ML and coherence<=ML
   before=(folder/'input-before-solve.bin').read_bytes();after=(folder/'input-after-solve.bin').read_bytes();a=(folder/'before-observer.bin').read_bytes();b=(folder/'after-observer.bin').read_bytes()
   assert before==after and a==b
   result.append(dict(name=name,nodes=n,actual_solve_status=int(status[1]),actual_observer_status=int(status[2]),actual_observer_ready=status[3]=='T',headcalc_calls=int(status[4]),nonlinear_iterations=int(status[5]),
    actual_column_inventory_residual_kg_m2=str(column),actual_local_inventory_residual_kg_m2=list(map(str,local)),actual_native_integrated_residual_kg_m2=list(map(str,native)),actual_inventory_native_disagreement_kg_m2=str(coherence),
    selected_base_input_before_after_exact=True,selected_result_and_workspace_before_after_observer_exact=True,base_input_sha256=H(before),selected_observer_beforeimage_sha256=H(a)))
 r=dict(status='ACTUAL_UNCHANGED_TYPED_REFERENCE_N1_NONZERO_FLUX_MASS_COUNTEREXAMPLE_CONFIRMED',actual_production_source=base,actual_diagnostic_source=build['actual_diagnostic_source'],actual_independent_reader=reader_ref,
   rows=result,typed_reference_N1_counterexample_confirmed=True,strict_observer66_correctly_refuses_bad_inventory=True,N1_zero_and_N2_positive_controls_pass=True,
   original_B1_heat_defect_established=False,new_N1_positive_qualification=False,private_crop_or_universal_rollback_claimed=False,
   original_periods_reexecuted=0,reader_compiler_executions=0,reader_model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--directory',type=Path,required=True);p.add_argument('--reader-ref',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.repo.resolve(),a.directory.resolve(),a.reader_ref,a.output)
