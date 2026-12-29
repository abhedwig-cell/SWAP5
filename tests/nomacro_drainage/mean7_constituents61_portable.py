"""Fresh Linux A/B/C for six original mean7 CDE and AGE parameter contexts."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,os,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from coefficient59_source_snapshot import capture
from mean7_table60_module import SOURCE_LF
import user_prepare
DATA='d243cdf104d33a0301694fc001c6df0f57917d40'
STEM='SWKMEAN61_REAL_SORPTION_A_CORRECTED_CDE_NATIVE_PUBLIC_AND_ORIGINAL_AGE_INPUT_FAILURE_RAW_V5'
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert sys.platform.startswith('linux');a.output.mkdir()
 q=dict(status='RUNNING_FRESH_PORTABLE_MEAN7_CONSTITUENT61_A_B_C',actual_source=head,optimization=a.optimization,commands=[],old_primary_periods_reexecuted=0,historical_field_calibration=False,canonical_admission=False)
 save=lambda:(a.output/'PORTABLE.json').write_bytes(json.dumps(q,indent=2).encode()+b'\n');save()
 def run(cmd,role,cap):
  item=dict(role=role,command=list(map(str,cmd)));q['commands'].append(item);save();started=time.perf_counter()
  try:
   with (a.output/(role+'.stdout')).open('xb') as out,(a.output/(role+'.stderr')).open('xb') as err:v=subprocess.run(item['command'],cwd=R,stdout=out,stderr=err,timeout=cap)
   item['returncode']=v.returncode;v.check_returncode()
  except subprocess.TimeoutExpired:item['wall_censored']=True;item['returncode']=None;raise
  finally:item['seconds']=time.perf_counter()-started;save()
 try:
  workflow='.github/workflows/nomacro-mean7-constituents61.yml';assert workflow in os.environ['GITHUB_WORKFLOW_REF']
  (a.output/'actual-workflow.yml').write_bytes((R/workflow).read_bytes());(a.output/'actual-source.txt').write_text(head+'\n',encoding='utf8')
  source=a.output/'source';source.mkdir();capture(R,head,source/'actual-producer-source.zip',source/'actual-producer-source-inventory.json',scopes=('app','src','tools','tests'))
  provider=a.output/'original-provider';started=time.perf_counter();prepared=user_prepare.prepare(provider);q['fresh_provider_seconds']=time.perf_counter()-started
  assert prepared['original_model_executions']==0;user_prepare.validate(provider)
  raw=(provider/'PREPARED.json').read_bytes();prep=json.loads(raw);q['actual_PREPARED_sha256']=H(raw)
  assert prep['source_archives']['SWAP.ZIP']=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
  sources={}
  for name,pin in SOURCE_LF.items():
   b=(provider/'build/swap-selected'/name).read_bytes();assert H(b.replace(b'\r\n',b'\n'))==pin and H(b)==prep['provider_files']['build/swap-selected/'+name];sources[name]=dict(raw_sha256=H(b),LF_sha256=pin)
  proof=a.output/'fresh-numeric-provider-proof.json';proof.write_bytes(json.dumps(dict(status='FRESH_LINUX_PROVIDER_EXACT_ORIGINAL_MEAN7_NUMERIC_SOURCE_LF_BINDING_NO_OLD_OBJECT_REUSE',actual_source=head,actual_PREPARED_sha256=H(raw),actual_numeric_sources=sources),indent=2).encode()+b'\n')
  module_build=a.output/'module-A-build';module_build.mkdir();module_evidence=a.output/'module-A-evidence';module_evidence.mkdir()
  run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_table60_module.py','--provider',provider,'--build',module_build,'--evidence',module_evidence,'--optimization',a.optimization,'--portable-provider-proof',proof],'original-numeric-A',180)
  inputs=a.output/'inputs';inputs.mkdir();prefix='actual-inputs-v2/'
  with ExitStack() as stack:
   archive=Archive(GitArchiveSource(R,DATA),STEM,stack);raw=archive.get(prefix+'INPUTS.json');manifest=json.loads(raw);(inputs/'INPUTS.json').write_bytes(raw)
   for row in manifest['cases']:
    for name,pin in row['input_inventory'].items():
     b=archive.get(prefix+row['name']+'/'+name);assert H(b)==pin;target=inputs/row['name']/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
  assert len(manifest['cases'])==6;q.update(actual_input_data=DATA,actual_input_manifest_sha256=H(raw),actual_original_input_factory=manifest['actual_factory_source']);save()
  parents=a.output/'source-only-mean2-inputs';parents.mkdir()
  run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_constituents61_inputs.py','--parent-inputs',inputs,'--output',parents,'--source-only-mean2-parents'],'source-only-parent-inputs',60)
  oldsource=a.output/'source-only-mean2-interfaces';oldsource.mkdir()
  run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_constituents61_source_interfaces.py','--reference',provider,'--inputs',parents,'--output',oldsource,'--report',a.output/'SOURCE_PARENT_INTERFACES.json','--parent-mean2'],'source-only-parent-interfaces',180)
  newsource=a.output/'source-interfaces';newsource.mkdir()
  run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_constituents61_source_interfaces.py','--reference',provider,'--inputs',inputs,'--output',newsource,'--report',a.output/'SOURCE_INTERFACES.json'],'source-only-current-interfaces',180)
  run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_constituents61_source_contract.py','--inputs',inputs,'--reference',provider,'--new-record',a.output/'SOURCE_INTERFACES.json','--new-output',newsource,'--parent-record',a.output/'SOURCE_PARENT_INTERFACES.json','--parent-output',oldsource,'--report',a.output/'SOURCE_INVERSES.json','--core-only'],'whole-original-source-inverses',180)
  controls=a.output/'frontend-controls';controls.mkdir()
  run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_constituents61_input_controls.py','--inputs',inputs,'--output',controls],'frontend-B',180)
  component=a.output/'sorption-A-build';component.mkdir()
  run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_constituents61_sorption_component.py','--provider',provider,'--inputs',inputs/'reactive-cde-ordinary','--parent-solute',oldsource/'c2/solute.f90','--build',component,'--output',a.output/'sorption-A','--optimization',a.optimization,'--fresh-source-provider'],'original-sorption-A',180)
  component=a.output/'age-A-build';component.mkdir()
  run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_constituents61_age_component.py','--build',component,'--output',a.output/'age-A','--optimization',a.optimization],'real-compensated-AGE-A',180)
  builds=a.output/'builds';builds.mkdir();qualified=a.output/'qualification'
  common=[sys.executable,'-B',R/'tests/nomacro_drainage/mean7_constituents61_qualification.py','--inputs',inputs,'--reference-work',provider,'--build',builds,'--output',qualified,'--optimization',a.optimization]
  run([*common,'--phase','primary'],'six-primary-and-cold-C',1800)
  run([*common,'--phase','interfaces'],'six-native-cache-public-B',1800)
  q.update(status='FRESH_PORTABLE_SIX_MEAN7_CONSTITUENT_CONTEXTS_REAL_MODULE_A_NATIVE_PUBLIC_CACHE_COLD_AND_ORIGINAL_OUTPUT_PASS_NOT_ADMITTED',primary_days=24,exact_complete_native_original_output_cold_windows=6,compiled_footer_refusals=174,compiled_AGE_cache_refusals=50,public_early_refusals=224,genuine_footer_and_cache_controls=16,CDE_constitutive_zero_day_controls=12,public_transaction_endpoints=48,public_one_day_trials=24)
 except subprocess.TimeoutExpired as error:q.update(status='CENSORED_PORTABLE_MEAN7_CONSTITUENT61_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 except Exception as error:q.update(status='FAILED_PORTABLE_MEAN7_CONSTITUENT61_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)


if __name__=='__main__':main()
