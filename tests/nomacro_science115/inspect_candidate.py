"""Read exact candidate matrices/output; finite completion is not mass PASS."""
import argparse,json,math,struct,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R),str(R/'tests/nomacro_scheduled_subsurface')]
from tests.nomacro_science71.git_bytes import git,H
from tests.nomacro_science115.finite_source import render as finite
from tests.nomacro_science115.seed_source import render as seeded
from original_output_files import records

def run(rawdir,original_matrix,cache,out):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');q=json.loads((rawdir/'CANDIDATE115.json').read_bytes());assert q['original_normal_completion_observed'] and not q['actual_SIGFPE_observed'] and not q['commands'][-1]['censored'] and q['commands'][-1]['returncode']==100;assert q['affected_HeadCalc_compiles']==q['actual_links']==q['candidate_model_children']==1
 if 'residual_predictor_selected' not in q:
  assert q['actual_source']=='0326dc5fc182616f2a8d15f5361eefbfea3fa959' and 'seed_edits' not in q['complete_numerical_inverse'];q={**q,'residual_predictor_selected':False}
 source=(rawdir/'ACTUAL_CANDIDATE_HEADCALC115.f90').read_bytes();sdk=Path('C:/Users/Veldh012/swap5-coverage-evidence/J_windows_provider');expected,inverse=(seeded if q['residual_predictor_selected'] else finite)((sdk/'build/swap-selected/headcalc.f90').read_bytes());assert source==expected and q['complete_numerical_inverse']==inverse
 m=json.loads((cache/'MATERIALIZATION115.json').read_bytes());case=rawdir/'original-case'
 for name,row in m['retained_materialized'].items():
  if name.startswith('case/'):assert H((case/name[5:]).read_bytes())==row['sha256']
 data=(case/'tridag-entries115.bin').read_bytes();assert len(data)==q['matrix_stream']['bytes'] and H(data)==q['matrix_stream']['sha256'];old=original_matrix.read_bytes();off=0;count=0;prefix=0;firstdiff=None
 while off<len(data):
  start=off;magic,n,call,nodes,t,dt=struct.unpack_from('<8sqqqdd',data,off);assert magic==b'S5G11501' and call==count+1;off+=48;matrix=struct.unpack_from('<'+str(4*n)+'d',data,off);assert all(math.isfinite(x) for x in matrix);off+=8*(4*n+6*nodes+1+8);count+=1
  if firstdiff is None:
   if start<len(old) and data[start:off]==old[start:off]:prefix+=1
   else:firstdiff=dict(call=call,time=t,dt=dt)
 assert off==len(data);output=records(case/'result_output.bin');assert len(output)==36
 for row in output:assert all(math.isfinite(x) for x in struct.unpack('<'+'f'*((len(row)-19)//4),row[19:]))
 warnings=(case/'swap.wrn').read_bytes();convergence=[line.decode('cp1252') for line in warnings.splitlines() if b'no convergence' in line.lower()];stdout=(rawdir/q['commands'][-1]['stdout']['path']).read_bytes();seeds=stdout.count(b'SCIENCE115_GARDNER_RESIDUAL_SEED');rejected=stdout.count(b'SCIENCE115_NONFINITE_TRIAL_REJECTED');blc=(case/'result.blc').read_text(encoding='cp1252');balance=next(line for line in blc.splitlines() if line.startswith('Balance Deviation'));assert balance.split()[-4:]==['0.00','0.00','-0.50','0.00']
 if q['residual_predictor_selected']:assert (count,prefix,seeds,rejected,len(convergence))==(2643,314,1,0,0)
 else:assert (count,prefix,seeds,rejected,len(convergence))==(4304,315,0,5,4)
 r=dict(status='INDEPENDENT_ORIGINAL_SDK_CANDIDATE_FINITE_NEWTON_RESULT_READ_POND_MASS_UNQUALIFIED',actual_reader_source=actor,actual_candidate_source=q['actual_source'],residual_predictor_selected=q['residual_predictor_selected'],actual_current_matrices_finite=count,original_strict_byte_equal_initial_matrix_prefix=prefix,first_affected_matrix=firstdiff,actual_original_binary_daily_records_finite=36,actual_seed_events=seeds,actual_nonfinite_trial_rejections=rejected,actual_original_convergence_warnings=convergence,original_BLC_rounded_balance_line=balance,original_BLC_rounded_pond_deviation_cm='-0.50',interpretation='Finite primitive/matrix/output and removal of convergence warnings do not qualify independent water conservation. Current strict all-node/pond receipt remains required.',physical_mass_qualified=False,convergence_warning_free_observed=not convergence,current_public_runtime_qualified=False,native_four_qualified=False,canonical_admitted=False,production_default_selected=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',model_executions=0,compiler_executions=0,excluded_pair_actual_selections=0)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');out.write_text(json.dumps(r,indent=2,allow_nan=False)+'\n');print(json.dumps({k:r[k] for k in ['status','residual_predictor_selected','actual_current_matrices_finite','original_strict_byte_equal_initial_matrix_prefix','actual_seed_events','convergence_warning_free_observed','physical_mass_qualified']}));return r

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,required=True);p.add_argument('--original-matrix',type=Path,required=True);p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.raw,a.original_matrix,a.cache,a.output)
