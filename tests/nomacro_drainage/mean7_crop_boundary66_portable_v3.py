"""Fresh actual Ubuntu provider and selected crop_boundary66 C; preserve all failure roles."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,os,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from coefficient59_source_snapshot import capture
from mean7_table60_module import SOURCE_LF
import user_prepare
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert sys.platform.startswith('linux') and not a.output.exists();a.output.mkdir()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 selection=json.loads((R/'integration/f-ci/nomacro-complete01/SWKMEAN66_BROAD_C_RUNTIME_SELECTION_V1.json').read_bytes());assert selection['execute_C'] is True
 q=dict(status='RUNNING_FRESH_PORTABLE_CROP_BOUNDARY66_SELECTED_A_B_C',actual_source=head,optimization=a.optimization,commands=[],old_primary_periods_reexecuted=0,historical_field_calibration=False,canonical_admission=False)
 save=lambda:(a.output/'PORTABLE.json').write_text(json.dumps(q,indent=2)+'\n')
 save()
 def run(cmd,role,cap):
  tick=time.perf_counter();row=dict(role=role,command=list(map(str,cmd)));q['commands'].append(row);save()
  try:
   with (a.output/(role+'.stdout')).open('xb') as out,(a.output/(role+'.stderr')).open('xb') as err:cp=subprocess.run(row['command'],cwd=R,stdout=out,stderr=err,timeout=cap)
   row['returncode']=cp.returncode;cp.check_returncode()
  except subprocess.TimeoutExpired:row.update(returncode=None,wall_censored=True);raise
  finally:row['seconds']=time.perf_counter()-tick;save()
 try:
  workflow='.github/workflows/nomacro-mean7-crop-boundary66.yml';assert workflow in os.environ['GITHUB_WORKFLOW_REF']
  (a.output/'actual-workflow.yml').write_bytes((R/workflow).read_bytes());(a.output/'actual-source.txt').write_text(head+'\n')
  source=a.output/'source';source.mkdir();capture(R,head,source/'actual-producer-source.zip',source/'actual-producer-source-inventory.json',scopes=('app','src','tools','tests'))
  recovery=json.loads((R/'integration/f-ci/nomacro-complete01/SWKMEAN65_PORTABLE_ORIGINAL_A_NO_REPLAY_RECOVERY_V1.json').read_bytes());record=recovery['original_artifacts'][a.optimization]
  recovered=a.output/'retained-first-attempt';recovered.mkdir()
  with ExitStack() as stack:
   archive=Archive(GitArchiveSource(R,recovery['actual_retained_data']),record['stem'],stack);assert archive.record['sha256']==record['sha256']
   for name in archive.names:
    target=recovered/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(archive.get(name))
  original_prep=json.loads((recovered/'original-provider/PREPARED.json').read_bytes());same_toolchain=original_prep['toolchain']==user_prepare.toolchain();q['original_numeric_A_recovery']=dict(original_source=recovery['actual_original_source'],original_artifact=record,restored_all_original_member_hashes=True,toolchain_exact=same_toolchain,old_source_or_BUILD_rebound=False);save()
  provider=recovered/'original-provider' if same_toolchain else a.output/'original-provider'
  if same_toolchain:
   user_prepare.validate(provider);original_numeric=(recovered/'numeric-A/RESULT.json').read_bytes();assert H(original_numeric)==record['original_numeric_A_report_sha256'];old_numeric=json.loads(original_numeric);assert old_numeric['actual_source']==recovery['actual_original_source'] and old_numeric['primary_model_periods']==0
   q['inherited_original_numeric_A']=dict(actual_source=old_numeric['actual_source'],original_result_sha256=H(original_numeric),new_queries=0,new_compiler_executions=0,original_20100_queries_preserved=True)
  else:
   prepared=user_prepare.prepare(provider);assert prepared['original_model_executions']==0;user_prepare.validate(provider);q['fresh_numeric_A_reason']='Current runner toolchain differs from exact retained original component. Fresh A is selected for that changed compiler dependency only.'
  raw=(provider/'PREPARED.json').read_bytes();prep=json.loads(raw);q['actual_PREPARED_sha256']=H(raw);pins={}
  for name,pin in SOURCE_LF.items():
   body=(provider/'build/swap-selected'/name).read_bytes();assert H(body.replace(b'\r\n',b'\n'))==pin and H(body)==prep['provider_files']['build/swap-selected/'+name];pins[name]=dict(raw_sha256=H(body),LF_sha256=pin)
  if not same_toolchain:
   proof=a.output/'fresh-numeric-provider-proof.json';proof.write_text(json.dumps(dict(status='FRESH_LINUX_PROVIDER_EXACT_ORIGINAL_MEAN7_NUMERIC_SOURCE_LF_BINDING_NO_OLD_OBJECT_REUSE',actual_source=head,actual_PREPARED_sha256=q['actual_PREPARED_sha256'],actual_numeric_sources=pins),indent=2)+'\n');work=a.output/'numeric-A-build';work.mkdir();evidence=a.output/'numeric-A';evidence.mkdir();run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_table60_module.py','--provider',provider,'--build',work,'--evidence',evidence,'--optimization',a.optimization,'--portable-provider-proof',proof],'fresh-actual-original-lookup-object-A-changed-toolchain-only',180)
  save()
  inputs=a.output/'inputs';inputs.mkdir();record=selection['raw_inputs']
  with ExitStack() as stack:
   archive=Archive(GitArchiveSource(R,record['data']),record['stem'],stack);assert archive.record['sha256']==record['sha256']
   raw=archive.get('actual-new-inputs/INPUTS.json');manifest=json.loads(raw);assert H(raw)==selection['input_manifest_sha256'] and len(manifest['cases'])==120;restore=json.loads(archive.get('ORIGINAL_UNCHANGED_INPUT_MEMBER_RESTORE_MAP_V1.json'));(inputs/'INPUTS.json').write_bytes(raw);cache={}
   for item in manifest['cases']:
    for name,pin in item['input_inventory'].items():
     key=item['name']+'/'+name;entry=restore[key]
     if 'this_capsule_member' in entry:body=archive.get(entry['this_capsule_member'])
     else:
      locator=(entry['data'],entry['archive'])
      if locator not in cache:cache[locator]=Archive(GitArchiveSource(R,locator[0]),locator[1],stack)
      body=cache[locator].get(entry['member']);assert len(body)==entry['bytes']
     assert H(body)==pin;target=inputs/item['name']/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body)
  original_A=json.loads((R/'integration/f-ci/nomacro-complete01/SWKMEAN66_LINUX_ELF_RESTORE_AND_SOURCE_A_NO_REPLAY_RECOVERY_V1.json').read_bytes());prior_A=original_A['optimizations'][a.optimization];source_report=a.output/'SOURCE_A.json'
  unchanged_provider=q['actual_PREPARED_sha256']==prior_A['actual_PREPARED_sha256'];unchanged_source=not subprocess.check_output(['git','diff','--name-only',prior_A['actual_original_source_A'],head,'--','app','src','tools','reference'],cwd=R)
  if unchanged_provider and unchanged_source:
   with ExitStack() as stack:
    old_A=Archive(GitArchiveSource(R,original_A['actual_retained_data']),prior_A['stem'],stack);assert old_A.record['sha256']==prior_A['archive_sha256'];body=old_A.get('SOURCE_A.json');assert H(body)==prior_A['actual_source_A_sha256'];old_report=json.loads(body);assert old_report['actual_source']==prior_A['actual_original_source_A'] and old_report['emitted']==120 and old_report['refused']==0 and not old_report['blocked_calls'];source_report.write_bytes(body)
   q['inherited_original_source_A']=dict(actual_original_source=old_report['actual_source'],original_report_sha256=H(body),actual_retained_data=original_A['actual_retained_data'],source_emission_executions=0,compiler_executions=0,model_executions=0,original_report_not_rebound=True,provider_and_production_source_unchanged=True);save()
  else:
   source_work=a.output/'source-A';source_work.mkdir();source_report=a.output/'SOURCE_A.json';run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_crop_boundary66_source_interfaces.py','--manifest',inputs/'INPUTS.json','--input-root',inputs,'--reference',provider,'--output',source_work,'--report',source_report,'--optimization',a.optimization],'actual-platform-source-A120-before-primary',900)
   q['fresh_source_A_reason']='Actual compiler/provider or production source changed; source-only preflight selected only for that dependency.';save()
  builds=a.output/'builds';builds.mkdir();save()
  run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_crop_boundary66_campaign_v3.py','--inputs',inputs,'--reference-work',provider,'--build-root',builds,'--output',a.output/'campaign','--optimization',a.optimization,'--source-A-report',source_report],'one-hundred-twenty-selected-crop-boundary-constituent-cold-native-contexts',10000)
  campaign=json.loads((a.output/'campaign/CAMPAIGN.json').read_bytes());assert campaign['new_primary_days']==380 and campaign['inherited_primary_days']==100 and campaign['new_own_cold_windows']==96 and campaign['inherited_own_cold_windows']==24 and campaign['observer_failed_original_primary_recovered_without_replay']==1
  q.update(status='ONE_HUNDRED_TWENTY_UBUNTU_CROP_BOUNDARY66_CONTEXTS_REAL_NATIVE_POINT_LAWS_AND_COLD_PASS_NOT_ADMITTED',new_primary_days=380,inherited_original_primary_days=100,new_own_cold_windows=96,inherited_original_cold_windows=24,heat_energy_PDE_equivalence='NOT_QUALIFIED')
 except Exception as error:q.update(status='FAILED_OR_CENSORED_PORTABLE_CROP_BOUNDARY66_ACTUAL_ROLES_RETAINED_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)


if __name__=='__main__':main()
