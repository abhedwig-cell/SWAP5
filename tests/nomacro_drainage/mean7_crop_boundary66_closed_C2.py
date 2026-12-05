"""Read immutable original partial C2 roles; restore only one unfinished case.

Original reports, paths, SOURCE and BUILD bytes are never edited. Physical
restoration locations are separate from the original evidence locators.
"""
from pathlib import Path, PurePosixPath
from contextlib import ExitStack
import hashlib,json,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
H=lambda b:hashlib.sha256(b).hexdigest()

class Closed:
 def __init__(self,repository,record,stack):
  self.repository=repository;self.record=record
  self.a=Archive(GitArchiveSource(repository,record['data']),record['stem'],stack)
  assert self.a.record['sha256']==record['sha256']
  if record['platform']=='Windows':
   maps=json.loads(self.a.get('ACTUAL_ORIGINAL_C2_ROOTS_AND_MEMBER_SHA256_V1.json'))
   self.roots={v['actual_original_root'].replace('\\','/').rstrip('/'):k for k,v in maps.items()}
  else:
   portable=json.loads(self.a.get('PORTABLE.json'));command=next(v['command'] for v in portable['commands'] if v['role']=='one-hundred-twenty-selected-crop-boundary-constituent-cold-native-contexts')
   output=command[command.index('--output')+1];root=str(PurePosixPath(output).parent)
   assert output==root+'/campaign' and command[command.index('--build-root')+1]==root+'/builds' and command[command.index('--inputs')+1]==root+'/inputs'
   self.roots={root:''}
  self.campaign=json.loads(self.a.get(record['campaign_member']))
  assert self.campaign['actual_source']==record['actual_original_source'] and len(self.campaign['contexts'])==24
  assert not subprocess.check_output(['git','diff','--name-only',record['actual_original_source'],'HEAD','--','app','src','tools','reference'],cwd=repository)
  self.passed={}
  for row in self.campaign['contexts']:
   if row['role']=='INHERITED_GENUINE_WINDOWS_O0_TARGETED_B_WITHOUT_REPLAY':continue
   self.passed[row['name']]=self.checked(row)
  extra='first-replay-free-closed-plate-cold-native-recovery/RECOVERY.json'
  if extra in self.a.names:
   v=json.loads(self.a.get(extra));assert v['status']=='ORIGINAL_FOURDAY_PRIMARY_INHERITED_FIRST_EXACT_COLD_NATIVE_CROP_BOUNDARY_SCIENCE_PASS_NO_PRIMARY_REPLAY' and v['old_primary_days_reexecuted']==v['new_primary_days']==0
   row={k:v[k] for k in ('profile','build','native_witness','probe_build','independent_science','actual_BUILD_sha256')}
   row.update(name='conservative-cde-ordinary-plate8-analytical-simple',actual_model_producer=v['actual_original_model_producer'],role='FIRST_SEPARATE_REPLAY_FREE_CLOSED_PLATE_COLD_NATIVE_RECOVERY')
   self.passed[row['name']]=self.checked(row)
  last=self.campaign['commands'][-1];assert last['returncode']==1
  cmd=last['command'];self.failed_profile=cmd[cmd.index('--output')+1];self.failed_build=cmd[cmd.index('--build')+1]+'/bundle'
  self.failed_name=PurePosixPath(cmd[cmd.index('--inputs')+1].replace('\\','/')).name
  raw=self.get_absolute(self.failed_profile+'/RESULT.json');self.failed=json.loads(raw)
  assert self.failed['actual_source']==record['actual_original_source'] and self.failed['trajectory']['days']==4 and 'own_cold' not in self.failed
  assert self.failed['status']=='FAILED_NEW_CROP_BOUNDARY66_MEAN7_PRIMARY_OR_COLD_NOT_QUALIFIED' and self.failed['error']=='AssertionError()' and 'if water_export:assert any' in self.failed['traceback']
  assert H(self.get_absolute(self.failed_build+'/BUILD.json'))==self.failed['actual_BUILD_sha256']

 def relative(self,path):
  path=str(path).replace('\\','/').rstrip('/')
  for root,prefix in sorted(self.roots.items(),key=lambda v:-len(v[0])):
   if path==root:return prefix
   if path.startswith(root+'/'):return (prefix+'/'+path[len(root)+1:]).lstrip('/')
  raise AssertionError('No original retained root for '+path)

 def get_absolute(self,path):return self.a.get(self.relative(path))

 def checked(self,row):
  raw=self.get_absolute(row['profile']+'/RESULT.json');prior=json.loads(raw);br=self.get_absolute(row['build']+'/BUILD.json');meta=json.loads(br)
  nr=self.get_absolute(row['native_witness']+'/RESULT.json');native=json.loads(nr);sr=self.get_absolute(row['independent_science']);science=json.loads(sr)
  assert prior['actual_source']==row['actual_model_producer']==native['actual_model_producer']==science['actual_model_producer']
  assert prior['actual_BUILD_sha256']==row['actual_BUILD_sha256']==native['actual_BUILD_sha256']==science['actual_BUILD_sha256']==H(br)
  assert prior['status']=='NEW_CROP_BOUNDARY66_MEAN7_FOURDAY_DAILY_PREFIX_CONSTITUENT_FULL_NATIVE_COLD_AND_OUTPUT_PASS_ADDITIONAL_INTERFACE_SCIENCE_PENDING'
  assert native['status']=='REAL_ORIGINAL_RESTORED_CROP_BOUNDARY66_HYDRAULIC_MATRIX_WITNESS_PASS_ZERO_MODEL_DAYS'
  assert science['status'] in ('INDEPENDENT_COUPLED66_NATIVE_POINT_LAWS_COLD_PASS_WITH_STRESS_INACTIVE_COUNTEREXAMPLE','INDEPENDENT_COUPLED66_NATIVE_POINT_LAWS_COLD_PASS_WITH_MEASURED_ACTIVE_STRESS','INDEPENDENT_COUPLED66_NATIVE_POINT_LAWS_COLD_AND_PROSPECTIVELY_REQUIRED_STRESS_PASS')
  assert prior['days']==4 and meta['inputs']==prior['input_inventory'] and prior['own_cold'][0]['exact_complete_native']
  for key,body in [('original_profile_result_sha256',raw),('original_native_result_sha256',nr),('independent_science_result_sha256',sr)]:
   if key in row:assert row[key]==H(body)
  return dict(row,original_profile_result_sha256=H(raw),original_native_result_sha256=H(nr),independent_science_result_sha256=H(sr),original_input_inventory=prior['input_inventory'],original_context_role=row['role'],role='INHERITED_ACTUAL_ORIGINAL_C2_OR_SEPARATE_RECOVERY_NO_PRIMARY_REPLAY',actual_retained_archive=self.record,actual_original_campaign_sha256=H(self.a.get(self.record['campaign_member'])))

 def restore_failed(self,target):
  assert not target.exists();target.mkdir();mapping={}
  for label,original in [('profile',self.failed_profile),('bundle',self.failed_build)]:
   prefix=self.relative(original);destination=target/label;destination.mkdir();count=0
   for name in sorted(self.a.names):
    if name.startswith(prefix+'/'):
     body=self.a.get(name);path=destination/name[len(prefix)+1:];path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(body);count+=1
   assert count;mapping[label]=dict(actual_original_root=original,actual_original_archive_prefix=prefix,actual_materialization=str(destination),files=count)
  # ZIP byte restoration does not restore executable file permissions.
  # Restore only owner-execute on the two hash-bound original ELF programs.
  if self.record['platform']=='Ubuntu':
   meta=json.loads((target/'bundle/BUILD.json').read_bytes());permissions=[]
   for name,role in [('day_kernel','kernel'),('day_donor','donor')]:
    path=target/'bundle'/name;body=path.read_bytes();assert H(body)==meta['executable_sha256'][role] and body[:6]==b'\x7fELF\x02\x01'
    before=path.stat().st_mode&0o777;path.chmod(before|0o100);assert path.read_bytes()==body and path.stat().st_mode&0o100
    permissions.append(dict(program=name,sha256=H(body),original_restored_mode=oct(before),restored_mode=oct(path.stat().st_mode&0o777),only_owner_execute_bit_added=True,program_bytes_unchanged=True))
   mapping['ELF_execution_permission_restoration']=permissions
  (target/'ORIGINAL_CASE_RESTORE_V1.json').write_bytes(json.dumps(dict(actual_retained_archive=self.record,original_roots_and_physical_materializations=mapping,original_source_BUILD_and_reports_not_edited=True),indent=2).encode()+b'\n')
  return target/'profile',target/'bundle'
