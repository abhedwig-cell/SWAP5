"""Read exact host57 observations; never launch a model or old owner.

Members is an explicit archive view. Original BUILD/source/path records are
read unchanged; they are never presented as a different checkout or producer.
"""
from pathlib import Path
import hashlib,io,json,subprocess,zipfile
from coefficient57_archive_science import positive,native,constitutive,age_constitutive
from experimental_project import load
H=lambda b:hashlib.sha256(b).hexdigest()
SOURCE='cddd04f4057b7fc8a2826460f0226e6b4aa272dc'
W='C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600/'


def observe_archive(archive,input_archive,opt,work,host='Windows'):
 assert host in ('Windows','Linux')
 campaign='work/evidence/c57w'+opt[1]+'-complete-v3' if host=='Windows' else 'qualification';raw=archive.get(campaign+'/RESULT.json');q=json.loads(raw)
 assert q['status']=='HOST_SEVEN_PROCESS57_FULL35_NATIVE_LAWS_COLD_INPUT_CONSTITUTIVE_REFUSALS_AND_PUBLIC_PASS_NOT_ADMITTED' and len(q['contexts'])==7 and q['optimization']==opt
 assert q['actual_observer']==SOURCE and q['actual_host']==host
 if host=='Windows':assert q['actual_finalizer_source']==SOURCE and q['already_completed_full35_periods_reexecuted']==0
 else:assert q['unchanged_qualified_full_periods_reexecuted']==0
 result=dict(status='RUNNING_INDEPENDENT_HOST57_ARCHIVED_SCIENCE',actual_host=host,actual_original_producer=SOURCE,optimization=opt,actual_campaign_result_sha256=H(raw),contexts=[],compiler_executions=0,model_executions=0,source_or_BUILD_rebound=False,canonical_admission=False)
 work.mkdir()
 class Members:
  def __init__(self,roots):
   self.files={virtual+'/'+name[len(prefix)+1:]:(source,name) for virtual,(source,prefix) in roots.items() for name in source.names if name.startswith(prefix+'/')};self.names=self.files
  def get(self,name):
   source,path=self.files[name];return source.get(path)
 def actual_member(path):
  value=str(path).replace('\\','/')
  root=W if host=='Windows' else str(q['contexts'][0]['profile']).removesuffix('qualification/c0-full35')
  assert value.startswith(root) and root.endswith('/'),'Unknown original source location: '+value
  return ('work/' if host=='Windows' else '')+value[len(root):]
 for index,row in enumerate(q['contexts']):
  name=row['name'];original='work/evidence/c57w'+opt[1]+'-v2' if host=='Windows' else 'qualification'
  roots=dict(profile=(archive,actual_member(row['profile'])),build=(archive,actual_member(row['build'])),inputs=(input_archive,('work/evidence/coefficient57-inputs-v3/' if host=='Windows' else 'inputs/')+name),native=(archive,actual_member(row['native_actual_recovery_path']) if 'native_actual_recovery_path' in row else original+'/c'+str(index)+'-native'),constitutive=(archive,actual_member(row['constitutive_actual_recovery_path']) if 'constitutive_actual_recovery_path' in row else original+'/c'+str(index)+'-constitutive'),public=(archive,actual_member(row['public_actual_recovery_path']) if 'public_actual_recovery_path' in row else original+'/c'+str(index)+'-public'))
  view=Members(roots);target=work/('c'+str(index));value=positive(view,'profile','build','inputs',target,executable_suffix='.exe' if host=='Windows' else '')
  project=load(target/'inputs',original_output=True,soil_table_policy=row['explicit_soil_policy'],water_polish_policy=row['explicit_water_policy']);assert value['actual_binary_producer']==SOURCE
  checkpoint=target/'profile/trajectory/accepted-column-1-day-34.zip';value['native_input_controls']=native(view,'native',project,checkpoint)
  value['native_constitutive_controls']=age_constitutive(view,'constitutive',value['actual_BUILD_sha256'],checkpoint,project.nodes) if project.age else constitutive(view,'constitutive',value['actual_BUILD_sha256'],checkpoint)
  public_raw=view.get('public/RESULT.json');public=json.loads(public_raw)
  assert public['status']=='PUBLIC_PROCESS57_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS' and public['actual_BUILD_sha256']==value['actual_BUILD_sha256'] and public['actual_full35_result_sha256']==value['profile_result_sha256']
  assert public['physical_Fortran_compiler_executions']==0 and public['support_C_compiler_executions']==len(public['support_C_compiler_commands'])==2
  for command in public['support_C_compiler_commands']:
   assert Path(command['command'][0]).stem.lower() in ('gcc','cc','clang') and command['returncode']==0 and command['seconds']>=0
  endpoint=view.get('public/recovered/'+public['actual_public_checkpoint'].replace('\\','/').rsplit('/',1)[1])
  with zipfile.ZipFile(io.BytesIO(endpoint)) as accepted,zipfile.ZipFile(target/'profile/trajectory/accepted-column-1-day-9.zip') as reference:
   for filename in ['result.end','macro.bin']:assert accepted.read(filename)==reference.read(filename)
  assert (public['public_endpoints'],public['one_day_physical_trials'],public['accepted_public_days'])==(8,4,2)
  value.update(name=name,actual_original_build=row['build'],actual_original_profile=row['profile'],actual_native_input_archive_prefix=roots['native'][1],public_complete_native_endpoint_exact=True,public_support_C_compilations=public['support_C_compiler_executions'],public_physical_Fortran_compilations=0,public_report_sha256=H(public_raw));result['contexts'].append(value);print('INDEPENDENT_HOST57_CONTEXT_PASS',host,opt,name,flush=True)
 assert archive.get(campaign+'/RESULT.json')==raw
 native_refusals=sum(v['native_input_controls']['refused'] for v in result['contexts']);state_refusals=sum(v['native_constitutive_controls']['compiled_constitutive_refusals'] for v in result['contexts'])
 result.update(status='SEVEN_HOST57_ORIGINAL_FULL35_NATIVE_AGE_CDE_COLD_INPUT_STATE_REFUSALS_AND_PUBLIC_SCIENCE_PASS',primary_days=245,exact_cold_windows=21,compiled_input_refusals=native_refusals,compiled_state_refusals=state_refusals,compiled_genuine_controls=28,valid_other_native_dynamic_states=7,public_structural_early_refusals=112,public_endpoints=56,public_support_C_compilations=14,public_physical_Fortran_compilations=0)
 assert native_refusals==119 and state_refusals==10
 return result
