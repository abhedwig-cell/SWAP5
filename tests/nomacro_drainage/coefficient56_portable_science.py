"""Independent original Linux artifact/source/input/native/public observations."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,io,json,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from optional_selector33_archives import Archive
from coefficient56_archive_science import positive,native,constitutive
from experimental_project import load
from external_coefficients55 import POLICY,validate_candidate
H=lambda raw:hashlib.sha256(raw).hexdigest()
SOURCE='14e6060da6b1207e67b3cbd7bfb21e750e72e601';RUN=47287857987

def observe(evidence,opt,work,api_archive=None):
 stem='COEFFICIENT56_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1'
 with ExitStack() as stack:
  archive=Archive(evidence,stem,stack);record=archive.record
  assert record['actual_workflow_source']==record['actual_observed_producer_source']==SOURCE and record['original_run_id']==RUN and record['original_HTTP_archive_bytes_claimed'] and not record['archive_or_original_SOURCE_BUILD_native_metadata_rewritten']
  index=api_archive.get(record['original_API_index']) if api_archive is not None else (evidence/record['original_API_index']).read_bytes();assert H(index)==record['original_API_index_sha256'];api=next(v for v in json.loads(index)['artifacts'] if v['id']==record['artifact_id']);assert api['digest']=='sha256:'+record['sha256'] and api['size_in_bytes']==record['bytes'] and api['workflow_run']['head_sha']==SOURCE and api['workflow_run']['id']==RUN
  for name in archive.names:archive.get(name)
  cohort=json.loads(archive.get('PORTABLE.json'));assert cohort['status']=='FRESH_LINUX_SIX_CDE56_FULL35_NATIVE_LAWS_COLD_INPUT_CONSTITUTIVE_REFUSALS_AND_PUBLIC_PASS_NOT_ADMITTED' and cohort['actual_producer']==SOURCE and cohort['optimization']==opt
  assert archive.get('actual-source.txt').decode().strip()==SOURCE
  tree=subprocess.check_output(['git','rev-parse',SOURCE+'^{tree}'],cwd=R).decode().strip();assert archive.get('actual-tree.txt').decode().strip()==tree
  workflow='.github/workflows/nomacro-external-coefficient56.yml';assert archive.get('actual-workflow-path.txt').decode().strip()==workflow and archive.get('actual-workflow.yml')==subprocess.check_output(['git','show',SOURCE+':'+workflow],cwd=R)
  snapshot=json.loads(archive.get('source/actual-producer-source-inventory.json'));assert snapshot['actual_source']==SOURCE and snapshot['actual_tree']==tree
  source_zip=archive.get('source/actual-producer-source.zip');assert H(source_zip)==snapshot['sha256']
  entries=subprocess.check_output(['git','ls-tree','-r','-z',SOURCE,'--','app','src','tools','tests',workflow],cwd=R).split(b'\0');indexed={name.decode():header.decode().split()[2] for entry in entries if entry for header,name in [entry.split(b'\t',1)]};assert indexed.keys()==snapshot['files'].keys()
  with zipfile.ZipFile(io.BytesIO(source_zip)) as z:
   assert z.testzip() is None and set(z.namelist())==set(indexed)
   for name,item in snapshot['files'].items():
    raw=z.read(name);assert H(raw)==item['sha256'] and len(raw)==item['bytes'] and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==indexed[name]==item['indexed_git_blob']
  prepared=archive.get('original-provider/PREPARED.json');prep=json.loads(prepared);assert H(prepared)==cohort['actual_PREPARED_sha256'] and prep['original_model_executions']==prep['active_macro_executions']==0
  for name,digest in prep['provider_files'].items():assert H(archive.get('original-provider/'+name))==digest
  for name,digest in prep['preparation_sources'].items():assert digest==snapshot['files'][name]['actual_working_bytes_sha256']
  result=dict(status='RUNNING_ORIGINAL_LINUX_COEFFICIENT56_ARCHIVE_MATH',actual_original_source=SOURCE,original_run_id=RUN,optimization=opt,archive_sha256=record['sha256'],original_API_digest_verified=True,all_artifact_members_SHA_and_CRC_checked=True,complete_source_snapshot_indexed_bytes_verified=True,original_source_only_provider_model_executions=0,positive_contexts=[],compiler_executions=0,model_executions=0,canonical_admission=False)
  work.mkdir()
  for row in cohort['contexts']:
   name=row['name'];target=work/('c'+str(len(result['positive_contexts'])));profile=name+'-full35';build=name+'-build/bundle'
   for role in ['day_donor','day_kernel']:assert archive.get(build+'/'+role).startswith(b'\x7fELF')
   value=positive(archive,profile,build,'inputs/'+name,target,executable_suffix='')
   project=load(target/'inputs',original_output=True,soil_table_policy=row['explicit_soil_policy'],water_polish_policy=row['explicit_water_policy'])
   value['native_control_observer']=native(archive,name+'-native',project,target/'profile/trajectory/accepted-column-1-day-34.zip')
   value['native_constitutive_observer']=constitutive(archive,name+'-constitutive',value['actual_BUILD_sha256'],target/'profile/trajectory/accepted-column-1-day-34.zip')
   public=json.loads(archive.get(name+'-public/RESULT.json'));assert public['status']=='PUBLIC_COEFFICIENT56_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS' and public['actual_BUILD_sha256']==value['actual_BUILD_sha256'] and public['actual_full35_result_sha256']==value['profile_result_sha256']
   public_zip=archive.get(name+'-public/recovered/'+public['actual_public_checkpoint'].replace('\\','/').rsplit('/',1)[1])
   with zipfile.ZipFile(io.BytesIO(public_zip)) as z,zipfile.ZipFile(target/'profile/trajectory/accepted-column-1-day-9.zip') as warm:
    for filename in ['macro.bin','result.end']:assert z.read(filename)==warm.read(filename)
   assert public['public_endpoints']==8 and public['one_day_physical_trials']==4 and public['accepted_public_days']==2
   value['public_native_endpoint_and_runtime_report_checked']=True;result['positive_contexts'].append(value);print('COEFFICIENT56_ORIGINAL_LINUX_ARCHIVE_CONTEXT',opt,name,flush=True)
  components=[]
  for kind in ['conservative','reactive']:
   prefix='component-'+kind;component=work/prefix;component.mkdir();raw=archive.get(prefix+'/RESULT.json');report=json.loads(raw);(component/'RESULT.json').write_bytes(raw)
   assert report['actual_source']==SOURCE and report['optimization']==opt and report['original_provider_sha256']==H(prepared)
   names={item[key] for item in report['compiler_and_link_commands']+report['contexts'] for key in ['stdout','stderr']}|{'positive-write/component-native.bin'}
   for name in names:
    dest=component/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(archive.get(prefix+'/'+name))
   components.append(str(component))
  assert len(result['positive_contexts'])==6
  result.update(status='ORIGINAL_LINUX_SIX_CDE56_FULL35_SOURCE_NATIVE_WATER_SOLUTE_LAWS_COLD_COMPILED_CONSTITUTIVE_AND_PUBLIC_CONTROLS_INDEPENDENTLY_PASS',positive_primary_days=210,exact_native_user_output_cold_windows=18,compiled_input_or_malformed_refusals=102,compiled_constitutive_refusals=6,genuine_compiled_input_controls=12,genuine_constitutive_controls=12,valid_other_native_dynamic_states=6,public_structural_early_refusals=96,public_endpoints=48,component_directories_for_dual_optimization_observer=components)
  return result

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--evidence',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert a.work.is_dir() and not list(a.work.iterdir());q=observe(a.evidence,a.optimization,a.work/'observed');a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'],flush=True)
