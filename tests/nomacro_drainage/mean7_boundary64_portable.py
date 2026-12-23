"""Fresh actual Ubuntu provider and selected boundary64 C; preserve all failure roles."""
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
 selection=json.loads((R/'integration/f-ci/nomacro-complete01/SWKMEAN64_BROAD_C_RUNTIME_SELECTION_V1.json').read_bytes());assert selection['execute_C'] is True
 q=dict(status='RUNNING_FRESH_PORTABLE_BOUNDARY64_SELECTED_A_B_C',actual_source=head,optimization=a.optimization,commands=[],old_primary_periods_reexecuted=0,historical_field_calibration=False,canonical_admission=False)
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
  workflow='.github/workflows/nomacro-mean7-boundary64.yml';assert workflow in os.environ['GITHUB_WORKFLOW_REF']
  (a.output/'actual-workflow.yml').write_bytes((R/workflow).read_bytes());(a.output/'actual-source.txt').write_text(head+'\n')
  source=a.output/'source';source.mkdir();capture(R,head,source/'actual-producer-source.zip',source/'actual-producer-source-inventory.json',scopes=('app','src','tools','tests'))
  provider=a.output/'original-provider';prepared=user_prepare.prepare(provider);assert prepared['original_model_executions']==0;user_prepare.validate(provider)
  raw=(provider/'PREPARED.json').read_bytes();prep=json.loads(raw);q['actual_PREPARED_sha256']=H(raw);pins={}
  for name,pin in SOURCE_LF.items():
   body=(provider/'build/swap-selected'/name).read_bytes();assert H(body.replace(b'\r\n',b'\n'))==pin and H(body)==prep['provider_files']['build/swap-selected/'+name];pins[name]=dict(raw_sha256=H(body),LF_sha256=pin)
  proof=a.output/'fresh-numeric-provider-proof.json';proof.write_text(json.dumps(dict(status='FRESH_LINUX_PROVIDER_EXACT_ORIGINAL_MEAN7_NUMERIC_SOURCE_LF_BINDING_NO_OLD_OBJECT_REUSE',actual_source=head,actual_PREPARED_sha256=q['actual_PREPARED_sha256'],actual_numeric_sources=pins),indent=2)+'\n')
  work=a.output/'numeric-A-build';work.mkdir();evidence=a.output/'numeric-A';evidence.mkdir()
  run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_table60_module.py','--provider',provider,'--build',work,'--evidence',evidence,'--optimization',a.optimization,'--portable-provider-proof',proof],'fresh-actual-original-lookup-object-A',180)
  inputs=a.output/'inputs';inputs.mkdir();record=selection['raw_B']
  with ExitStack() as stack:
   archive=Archive(GitArchiveSource(R,record['data']),record['stem'],stack)
   assert archive.record['sha256']==record['sha256']
   raw=archive.get('actual-corrected-inputs-v2/INPUTS.json');manifest=json.loads(raw);assert H(raw)==selection['input_manifest_sha256'] and len(manifest['cases'])==40
   (inputs/'INPUTS.json').write_bytes(raw)
   for item in manifest['cases']:
    for name,pin in item['input_inventory'].items():
     body=archive.get('actual-corrected-inputs-v2/'+item['name']+'/'+name);assert H(body)==pin;target=inputs/item['name']/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body)
  builds=a.output/'builds';builds.mkdir();save()
  run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_boundary64_campaign.py','--inputs',inputs,'--reference-work',provider,'--build-root',builds,'--output',a.output/'campaign','--optimization',a.optimization],'forty-selected-boundary-constituent-cold-native-contexts',6500)
  campaign=json.loads((a.output/'campaign/CAMPAIGN.json').read_bytes());assert campaign['new_primary_days']==160 and campaign['inherited_primary_days']==0
  q.update(status='FORTY_UBUNTU_BOUNDARY64_CONTEXTS_REAL_NATIVE_POINT_LAWS_AND_COLD_PASS_NOT_ADMITTED',new_primary_days=160,new_own_cold_windows=40,heat_energy_PDE_equivalence='NOT_QUALIFIED')
 except Exception as error:q.update(status='FAILED_OR_CENSORED_PORTABLE_BOUNDARY64_ACTUAL_ROLES_RETAINED_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)


if __name__=='__main__':main()
