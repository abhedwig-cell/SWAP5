"""One genuine current-reader origin from an exactly unchanged old program."""
from pathlib import Path
import ast,hashlib,json,subprocess,zipfile
from explicit_bottom9_runtime import m
R=Path(__file__).resolve().parents[2]
SHA=lambda b:hashlib.sha256(b).hexdigest()

def exact_program(old_bundle,reader_bundle,old_source):
 old_raw=(old_bundle/'BUILD.json').read_bytes();new_raw=(reader_bundle/'BUILD.json').read_bytes();old,new=json.loads(old_raw),json.loads(new_raw)
 assert old['project']==new['project'] and old['inputs']==new['inputs']
 for key in ('compiler_sha256','target','donor_flags','kernel_flags','donor_generated','donor_objects','donor_modules','ttutil_modules','ttutil_library','kernel_sources','adapter','driver','budget_source','floating_point_profile','time_step_policy','water_polish_policy'):
  assert old['identity'][key]==new['identity'][key],key
 for name,digest in old['identity']['donor_generated'].items():
  before=(old_bundle/name).read_bytes();after=(reader_bundle/name).read_bytes();assert SHA(before)==digest and before==after
 assert set(old['executable_sha256'])==set(new['executable_sha256'])=={'donor','kernel'}
 for key,name in [('donor','day_donor'),('kernel','day_kernel')]:
  assert SHA(m.h.executable(old_bundle,name).read_bytes())==old['executable_sha256'][key]
  assert SHA(m.h.executable(reader_bundle,name).read_bytes())==new['executable_sha256'][key]
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 def definitions(rev,file):
  body=subprocess.check_output(['git','show',rev+':'+file],cwd=R).decode('utf8');return {v.name:ast.get_source_segment(body,v) for v in ast.parse(body).body if isinstance(v,(ast.FunctionDef,ast.ClassDef))}
 before=definitions(old_source,'app/hybrid_water/daily_host.py');after=definitions(head,'app/hybrid_water/daily_host.py');before.pop('build');after.pop('build');assert before==after
 assert definitions(old_source,'app/hybrid_water/daily_coupling.py')['CoupledDailyColumn']==definitions(head,'app/hybrid_water/daily_coupling.py')['CoupledDailyColumn']
 return dict(all_generated_program_bytes_flags_original_provider_kernel_and_inputs_exact=True,all_nonbuild_model_runtime_function_and_class_definitions_exact=True,CoupledDailyColumn_class_literal_exact=True,original_BUILD_sha256=SHA(old_raw),current_reader_BUILD_sha256=SHA(new_raw),original_binary_producer=old_source,actual_reader_observer_source=head)

def current_origin(inputs,reader,reference,project,prior,full,day,out):
 old=Path(prior['build_root']);old_meta=json.loads((old/'BUILD.json').read_bytes());assert SHA((old/'BUILD.json').read_bytes())==prior['actual_BUILD_sha256']
 proof=exact_program(old,reader,prior['actual_binary_producer_source']);meta,_=m.validate_bundle(reader,reference,project)
 source=full/f'accepted-column-1-day-{day-1}.zip';source_sha=SHA(source.read_bytes());out.mkdir();origin=out/'verified-original'
 receipt=m.h.verify_checkpoint(source,day-1,old_meta['binding'],origin)
 trajectory=out/'current-reader-day';trajectory.mkdir()
 result,seconds=m.bounded(90,lambda:m.h.run(m.h.executable(reader,'day_donor'),m.h.executable(reader,'day_kernel'),inputs,trajectory,day,checkpoint_day=day-1,origin=origin,origin_receipt=receipt,runtime=True,publish_day=day,checkpoint_binding=meta['binding'],model=project.model,project=project))
 assert result['committed_days']==1 and result['first_refusal'] is None
 target=trajectory/f'accepted-column-1-day-{day}.zip'
 with zipfile.ZipFile(target) as z,zipfile.ZipFile(full/f'accepted-column-1-day-{day}.zip') as warm:
  assert json.loads(z.read('checkpoint.json'))['binding']==meta['binding']
  for name in ('macro.bin','result.end'):assert z.read(name)==warm.read(name),name
 assert SHA(source.read_bytes())==source_sha
 proof.update(status='GENUINE_CURRENT48_READER_ONE_DAY_POSTIMAGE_EXACT_TO_QUALIFIED_WARM',original_origin_sha256=source_sha,actual_current_origin_sha256=SHA(target.read_bytes()),accepted_reader_days=1,actual_reader_seconds=seconds,full_qualified_periods_reexecuted=0,original_checkpoint_or_BUILD_rebound=False)
 (out/'RESULT.json').write_text(json.dumps(proof,indent=2)+'\n');return target,proof
