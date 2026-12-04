"""Read genuine original58 Linux artifacts; no model, compiler or source alias."""
from pathlib import Path
import hashlib,io,json,zipfile
from coefficient58_archive_science import positive,native,constitutive,age_constitutive
from experimental_project import load
from coefficient58_policies import policies
H=lambda b:hashlib.sha256(b).hexdigest();SOURCE='42ccc8ca703f001e588fa4b2574b988f3404bf5e'
def observe_archive(archive,opt,work):
 raw=archive.get('qualification/RESULT.json');q=json.loads(raw);portable=json.loads(archive.get('PORTABLE.json'));assert portable['status']=='FRESH_PORTABLE_CALENDAR58_SIX_EIGHTDAY_NATIVE_PUBLIC_QUALIFICATION_PASS_NOT_ADMITTED' and portable['actual_source']==SOURCE
 assert q['status']=='SIX_CALENDAR58_NATIVE_CONSTITUTIVE_REFUSALS_PUBLIC_TRANSACTIONS_AND_COLD_PASS_NOT_ADMITTED' and q['actual_observer']==SOURCE and q['optimization']==opt and len(q['contexts'])==6
 assert q['new_primary_days']==48 and q['retained_primary_days']==q['old_primary_periods_reexecuted']==0
 root=q['contexts'][0]['profile'].removesuffix('qualification/c0-profile');assert root.endswith('/')
 def member(path):
  assert path.startswith(root);return path[len(root):]
 class Members:
  def __init__(self,roots):self.files={virtual+'/'+name[len(prefix)+1:]:(archive,name) for virtual,prefix in roots.items() for name in archive.names if name.startswith(prefix+'/')};self.names=self.files
  def get(self,name):a,path=self.files[name];return a.get(path)
 work.mkdir();out=[]
 for i,row in enumerate(q['contexts']):
  roots=dict(profile=member(row['profile']),build=member(row['build']),inputs='inputs/'+row['name'],native=member(row['native']),constitutive=member(row['constitutive']),public=member(row['public']));view=Members(roots);target=work/('c'+str(i));value=positive(view,'profile','build','inputs',target,executable_suffix='');assert value['actual_binary_producer']==row['actual_model_source']==SOURCE and value['actual_BUILD_sha256']==row['actual_BUILD_sha256'] and value['profile_result_sha256']==row['actual_profile_sha256']
  soil,water=policies(target/'inputs');project=load(target/'inputs',original_output=True,soil_table_policy=soil,water_polish_policy=water);checkpoint=target/'profile/trajectory/accepted-column-1-day-2.zip';value['native_input_controls']=native(view,'native',project,checkpoint);value['native_constitutive_controls']=age_constitutive(view,'constitutive',value['actual_BUILD_sha256'],checkpoint,project.nodes) if project.age else constitutive(view,'constitutive',value['actual_BUILD_sha256'],checkpoint)
  publicraw=view.get('public/RESULT.json');public=json.loads(publicraw);assert public['status']=='PUBLIC_CALENDAR58_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS' and public['actual_BUILD_sha256']==value['actual_BUILD_sha256'] and public['actual_original_profile_result_sha256']==value['profile_result_sha256'] and public['actual_public_window']==[2,4]
  assert public['physical_Fortran_compiler_executions']==0 and public['support_C_compiler_executions']==len(public['support_C_compiler_commands'])==2
  for command in public['support_C_compiler_commands']:assert Path(command['command'][0]).stem.lower() in ('gcc','cc','clang') and command['returncode']==0
  endpoint=view.get('public/recovered/'+public['actual_public_checkpoint'].replace('\\','/').rsplit('/',1)[1])
  with zipfile.ZipFile(io.BytesIO(endpoint)) as accepted,zipfile.ZipFile(target/'profile/trajectory/accepted-column-1-day-4.zip') as reference:
   for name in ('result.end','macro.bin'):assert accepted.read(name)==reference.read(name)
  assert (public['public_endpoints'],public['one_day_physical_trials'],public['accepted_public_days'])==(8,4,2)
  value.update(name=row['name'],actual_original_profile=row['profile'],actual_original_build=row['build'],public_report_sha256=H(publicraw),public_complete_native_endpoint_exact=True,output_disabled_not_misclassified_as_enabled=any(v['user_output_disabled_by_literal_SWCSV0'] for v in value['exact_cold_windows']));out.append(value);print('INDEPENDENT_ORIGINAL58_LINUX_CONTEXT_PASS',opt,row['name'],flush=True)
 assert sum(v['native_input_controls']['refused'] for v in out)==102 and sum(v['native_constitutive_controls']['compiled_constitutive_refusals'] for v in out)==9
 return dict(status='SIX_ORIGINAL_LINUX58_EIGHTDAY_NATIVE_LAWS_COLD_INPUT_CONSTITUENT_REFUSALS_AND_PUBLIC_SCIENCE_PASS',actual_original_producer=SOURCE,optimization=opt,actual_campaign_result_sha256=H(raw),contexts=out,primary_days=48,exact_cold_windows=12,compiled_input_refusals=102,compiled_state_refusals=9,compiled_genuine_controls=24,valid_other_native_dynamic_states=6,public_structural_early_refusals=96,public_endpoints=48,public_support_C_compilations=12,public_physical_Fortran_compilations=0,compiler_executions=0,model_executions=0,canonical_admission=False)
