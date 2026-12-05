"""Read actual Windows/Ubuntu59 archives, retaining each original producer ID."""
from pathlib import Path
import hashlib,io,json,zipfile
from coefficient59_archive_science import positive,native,constitutive,age_constitutive
from experimental_project import load
from coefficient59_policies import policies
H=lambda b:hashlib.sha256(b).hexdigest()
WINDOWS_SOURCE='d1dfb15cbd1ed1bf528de20a56dfea8219390a49'
LINUX_SOURCE='41cba9a98b6aa8ae51bade502908260b8936553c'


def observe_archive(cohort,initial,host,opt,work):
 assert host in ('Windows','Ubuntu') and opt in ('O0','O2');windows=host=='Windows';source=WINDOWS_SOURCE if windows else LINUX_SOURCE
 prefix='original-Windows-'+opt+'-qualification-v1' if windows else 'qualification';raw=cohort.get(prefix+'/RESULT.json');q=json.loads(raw)
 assert q['status']=='EIGHT_CALENDAR59_NATIVE_CONSTITUTIVE_REFUSALS_PUBLIC_TRANSACTIONS_AND_COLD_PASS_NOT_ADMITTED' and q['actual_observer']==source and q['optimization']==opt and len(q['contexts'])==8
 assert q['new_primary_days']==32 and q['retained_primary_days']==q['old_primary_periods_reexecuted']==0
 if not windows:
  portable=json.loads(cohort.get('PORTABLE.json'));assert portable['status']=='FRESH_PORTABLE_CALENDAR59_EIGHT_FOURDAY_NATIVE_PUBLIC_QUALIFICATION_PASS_NOT_ADMITTED' and portable['actual_source']==source and portable['original_input_data']=='01378c3eb2820d786dfc86f440bd2a5611bacc03'
 class Members:
  def __init__(self,roots):self.files={virtual+'/'+name[len(at)+1:]:(archive,name) for virtual,(archive,at) in roots.items() for name in archive.names if name.startswith(at+'/')};self.names=self.files
  def get(self,name):archive,path=self.files[name];return archive.get(path)
 work.mkdir();out=[]
 for i,row in enumerate(q['contexts']):
  name=row['name'];inputs=(initial,'original-inputs-v1/'+name) if windows else (cohort,'inputs/'+name)
  build='original-Windows-'+opt+'-builds/c'+str(i)+'/bundle' if windows else 'builds/c'+str(i)+'/bundle'
  for key,tail in [('profile','c'+str(i)+'-profile'),('build','c'+str(i)+'/bundle'),('native','c'+str(i)+'-native'),('constitutive','c'+str(i)+'-constitutive'),('public','c'+str(i)+'-public')]:assert row[key].replace('\\','/').endswith('/'+tail)
  roots=dict(profile=(cohort,prefix+'/c'+str(i)+'-profile'),build=(cohort,build),inputs=inputs,native=(cohort,prefix+'/c'+str(i)+'-native'),constitutive=(cohort,prefix+'/c'+str(i)+'-constitutive'),public=(cohort,prefix+'/c'+str(i)+'-public'))
  view=Members(roots);target=work/('c'+str(i));value=positive(view,'profile','build','inputs',target,executable_suffix='.exe' if windows else '')
  assert value['actual_binary_producer']==row['actual_model_source']==source and value['actual_BUILD_sha256']==row['actual_BUILD_sha256'] and value['profile_result_sha256']==row['actual_profile_sha256']
  soil,water=policies(target/'inputs');project=load(target/'inputs',original_output=True,soil_table_policy=soil,water_polish_policy=water);checkpoint=target/'profile/trajectory/accepted-column-1-day-2.zip'
  value['native_input_controls']=native(view,'native',project,checkpoint);assert value['native_input_controls']['retained_original_native_initializers']==0
  value['native_constitutive_controls']=age_constitutive(view,'constitutive',value['actual_BUILD_sha256'],checkpoint,project.nodes) if project.age else constitutive(view,'constitutive',value['actual_BUILD_sha256'],checkpoint)
  publicraw=view.get('public/RESULT.json');public=json.loads(publicraw);assert public['status']=='PUBLIC_CALENDAR59_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS' and public['actual_BUILD_sha256']==value['actual_BUILD_sha256'] and public['actual_original_profile_result_sha256']==value['profile_result_sha256'] and public['actual_public_window']==[2,4]
  assert public['physical_Fortran_compiler_executions']==0 and public['support_C_compiler_executions']==len(public['support_C_compiler_commands'])==2
  for command in public['support_C_compiler_commands']:assert Path(command['command'][0]).stem.lower() in ('gcc','cc','clang') and command['returncode']==0
  endpoint=view.get('public/recovered/'+public['actual_public_checkpoint'].replace('\\','/').rsplit('/',1)[1])
  with zipfile.ZipFile(io.BytesIO(endpoint)) as accepted,zipfile.ZipFile(target/'profile/trajectory/accepted-column-1-day-4.zip') as reference:
   for member in ('result.end','macro.bin'):assert accepted.read(member)==reference.read(member)
  assert (public['public_endpoints'],public['one_day_physical_trials'],public['accepted_public_days'])==(8,4,2)
  value.update(name=name,actual_original_profile=row['profile'],actual_original_build=row['build'],public_report_sha256=H(publicraw),public_complete_native_endpoint_exact=True);out.append(value);print('INDEPENDENT_ORIGINAL59_HOST_CONTEXT_PASS',host,opt,name,flush=True)
 assert sum(v['native_input_controls']['refused'] for v in out)==136 and sum(v['native_constitutive_controls']['compiled_constitutive_refusals'] for v in out)==12
 return dict(status='EIGHT_ORIGINAL59_FOURDAY_NATIVE_LAWS_MONTH_EVENT_COLD_INPUT_CONSTITUENT_REFUSALS_AND_PUBLIC_SCIENCE_PASS',actual_original_producer=source,host=host,optimization=opt,actual_campaign_result_sha256=H(raw),contexts=out,primary_days=32,exact_cold_windows=8,compiled_input_refusals=136,compiled_state_refusals=12,compiled_genuine_controls=32,valid_other_native_dynamic_states=8,public_structural_early_refusals=128,public_endpoints=64,public_support_C_compilations=16,public_physical_Fortran_compilations=0,compiler_executions=0,model_executions=0,canonical_admission=False)
