"""Original official recovery artifact/source/provider custody, then pure math."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,io,json,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from optional_selector33_archives import Archive
from coefficient57_extended_archive_science import observe_campaign
H=lambda b:hashlib.sha256(b).hexdigest()


def observe(evidence,opt,work,expected_source,expected_run,api_archive=None):
 with ExitStack() as stack:
  archive=Archive(evidence,'COEFFICIENT57_NEAREST_RECOVERY_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1',stack);record=archive.record
  assert record['actual_workflow_source']==record['actual_observed_producer_source']==expected_source and record['original_run_id']==expected_run and record['original_HTTP_archive_bytes_claimed'] and not record['archive_or_original_SOURCE_BUILD_native_metadata_rewritten']
  api_raw=api_archive.get(record['original_API_index']) if api_archive else (evidence/record['original_API_index']).read_bytes();assert H(api_raw)==record['original_API_index_sha256'];item=next(v for v in json.loads(api_raw)['artifacts'] if v['id']==record['artifact_id'])
  assert item['digest']=='sha256:'+record['sha256'] and item['size_in_bytes']==record['bytes'] and item['workflow_run']['head_sha']==expected_source and item['workflow_run']['id']==expected_run
  for name in archive.names:archive.get(name)
  portable=json.loads(archive.get('PORTABLE.json'));assert portable['status']=='OBSERVER_ONLY_PORTABLE_RECOVERY_RETAINED_IMPLICIT120_NEW_EXPLICIT120_AND_PUBLIC_NATIVE_QUALIFICATION_PASS_NOT_ADMITTED' and portable['actual_observer']==expected_source and portable['optimization']==opt and portable['completed_full120_periods_reexecuted']==0
  assert portable['new_primary_executions']==portable['retained_primary_executions']==1 and not portable['original_BUILD_SOURCE_or_native_rebound'] and archive.get('actual-source.txt').decode().strip()==expected_source
  workflow='.github/workflows/nomacro-nearest57-recovery.yml';assert archive.get('actual-workflow.yml')==subprocess.check_output(['git','cat-file','blob',expected_source+':'+workflow],cwd=R)
  snapshot=json.loads(archive.get('source/actual-producer-source-inventory.json'));assert snapshot['actual_source']==expected_source
  tree=subprocess.check_output(['git','rev-parse',expected_source+'^{tree}'],cwd=R).decode().strip();assert snapshot['actual_tree']==tree
  scopes=('app','src','tools','tests','.github/workflows/nomacro-external-coefficient57.yml',workflow)
  entries=subprocess.check_output(['git','ls-tree','-r','-z',expected_source,'--',*scopes],cwd=R).split(b'\0');indexed={name.decode():header.decode().split()[2] for entry in entries if entry for header,name in [entry.split(b'\t',1)]};assert indexed.keys()==snapshot['files'].keys()
  source_zip=archive.get('source/actual-producer-source.zip');assert H(source_zip)==snapshot['sha256']
  with zipfile.ZipFile(io.BytesIO(source_zip)) as z:
   assert z.testzip() is None and set(z.namelist())==set(indexed)
   for name,item in snapshot['files'].items():
    raw=z.read(name);assert H(raw)==item['sha256'] and len(raw)==item['bytes'] and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==indexed[name]==item['indexed_git_blob']
  original=json.loads(archive.get('retained-original-artifact/PORTABLE.json'));prepared=archive.get('retained-original-artifact/original-provider/PREPARED.json');prep=json.loads(prepared)
  assert H(prepared)==original['actual_PREPARED_sha256'] and prep['original_model_executions']==prep['active_macro_executions']==0
  for name,digest in prep['provider_files'].items():assert H(archive.get('retained-original-artifact/original-provider/'+name))==digest
  for name,digest in prep['preparation_sources'].items():assert digest==snapshot['files'][name]['actual_working_bytes_sha256']
  assert H(archive.get('retained-original-artifact/inputs/SOURCE.json'))==original['actual_original_input_manifest_sha256']
  result=observe_campaign(archive,archive,opt,work,'Linux',expected_source)
  result.update(original_artifact_sha256=record['sha256'],original_API_digest_verified=True,all_artifact_members_CRC_and_SHA_checked=True,complete_actual_source_snapshot_verified=True,original_source_only_provider_model_executions=0,retained_completed_primary_reexecutions=0,new_primary_executions=1,retained_original_first_profile_source=portable['original_completed_model_producer'])
  return result
