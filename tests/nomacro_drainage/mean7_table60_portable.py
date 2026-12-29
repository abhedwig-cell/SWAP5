"""Fresh Linux original numeric/source/native/current mean7 qualification."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,os,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from coefficient59_source_snapshot import capture
from mean7_table60_module import SOURCE_LF
import user_prepare
DATA='524d90ae789880327fafe9a2b60c55fd90ce13bc'
STEM='SWKMEAN60_ORIGINAL_INPUTS_SOURCE_CONTROLS_AND_PRE_READY_FAILURES_RAW_V3'
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert sys.platform.startswith('linux');a.output.mkdir();q=dict(status='RUNNING_FRESH_PORTABLE_MEAN7_TWO_CONTEXT_QUALIFICATION',actual_source=head,optimization=a.optimization,commands=[],old_primary_periods_reexecuted=0,historical_field_calibration=False,canonical_admission=False)
 save=lambda:(a.output/'PORTABLE.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
 def run(cmd,role,cap):
  item=dict(role=role,command=list(map(str,cmd)));q['commands'].append(item);save();started=time.perf_counter()
  try:
   with (a.output/(role+'.stdout')).open('xb') as out,(a.output/(role+'.stderr')).open('xb') as err:v=subprocess.run(item['command'],cwd=R,stdout=out,stderr=err,timeout=cap)
   item['returncode']=v.returncode;v.check_returncode()
  except subprocess.TimeoutExpired:item['wall_censored']=True;item['returncode']=None;raise
  finally:item['seconds']=time.perf_counter()-started;save()
 save()
 try:
  workflow='.github/workflows/nomacro-mean7-table60.yml';assert workflow in os.environ['GITHUB_WORKFLOW_REF'];(a.output/'actual-workflow.yml').write_bytes((R/workflow).read_bytes());(a.output/'actual-source.txt').write_text(head+'\n',encoding='utf8')
  source=a.output/'source';source.mkdir();capture(R,head,source/'actual-producer-source.zip',source/'actual-producer-source-inventory.json',scopes=('app','src','tools','tests'))
  provider=a.output/'original-provider';started=time.perf_counter();prepared=user_prepare.prepare(provider);q['fresh_provider_seconds']=time.perf_counter()-started;assert prepared['original_model_executions']==0;user_prepare.validate(provider)
  raw=(provider/'PREPARED.json').read_bytes();q['actual_PREPARED_sha256']=H(raw);prep=json.loads(raw);assert prep['source_archives']['SWAP.ZIP']=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
  sources={}
  for name,pin in SOURCE_LF.items():
   b=(provider/'build/swap-selected'/name).read_bytes();assert H(b.replace(b'\r\n',b'\n'))==pin and H(b)==prep['provider_files']['build/swap-selected/'+name];sources[name]=dict(raw_sha256=H(b),LF_sha256=pin)
  proof=a.output/'fresh-numeric-provider-proof.json';proof.write_text(json.dumps(dict(status='FRESH_LINUX_PROVIDER_EXACT_ORIGINAL_MEAN7_NUMERIC_SOURCE_LF_BINDING_NO_OLD_OBJECT_REUSE',actual_source=head,actual_PREPARED_sha256=H(raw),actual_numeric_sources=sources),indent=2)+'\n',encoding='utf8')
  module_build=a.output/'module-A-build';module_build.mkdir();module_evidence=a.output/'module-A-evidence';module_evidence.mkdir()
  run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_table60_module.py','--provider',provider,'--build',module_build,'--evidence',module_evidence,'--optimization',a.optimization,'--portable-provider-proof',proof],'original-numeric-A',180)
  inputs=a.output/'inputs';inputs.mkdir();prefix='original-mean7-table60-inputs-v3/'
  with ExitStack() as stack:
   archive=Archive(GitArchiveSource(R,DATA),STEM,stack);raw=archive.get(prefix+'INPUTS.json');manifest=json.loads(raw);(inputs/'INPUTS.json').write_bytes(raw)
   for row in manifest['cases']:
    for name,pin in row['input_inventory'].items():
     b=archive.get(prefix+row['name']+'/'+name);assert H(b)==pin;path=inputs/row['name']/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b)
  assert len(manifest['cases'])==3;q['actual_original_input_factory']=manifest['actual_factory_source'];q['actual_original_input_data']=DATA;q['actual_input_manifest_sha256']=H(raw);save()
  source_work=a.output/'source-interfaces';source_work.mkdir()
  run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_table60_source_interfaces.py','--reference',provider,'--inputs',inputs,'--output',source_work,'--report',a.output/'SOURCE_INTERFACES.json'],'source-only-B',180)
  controls=a.output/'frontend-controls';controls.mkdir()
  run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_table60_input_controls.py','--inputs',inputs,'--output',controls],'frontend-B',180)
  builds=a.output/'builds';builds.mkdir()
  run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_table60_qualification.py','--inputs',inputs,'--reference-work',provider,'--build',builds,'--output',a.output/'qualification','--optimization',a.optimization],'native-public-C',3300)
  q['status']='FRESH_PORTABLE_MEAN7_REAL_NUMERIC_A_SOURCE_INPUT_NATIVE_PUBLIC_AND_COLD_TWO_CONTEXTS_PASS_NOT_ADMITTED'
 except subprocess.TimeoutExpired as error:q.update(status='CENSORED_PORTABLE_MEAN7_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 except Exception as error:q.update(status='FAILED_PORTABLE_MEAN7_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],flush=True)


if __name__=='__main__':main()
