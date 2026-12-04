"""Independent actual Windows CDE56 raw state, mass, controls and cold observations."""
from pathlib import Path
import argparse,hashlib,io,json,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from coefficient56_archive_science import positive,native,constitutive
from experimental_project import load
H=lambda b:hashlib.sha256(b).hexdigest()


def observe(root,opt,work):
 E=root.parent
 raw=(root/'RESULT.json').read_bytes();q=json.loads(raw);assert q['status']=='WINDOWS_SIX_CDE56_FULL35_NATIVE_LAWS_COLD_INPUT_CONSTITUTIVE_REFUSALS_AND_PUBLIC_PASS_NOT_ADMITTED' and len(q['contexts'])==6 and q['optimization']==opt
 output=dict(status='RUNNING_INDEPENDENT_WINDOWS56_ACTUAL_RAW_SCIENCE',actual_original_campaign_source=q['actual_observer'],actual_current_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),optimization=opt,actual_campaign_result_sha256=H(raw),positive_contexts=[],compiler_executions=0,model_executions=0,source_or_BUILD_rebound=False,canonical_admission=False)
 work.mkdir()
 class Local:
  def __init__(self,roots):self.files={prefix+'/'+p.relative_to(directory).as_posix():p for prefix,directory in roots.items() for p in directory.rglob('*') if p.is_file()};self.names=self.files
  def get(self,name):return self.files[name].read_bytes()
 for index,row in enumerate(q['contexts']):
  name=row['name'];inputs=E/'coefficient56-inputs-v2'/name;full=Path(row['profile']);build=Path(row['build']);nroot=Path(row['native_retained_original_path']) if 'native_retained_original_path' in row else root/('c'+str(index)+'-native');croot=root/('c'+str(index)+'-constitutive');proot=root/('c'+str(index)+'-public')
  view=Local(dict(profile=full,build=build,inputs=inputs,native=nroot,constitutive=croot,public=proot))
  target=work/('c'+str(index));value=positive(view,'profile','build','inputs',target,executable_suffix='.exe')
  project=load(target/'inputs',original_output=True,soil_table_policy=row['explicit_soil_policy'],water_polish_policy=row['explicit_water_policy'])
  value['native_input_controls']=native(view,'native',project,target/'profile/trajectory/accepted-column-1-day-34.zip');value['native_constitutive_controls']=constitutive(view,'constitutive',value['actual_BUILD_sha256'],target/'profile/trajectory/accepted-column-1-day-34.zip')
  public=json.loads(view.get('public/RESULT.json'));assert public['status']=='PUBLIC_COEFFICIENT56_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS' and public['actual_BUILD_sha256']==value['actual_BUILD_sha256'] and public['actual_full35_result_sha256']==value['profile_result_sha256']
  checkpoint=view.get('public/recovered/'+public['actual_public_checkpoint'].replace('\\','/').rsplit('/',1)[1])
  with zipfile.ZipFile(io.BytesIO(checkpoint)) as accepted,zipfile.ZipFile(target/'profile/trajectory/accepted-column-1-day-9.zip') as reference:
   for filename in ['result.end','macro.bin']:assert accepted.read(filename)==reference.read(filename)
  assert (public['public_endpoints'],public['one_day_physical_trials'],public['accepted_public_days'])==(8,4,2)
  value.update(name=name,actual_build=str(build),actual_profile=str(full),original_native_control_root=str(nroot),public_complete_native_endpoint_exact=True,existing_original_full35_retained_without_reexecution=row['first_full35_retained_without_reexecution']);output['positive_contexts'].append(value);print('CDE56_INDEPENDENT_WINDOWS_CONTEXT_PASS',opt,name,flush=True)
 assert (root/'RESULT.json').read_bytes()==raw
 output.update(status='SIX_ORIGINAL_WINDOWS_CDE56_FULL35_DECIMAL_NATIVE_CONSTITUTIVE_COLD_INPUT_REFUSALS_PUBLIC_ENDPOINTS_AND_USER_OUTPUT_INDEPENDENTLY_PASS',positive_primary_days=210,exact_native_user_output_cold_windows=18,compiled_input_or_malformed_refusals=102,compiled_constitutive_refusals=6,genuine_compiled_input_controls=12,genuine_constitutive_controls=12,valid_other_native_dynamic_states=6,public_structural_early_refusals=96,public_endpoints=48)
 return output


