"""Independent original Linux artifact/source/input/native/public observations."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,io,json,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from optional_selector33_archives import Archive
from coefficient55_archive_science import positive
from experimental_project import load
from external_coefficients55 import POLICY,validate_candidate
H=lambda raw:hashlib.sha256(raw).hexdigest()
SOURCE='adaef41405e3346837a8746f67fba91028fec4ce';RUN=47262953951

def native(archive,prefix,project,checkpoint):
 q=json.loads(archive.get(prefix+'/RESULT.json'));assert q['status']=='REAL_COMPILED_COEFFICIENT55_INPUT_WITNESSES_AND_STRUCTURAL_PUBLIC_EARLY_REFUSALS_PASS' and q['physical_model_days']==q['compiler_executions']==0
 original=checkpoint.read_bytes();assert H(original)==q['actual_original_checkpoint_sha256']
 with zipfile.ZipFile(io.BytesIO(original)) as z:files={n:z.read(n) for n in z.namelist()}
 manifest=json.loads(files['checkpoint.json']);receipt=manifest['receipt'];counts=dict(refused=0,genuine=0,valid_alternative_dynamic_state=0,public_structural=0)
 assert len(q['controls'])==20
 for item in q['controls']:
  role=item['role'];assert 'reused_original_control' not in item
  raw=archive.get(prefix+'/'+role+'/origin/macro.bin');out=archive.get(prefix+'/'+role+'/donor.stdout');err=archive.get(prefix+'/'+role+'/donor.stderr')
  assert H(raw)==item['native_sha256'] and (b'HYBRID_READY' in out)==item['ready'] and b'HYBRID_DAY_RETURN' not in out
  if role.startswith('genuine'):
   # This is the real original SWAP driver, whose declared normal exit is100
   # (daily_host.close), rather than the standalone component driver's zero.
   assert item['ready'] and item['returncode']==100 and b'Swap normal completion!' in out and raw==files['macro.bin'];counts['genuine']+=1
  elif role=='root-same-size-valid-other-wet-carry':assert item['ready'] and item['returncode']==100 and b'Swap normal completion!' in out;counts['valid_alternative_dynamic_state']+=1
  else:assert not item['ready'] and item['returncode'] not in (0,100);counts['refused']+=1
  try:validate_candidate(raw,receipt,project)
  except ValueError as error:refusal=str(error)
  else:refusal=None
  assert refusal==item['python_structural_refusal']
  if role in ['array-both-consistent-finite-copies','scalar-both-consistent-finite-copies']:
   assert refusal is None and b'Foreign original external coefficient array witness' in out+err
  if refusal is not None:
   forged=archive.get(prefix+'/'+role+'/forged.zip');assert H(forged)==item['forged_zip_sha256'] and item['public_model_process_attempts']==[] and item['public_constructor_refusal']==refusal
   with zipfile.ZipFile(io.BytesIO(forged)) as z:
    actual=json.loads(z.read('checkpoint.json'));expected=json.loads(files['checkpoint.json']);expected['files']['macro.bin']=H(raw);assert actual==expected and z.read('macro.bin')==raw
    for name,value in files.items():
     if name not in ['checkpoint.json','macro.bin']:assert z.read(name)==value
   counts['public_structural']+=1
 assert counts==dict(refused=17,genuine=2,valid_alternative_dynamic_state=1,public_structural=16)
 return counts

def observe(evidence,opt,work):
 stem='COEFFICIENT55_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1'
 with ExitStack() as stack:
  archive=Archive(evidence,stem,stack);record=archive.record
  assert record['actual_workflow_source']==record['actual_observed_producer_source']==SOURCE and record['original_run_id']==RUN and record['original_HTTP_archive_bytes_claimed'] and not record['archive_or_original_SOURCE_BUILD_native_metadata_rewritten']
  index=(evidence/record['original_API_index']).read_bytes();assert H(index)==record['original_API_index_sha256'];api=next(v for v in json.loads(index)['artifacts'] if v['id']==record['artifact_id']);assert api['digest']=='sha256:'+record['sha256'] and api['size_in_bytes']==record['bytes'] and api['workflow_run']['head_sha']==SOURCE and api['workflow_run']['id']==RUN
  for name in archive.names:archive.get(name)
  cohort=json.loads(archive.get('PORTABLE.json'));assert cohort['status']=='FRESH_LINUX_SEVEN_COEFFICIENT55_CONTEXTS_FULL35_STRICT_BUDGET_CONVERGENCE_NATIVE_COLD_LAWS_AND_PUBLIC_PASS_NOT_ADMITTED' and cohort['actual_producer']==SOURCE and cohort['optimization']==opt
  assert archive.get('actual-source.txt').decode().strip()==SOURCE
  tree=subprocess.check_output(['git','rev-parse',SOURCE+'^{tree}'],cwd=R).decode().strip();assert archive.get('actual-tree.txt').decode().strip()==tree
  workflow='.github/workflows/nomacro-external-coefficient55.yml';assert archive.get('actual-workflow-path.txt').decode().strip()==workflow and archive.get('actual-workflow.yml')==subprocess.check_output(['git','show',SOURCE+':'+workflow],cwd=R)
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
  result=dict(status='RUNNING_ORIGINAL_LINUX_COEFFICIENT55_ARCHIVE_MATH',actual_original_source=SOURCE,original_run_id=RUN,optimization=opt,archive_sha256=record['sha256'],original_API_digest_verified=True,all_artifact_members_SHA_and_CRC_checked=True,complete_source_snapshot_indexed_bytes_verified=True,original_source_only_provider_model_executions=0,positive_contexts=[],compiler_executions=0,model_executions=0,canonical_admission=False)
  work.mkdir()
  for row in cohort['contexts']:
   name=row['name'];target=work/name;profile=name+'-full35';build=name+'-build/bundle'
   for role in ['day_donor','day_kernel']:assert archive.get(build+'/'+role).startswith(b'\x7fELF')
   value=positive({0:archive},0,profile,0,build,0,'inputs/'+name,target,executable_suffix='')
   project=load(target/'inputs',original_output=True,soil_table_policy=POLICY,water_polish_policy=row['explicit_water_polish_policy'])
   value['native_control_observer']=native(archive,name+'-native-day34',project,target/'profile/trajectory/accepted-column-1-day-34.zip')
   public=json.loads(archive.get(name+'-public/RESULT.json'));assert public['status']=='PUBLIC_COEFFICIENT55_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS' and public['actual_BUILD_sha256']==value['actual_BUILD_sha256'] and public['actual_full35_result_sha256']==value['profile_result_sha256']
   public_zip=archive.get(name+'-public/recovered/'+public['actual_public_checkpoint'].replace('\\','/').rsplit('/',1)[1])
   with zipfile.ZipFile(io.BytesIO(public_zip)) as z,zipfile.ZipFile(target/'profile/trajectory/accepted-column-1-day-9.zip') as warm:
    for filename in ['macro.bin','result.end']:assert z.read(filename)==warm.read(filename)
   assert public['public_endpoints']==8 and public['one_day_physical_trials']==4 and public['accepted_public_days']==2
   value['public_native_endpoint_and_runtime_report_checked']=True;result['positive_contexts'].append(value);print('COEFFICIENT55_ORIGINAL_LINUX_ARCHIVE_CONTEXT',opt,name,flush=True)
  component=work/'component-observations';component.mkdir();raw=archive.get('component-observations/RESULT.json');report=json.loads(raw);(component/'RESULT.json').write_bytes(raw)
  assert report['actual_source']==SOURCE and report['optimization']==opt and report['original_provider_sha256']==H(prepared)
  names={item[key] for item in report['compiler_and_link_commands']+report['contexts'] for key in ['stdout','stderr']}|{'positive-write/component-native.bin'}
  for name in names:
   dest=component/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(archive.get('component-observations/'+name))
  assert len(result['positive_contexts'])==7
  result.update(status='ORIGINAL_LINUX_SEVEN_FULL35_SOURCE_NATIVE_WATER_LAWS_COLD_COMPILED_AND_PUBLIC_CONTROLS_INDEPENDENTLY_PASS',positive_primary_days=245,exact_native_user_output_cold_windows=21,compiled_input_or_malformed_refusals=119,genuine_compiled_controls=14,valid_other_native_dynamic_states=7,public_structural_early_refusals=112,public_endpoints=56,component_directory_for_dual_optimization_observer=str(component))
  return result

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--evidence',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert a.work.is_dir() and not list(a.work.iterdir());q=observe(a.evidence,a.optimization,a.work/'observed');a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'],flush=True)
