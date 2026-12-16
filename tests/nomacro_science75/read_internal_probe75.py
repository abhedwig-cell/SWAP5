"""Read actual inner refusals and compare all accepted physics to retained75."""
import argparse,json
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science75.build_cold75 import scope,NEW
from tests.nomacro_science75.read_cold75 import parse

def main(directory,output):
 actor=scope();b=json.loads((directory/'BUILD.json').read_bytes())
 assert b['status']=='TARGETED_INTERNAL_REFUSALS_EXECUTED_INDEPENDENT_READ_PENDING'
 assert (b['actual_compiles'],b['actual_links'],b['actual_model_processes'])==(1,1,2)
 assert len(b['reused_objects'])==30 and len(b['source_sha256'])==31
 assert {p:H(v) for p,v in blobs(actor,b['source_sha256']).items()}==b['source_sha256']
 assert {p:H(v) for p,v in blobs(b['actual_source'],b['source_sha256']).items()}==b['source_sha256']
 ar=RetainedArchive(b['retained_provider']);prefix=b['provider_prefix']
 assert H((directory/'probe75.exe').read_bytes())==b['executable_sha256']
 for row in b['reused_objects'].values():assert H(ar.read(row['member']))==row['sha256']
 for e in b['events']:
  assert e['returncode']==0
  for channel in ['stdout','stderr']:
   body=(directory/(e['kind']+'.'+channel)).read_bytes();assert H(body)==e[channel+'_sha256']
   if channel=='stderr':assert not body
 rows=[]
 for n in [1,2]:
  fresh=parse((directory/('N'+str(n)+'_probe.stdout')).read_text());assert set(fresh)=={2};r=fresh[2]
  old=parse(ar.read(prefix+'N'+str(n)+'_hot.stdout').decode())[2]
  assert r.pop('INTERNAL_ONE_NEWTON_REFUSAL')==['7513','2']
  if n==2:assert r.pop('INTERNAL_ONE_HEAT_ITERATION_REFUSAL')==['7514','6209','1']
  assert r.pop('BOUNDED_COLD_REFERENCE_PG62_ONLY_GLOBAL_ENERGY_NOT_QUALIFIED')==[]
  assert r==old,('accepted actual physics changed after internal failure/retry',n)
  for suffix in ['before','accepted']:
   name='N'+str(n)+'-probe/step2-'+suffix+'.bin';body=(directory/name).read_bytes()
   assert body==ar.read(prefix+'N'+str(n)+'-hot/step2-'+suffix+'.bin')
   rows.append(dict(n=n,image=suffix,sha256=H(body),actual_retained_source=b['actual_original_physical_producer']))
 result=dict(status='TARGETED_INTERNAL_WATER_AND_HEAT_REFUSALS_INDEPENDENT_READ_PASS',actual_reader=actor,actual_producer=b['actual_source'],optimization=b['optimization'],one_Newton_actual_water_refusals=2,one_iteration_actual_N2_heat_refusals=1,actual_late_missing_donor_refusals=2,direct_retry_literal_retained_accepted_images=2,all_accepted_physical_records_literal_to_original_local_cold_proof=True,rows=rows,qualified_rollback_domain='OWN_FROZEN75_STATE_ONLY_NONZERO_GENERATION2_WITH_LITERAL_NATIVE_COMMITTED_STATE',universal_private_rollback_qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory.resolve(),a.output.resolve())