def observe_archive(archive,input_archive,opt,work):
 campaign='c56w'+opt[1]+'v2'
 raw=archive.get(campaign+'/RESULT.json');q=json.loads(raw);assert q['status']=='WINDOWS_SIX_CDE56_FULL35_NATIVE_LAWS_COLD_INPUT_CONSTITUTIVE_REFUSALS_AND_PUBLIC_PASS_NOT_ADMITTED' and len(q['contexts'])==6 and q['optimization']==opt
 output=dict(status='RUNNING_INDEPENDENT_WINDOWS56_ACTUAL_RAW_SCIENCE',actual_original_campaign_source=q['actual_observer'],actual_current_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),optimization=opt,actual_campaign_result_sha256=H(raw),positive_contexts=[],compiler_executions=0,model_executions=0,source_or_BUILD_rebound=False,canonical_admission=False)
 work.mkdir()
 class Local:
  def __init__(self,roots):
   self.files={virtual+'/'+name[len(prefix)+1:]:(source,name) for virtual,(source,prefix) in roots.items() for name in source.names if name.startswith(prefix+'/')};self.names=self.files
  def get(self,name):
   source,path=self.files[name];return source.get(path)
 def retained_path(path,build=False):
  value=str(path).replace('\\','/');original='C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600/'
  prefix=original if build else original+'evidence/'
  assert value.startswith(prefix),'Unknown original archive source identity: '+value
  return ('work/' if build else '')+value[len(prefix):]
 for index,row in enumerate(q['contexts']):
  name=row['name'];full=Path(row['profile']);build=Path(row['build'])
  nroot=retained_path(row['native_retained_original_path']) if 'native_retained_original_path' in row else campaign+'/c'+str(index)+'-native'
  view=Local(dict(profile=(archive,retained_path(row['profile'])),build=(archive,retained_path(row['build'],True)),inputs=(input_archive,'coefficient56-inputs-v2/'+name),native=(archive,nroot),constitutive=(archive,campaign+'/c'+str(index)+'-constitutive'),public=(archive,campaign+'/c'+str(index)+'-public')))

  target=work/('c'+str(index));value=positive(view,'profile','build','inputs',target,executable_suffix='.exe')
  project=load(target/'inputs',original_output=True,soil_table_policy=row['explicit_soil_policy'],water_polish_policy=row['explicit_water_policy'])
  value['native_input_controls']=native(view,'native',project,target/'profile/trajectory/accepted-column-1-day-34.zip');value['native_constitutive_controls']=constitutive(view,'constitutive',value['actual_BUILD_sha256'],target/'profile/trajectory/accepted-column-1-day-34.zip')
  public=json.loads(view.get('public/RESULT.json'));assert public['status']=='PUBLIC_COEFFICIENT56_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS' and public['actual_BUILD_sha256']==value['actual_BUILD_sha256'] and public['actual_full35_result_sha256']==value['profile_result_sha256']
  checkpoint=view.get('public/recovered/'+public['actual_public_checkpoint'].replace('\\','/').rsplit('/',1)[1])
  with zipfile.ZipFile(io.BytesIO(checkpoint)) as accepted,zipfile.ZipFile(target/'profile/trajectory/accepted-column-1-day-9.zip') as reference:
   for filename in ['result.end','macro.bin']:assert accepted.read(filename)==reference.read(filename)
  assert (public['public_endpoints'],public['one_day_physical_trials'],public['accepted_public_days'])==(8,4,2)
  value.update(name=name,actual_build=str(build),actual_profile=str(full),original_native_control_root=str(nroot),public_complete_native_endpoint_exact=True,existing_original_full35_retained_without_reexecution=row['first_full35_retained_without_reexecution']);output['positive_contexts'].append(value);print('CDE56_INDEPENDENT_WINDOWS_CONTEXT_PASS',opt,name,flush=True)
 assert archive.get(campaign+'/RESULT.json')==raw
 output.update(status='SIX_ORIGINAL_WINDOWS_CDE56_FULL35_DECIMAL_NATIVE_CONSTITUTIVE_COLD_INPUT_REFUSALS_PUBLIC_ENDPOINTS_AND_USER_OUTPUT_INDEPENDENTLY_PASS',positive_primary_days=210,exact_native_user_output_cold_windows=18,compiled_input_or_malformed_refusals=102,compiled_constitutive_refusals=6,genuine_compiled_input_controls=12,genuine_constitutive_controls=12,valid_other_native_dynamic_states=6,public_structural_early_refusals=96,public_endpoints=48)
 return output


if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert a.work.is_dir() and not list(a.work.iterdir());q=observe(a.root,a.optimization,a.work/'observed');a.output.write_bytes(json.dumps(q,indent=2).encode()+b'\n');print(q['status'],flush=True)
