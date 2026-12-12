"""Provider-bound Ubuntu crop63; explicit exact original-prefix reuse when selected."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,os,struct,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from coefficient59_source_snapshot import capture
from mean7_table60_module import SOURCE_LF
import user_prepare
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='ddd99e760228a509ee29abe1379d6508225555e3'
STEM='SWKMEAN63_ORIGINAL_INPUTS_SOURCE_REFUSALS_AND_FIRST_ACTIVE_CROP_ROOT_NATIVE_PUBLIC_PROTOTYPES_RAW_V1'
DELTA='5e8e478e615690641415e056889f77bde56a2c3a'
DELTA_STEM='SWKMEAN63_ORIGINAL_STRESS_INACTIVE_COUNTEREXAMPLE_AND_LABELLED_DRY_INPUT_DELTA_RAW_V3'
RESUME_DATA='f8b06e42a30a82b5d0f98a4b23319d7dd85897df'


def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--resume-output',type=Path);a=p.parse_args()
 assert sys.platform.startswith('linux') and not a.output.exists();a.output.mkdir()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 q=dict(status='RUNNING_FRESH_PORTABLE_CROP63_SELECTED_A_B_C',actual_source=head,optimization=a.optimization,commands=[],old_primary_periods_reexecuted=0,historical_field_calibration=False,canonical_admission=False)
 save=lambda:(a.output/'PORTABLE.json').write_text(json.dumps(q,indent=2)+'\n')
 save()
 def run(cmd,role,cap):
  tick=time.perf_counter();item=dict(role=role,command=list(map(str,cmd)));q['commands'].append(item);save()
  try:
   with (a.output/(role+'.stdout')).open('xb') as out,(a.output/(role+'.stderr')).open('xb') as err:
    result=subprocess.run(item['command'],cwd=R,stdout=out,stderr=err,timeout=cap)
   item['returncode']=result.returncode;result.check_returncode()
  except subprocess.TimeoutExpired:item.update(returncode=None,wall_censored=True);raise
  finally:item['seconds']=time.perf_counter()-tick;save()
 try:
  workflow='.github/workflows/nomacro-mean7-crop63.yml';assert workflow in os.environ['GITHUB_WORKFLOW_REF']
  (a.output/'actual-workflow.yml').write_bytes((R/workflow).read_bytes());(a.output/'actual-source.txt').write_text(head+'\n')
  source=a.output/'source';source.mkdir();capture(R,head,source/'actual-producer-source.zip',source/'actual-producer-source-inventory.json',scopes=('app','src','tools','tests'))
  original=None
  if a.resume_output:
   custody=json.loads((GitArchiveSource(R,RESUME_DATA)/('SWKMEAN63_UBUNTU_'+a.optimization+'_ORIGINAL_HTTP_CUSTODY_V1.json')).read_bytes())
   assert custody['actual_source']=='4ef62f267b2b37be99aa9403f7cb84342202d55e' and custody['run_id']==47503882645
   for name,pin in custody['members'].items():
    target=a.resume_output/name
    assert target.resolve().is_relative_to(a.resume_output.resolve()) and not target.is_symlink() and target.is_file()
    assert target.stat().st_size==pin['bytes'] and H(target.read_bytes())==pin['sha256']
    # Artifact transport keeps bytes but does not keep executable permission.
    # Restore execution only for actual retained ELF executable/shared images.
    with target.open('rb') as f:header=f.read(18)
    if header[:4]==b'\x7fELF' and len(header)==18 and struct.unpack_from('<H',header,16)[0] in (2,3):target.chmod(target.stat().st_mode|0o100)
   original=json.loads((a.resume_output/'PORTABLE.json').read_bytes())
   assert original['actual_source']==custody['actual_source'] and original['optimization']==a.optimization
   assert not subprocess.check_output(['git','diff','--name-only',original['actual_source'],head,'--','app','src','tools','reference'],cwd=R)
   provider=a.resume_output/'original-provider'
   assert str(provider) in original['commands'][-1]['command']
   q['explicit_original_prefix']=dict(data=RESUME_DATA,run=47503882645,original_source=original['actual_source'],artifact_id=custody['original_artifact_id'],original_HTTP_zip_sha256=custody['sha256'],all_original_member_hashes_exact=True,original_BUILD_native_source_roles_unchanged=True)
  else:
   provider=a.output/'original-provider';prepared=user_prepare.prepare(provider);assert prepared['original_model_executions']==0
  user_prepare.validate(provider)
  raw=(provider/'PREPARED.json').read_bytes();prep=json.loads(raw);q['actual_PREPARED_sha256']=H(raw)
  sources={}
  for name,pin in SOURCE_LF.items():
   raw=(provider/'build/swap-selected'/name).read_bytes();assert H(raw.replace(b'\r\n',b'\n'))==pin
   assert H(raw)==prep['provider_files']['build/swap-selected/'+name];sources[name]=dict(raw_sha256=H(raw),LF_sha256=pin)
  if original:
   assert q['actual_PREPARED_sha256']==original['actual_PREPARED_sha256']
   from mean7_crop63_numeric_prefix_science import observe as numeric_prefix
   class OriginalRead:
    def get(self,name):return (a.resume_output/name).read_bytes()
   inherited=numeric_prefix(OriginalRead(),original['actual_source'],a.optimization)
   q['exact_original_numeric_A_independent_read']=inherited
   (a.output/'original-numeric-A-independent-read.json').write_text(json.dumps(inherited,indent=2)+'\n')
  else:
   proof=a.output/'fresh-numeric-provider-proof.json';proof.write_text(json.dumps(dict(status='FRESH_LINUX_PROVIDER_EXACT_ORIGINAL_MEAN7_NUMERIC_SOURCE_LF_BINDING_NO_OLD_OBJECT_REUSE',actual_source=head,actual_PREPARED_sha256=q['actual_PREPARED_sha256'],actual_numeric_sources=sources),indent=2)+'\n')
   work=a.output/'numeric-A-build';work.mkdir();evidence=a.output/'numeric-A';evidence.mkdir()
   run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_table60_module.py','--provider',provider,'--build',work,'--evidence',evidence,'--optimization',a.optimization,'--portable-provider-proof',proof],'fresh-actual-lookup-object-A',180)
  inputs=a.output/'inputs';inputs.mkdir()
  with ExitStack() as stack:
   archive=Archive(GitArchiveSource(R,DATA),STEM,stack);raw=archive.get('actual-inputs/INPUTS.json');manifest=json.loads(raw)
   (inputs/'INPUTS.json').write_bytes(raw)
   for item in manifest['cases']:
    for name,pin in item['input_inventory'].items():
     body=archive.get('actual-inputs/'+item['name']+'/'+name);assert H(body)==pin
     target=inputs/item['name']/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body)
  with ExitStack() as stack:
   delta=Archive(GitArchiveSource(R,DELTA),DELTA_STEM,stack)
   raw=delta.get('revised-inputs/INPUTS.json');manifest=json.loads(raw)
   for item in manifest['cases']:
    if item['name'].endswith('-dry'):
     (inputs/item['name']/'swap.swp').write_bytes(delta.get('revised-inputs/'+item['name']+'/swap.swp'))
    assert all(H((inputs/item['name']/name).read_bytes())==pin for name,pin in item['input_inventory'].items())
   (inputs/'INPUTS.json').write_bytes(raw)
  assert len(manifest['cases'])==14;q['original_input_data']=DATA;q['explicit_dry_input_delta_data']=DELTA;q['actual_revised_input_manifest_sha256']=H(raw);save()
  builds=a.output/'builds';builds.mkdir()
  extra=['--resume-campaign',a.resume_output/'campaign'] if original else []
  run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_crop63_campaign.py','--inputs',inputs,'--reference-work',provider,'--build-root',builds,'--output',a.output/'campaign','--optimization',a.optimization,*extra],'fourteen-joint-crop-root-heat-constituent-contexts',4800)
  campaign=json.loads((a.output/'campaign/CAMPAIGN.json').read_bytes())
  q.update(status='FOURTEEN_UBUNTU_CROP63_CONTEXTS_EXPLICIT_ORIGINAL_PREFIX_REUSE_NATIVE_POINT_LAWS_STRESS_COLD_PUBLIC_PASS_NOT_ADMITTED',new_primary_days=campaign['new_primary_days'],inherited_primary_days=campaign['inherited_primary_days'],new_own_cold_windows=campaign['new_own_cold_windows'],new_public_one_day_trials_separate=campaign['public_one_day_trials_separate'],whole_heat_energy_PDE_equivalence='NOT_QUALIFIED',whole_oxygen_physics='NOT_QUALIFIED')
 except Exception as error:q.update(status='FAILED_OR_CENSORED_PORTABLE_CROP63_ACTUAL_ROLES_RETAINED_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)


if __name__=='__main__':main()
