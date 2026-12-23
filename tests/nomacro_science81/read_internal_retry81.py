"""Read real failed backend and exact same-workspace/pristine state witnesses."""
import argparse,json,math,struct
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science81.build_coupled81 import scope

def main(directory,output):
 actor=scope();b=json.loads((directory/'BUILD.json').read_bytes())
 assert b['status']=='SAME_WORKSPACE_REAL_NEWTON_REFUSAL_STALE_RECEIPT_CLEARING_AND_PRISTINE_RETRY_EXECUTED_INDEPENDENT_READ_PENDING'
 assert (b['actual_compiles'],b['actual_links'],b['actual_model_processes'],b['actual_backend_calls'])==(1,1,1,4)
 assert {p:H(v) for p,v in blobs(actor,b['source_sha256']).items()}==b['source_sha256']=={p:H(v) for p,v in blobs(b['actual_source'],b['source_sha256']).items()}
 assert H((directory/'internal_retry81.exe').read_bytes())==b['executable_sha256']
 ar=RetainedArchive(b['qualified_point_water_pin']);assert len(b['reused_objects'])==25
 for row in b['reused_objects'].values():assert H(ar.read(row['member']))==row['sha256']
 assert [e['kind'] for e in b['events']]==['compile_fixture','link','model']
 for event in b['events']:
  assert event['returncode']==0
  for stream in ['stdout','stderr']:
   raw=(directory/(event['kind']+'.'+stream)).read_bytes();assert H(raw)==event[stream+'_sha256']
   if stream=='stderr':assert not raw
 lines=(directory/'model.stdout').read_text().splitlines()
 assert lines==['SCIENCE81_SAME_WORKSPACE_REAL_REFUSAL_AND_PRISTINE_RETRY_V1','ACTUAL_ONE_NEWTON_REFUSAL 2 1 1 6601','FAILED_SOLVE_CONVERGED_AND_GROSS_RECEIPTS_CLEARED','EXACT_BASELINE_RETRY_AND_FRESH_WITNESSES 30 6','BOUNDED_WORKSPACE_RECONSTRUCTION_NOT_UNIVERSAL_PRIVATE_ROLLBACK']
 images={name:(directory/(name+'.bin')).read_bytes() for name in ['base-before','base-after','baseline','retry','fresh']}
 assert images['base-before']==images['base-after'] and len(images['base-before'])==48
 assert images['baseline']==images['retry']==images['fresh'] and len(images['baseline'])==240
 header=struct.unpack('<2q',images['baseline'][:16]);assert header[0]==1 and header[1] in [1,2]
 assert all(math.isfinite(v) for v in struct.unpack('<28d',images['baseline'][16:]))
 result=dict(status='BOUNDED_REAL_REFUSAL_SAME_WORKSPACE_RECONSTRUCTION_AND_PRISTINE_RETRY_INDEPENDENT_READ_PASS',actual_reader=actor,actual_producer=b['actual_source'],optimization=b['optimization'],actual_real_Newton_refusals=1,actual_backend_calls=4,failed_result_observer_refusal=6601,failed_solve_converged_and_gross_receipts_cleared=True,base_request_exact_after_failed_and_successful_attempts=True,baseline_same_workspace_direct_retry_and_fresh_workspace_witnesses_exact=True,witness_words=30,witness_scope='Candidate head/theta/pond/gwl, top and bottom flux, typed total/rate residuals, actual native compartment residuals, state-binding head/theta, converged surface status/regime/flux/head/K/pond/evap/runoff/potential flux and four gross-source rates.',image_sha256={k:H(v) for k,v in images.items()},universal_private_rollback_qualified=False,whole_SWAP_energy_qualified=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
