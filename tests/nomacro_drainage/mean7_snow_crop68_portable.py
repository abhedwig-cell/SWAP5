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
 selection=json.loads((R/'integration/f-ci/nomacro-complete01/SWKMEAN68_SNOW_CROP_B_C_RUNTIME_SELECTION_V1.json').read_bytes());assert selection['C']['selected'] is True
 B_raw=(R/'integration/f-ci/nomacro-complete01/SWKMEAN68_WINDOWS_B_JOINT_INTERFACE_QUALIFICATION_V1.json').read_bytes();assert H(B_raw)==selection['C']['Windows_B_receipt_sha256'];B=json.loads(B_raw)
 assert B['status']=='BOUNDED_WINDOWS_SNOW_CROP68_JOINT_INTERFACE_QUALIFIED_CANONICAL_PENDING'
 assert not subprocess.check_output(['git','diff','--name-only',B['actual_program_source'],head,'--','app','src','tools','reference'],cwd=R)

 q=dict(status='RUNNING_SELECTED_PORTABLE_SNOW_CROP68_EVENT_CACHE_C_NOT_QUALIFIED',actual_source=head,optimization=a.optimization,commands=[],old_primary_periods_reexecuted=0,historical_field_calibration=False,canonical_admission=False)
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
  workflow='.github/workflows/nomacro-mean7-snow-crop68.yml';assert workflow in os.environ['GITHUB_WORKFLOW_REF']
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
  inputs=a.output/'inputs';inputs.mkdir();record=selection['C']['raw_inputs']
  with ExitStack() as stack:
   archive=Archive(GitArchiveSource(R,record['data']),record['stem'],stack);assert archive.record['sha256']==record['sha256']
   prefix='actual-event-inputs/';raw=archive.get(prefix+'INPUTS.json');manifest=json.loads(raw);assert H(raw)==selection['input_manifest_sha256'] and len(manifest['cases'])==4
   (inputs/'INPUTS.json').write_bytes(raw)
   for item in manifest['cases']:
    for name,pin in item['input_inventory'].items():
     body=archive.get(prefix+item['name']+'/'+name);assert H(body)==pin;target=inputs/item['name']/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body)
  builds=a.output/'builds';builds.mkdir();source_work=a.output/'source-A-build';source_work.mkdir();source_report=a.output/'SOURCE_A.json'
  run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_snow_crop68_source_interfaces.py','--manifest',inputs/'INPUTS.json','--input-root',inputs,'--reference',provider,'--output',source_work,'--report',source_report,'--optimization',a.optimization],'four-exact-current-Snow-crop-source-A',120)
  A=json.loads(source_report.read_bytes());assert A['emitted']==4 and A['refused']==0 and A['compiler_executions']==A['model_executions']==0
  q['contexts']=[]
  for item in manifest['cases']:
   kind=('water' if item['kind']=='water' else 'cde')+'-'+item['crop'];build=builds/kind;build.mkdir();profile=a.output/(kind+'-profile');witness=a.output/(kind+'-native');work=builds/(kind+'-native');work.mkdir();science=a.output/(kind+'-independent.json')
   run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_snow_crop68_feedback.py','--inputs',inputs/item['name'],'--reference-work',provider,'--build',build,'--output',profile,'--optimization',a.optimization,'--source-A-report',source_report],kind+'-new-primary-and-own-cold',600)
   bundle=build/'bundle'
   run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_snow_crop68_native_probe.py','--inputs',inputs/item['name'],'--reference-work',provider,'--build',bundle,'--profile',profile,'--work',work,'--output',witness],kind+'-readonly-native',180)
   run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_snow_crop68_native_science.py','--inputs',inputs/item['name'],'--build',bundle,'--profile',profile,'--witness',witness,'--output',science],kind+'-independent-native-science',90)
   rows=[json.loads(line) for line in (profile/'trajectory/daily.jsonl').read_text().splitlines()];assert rows[1]['stock_end_cm'][2]>0 and rows[2]['stock_end_cm'][2]<rows[1]['stock_end_cm'][2]
   if (a.optimization,kind) in [('O0','water-simple'),('O0','cde-wofost'),('O2','water-wofost'),('O2','cde-simple')]:
    run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_snow_crop68_native_controls.py','--inputs',inputs/item['name'],'--reference-work',provider,'--build',bundle,'--profile',profile,'--output',a.output/(kind+'-footer-controls')],kind+'-compiled-and-public-footer-controls',300)
    run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_snow_crop68_cache_controls.py','--inputs',inputs/item['name'],'--reference-work',provider,'--build',bundle,'--profile',profile,'--science',science,'--output',a.output/(kind+'-cache-controls')],kind+'-compiled-cache-and-root-controls',120)
    if item['crop_type']==2:
     run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_snow_crop68_crop_native_controls.py','--inputs',inputs/item['name'],'--reference-work',provider,'--build',bundle,'--profile',profile,'--probe',witness,'--output',a.output/(kind+'-crop-field-controls')],kind+'-compiled-crop-field-controls',120)
   q['contexts'].append(dict(name=item['name'],actual_primary_result_sha256=H((profile/'RESULT.json').read_bytes()),actual_independent_science_sha256=H(science.read_bytes()),new_primary_days=4,own_cold_windows=1));save()
  q.update(status='FOUR_SELECTED_UBUNTU_SNOW_CROP68_JOINT_NATIVE_COLD_AND_CURRENT_REFUSALS_PASS_ARCHIVE_SCIENCE_PENDING',new_primary_days=16,new_own_cold_windows=4,heat_energy_PDE_equivalence='NOT_QUALIFIED',whole_scientific_status='NOT_QUALIFIED')
 except Exception as error:q.update(status='FAILED_OR_CENSORED_PORTABLE_SNOW_CROP68_ORIGINAL_ROLES_RETAINED_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)


if __name__=='__main__':main()
