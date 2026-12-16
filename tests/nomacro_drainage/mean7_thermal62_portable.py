"""Fresh provider-bound Linux thermal mean7 A/B/C, no old noheat campaign replay."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,os,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from coefficient59_source_snapshot import capture
from mean7_table60_module import SOURCE_LF
import user_prepare
DATA='27b8ed1ed6385e5e2f80876860f936a4cd1c08c2'
STEM='SWKMEAN62_ORIGINAL_LABELLED_THERMAL_INPUTS_SOURCE_REFUSALS_AND_SOURCE_INTERFACES_RAW_V1'
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert sys.platform.startswith('linux') and not a.output.exists();a.output.mkdir();q=dict(status='RUNNING_CURRENT_ORIGINAL_THERMAL_MEAN7_PORTABLE_A_B_C',actual_source=head,optimization=a.optimization,commands=[],old_noheat_campaigns_reexecuted=0,historical_field_calibration=False,canonical_admission=False);save=lambda:(a.output/'PORTABLE.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 def run(cmd,role,cap):
  row=dict(role=role,command=list(map(str,cmd)));q['commands'].append(row);save();started=time.perf_counter()
  try:
   with (a.output/(role+'.stdout')).open('xb') as stdout,(a.output/(role+'.stderr')).open('xb') as stderr:v=subprocess.run(row['command'],cwd=R,stdout=stdout,stderr=stderr,timeout=cap)
   row['returncode']=v.returncode;v.check_returncode()
  except subprocess.TimeoutExpired:row.update(returncode=None,wall_censored=True);raise
  finally:row['seconds']=time.perf_counter()-started;save()
 try:
  workflow='.github/workflows/nomacro-mean7-thermal62.yml';assert workflow in os.environ['GITHUB_WORKFLOW_REF'];(a.output/'actual-workflow.yml').write_bytes((R/workflow).read_bytes());(a.output/'actual-source.txt').write_text(head+'\n',encoding='utf8');source=a.output/'source';source.mkdir();capture(R,head,source/'actual-producer-source.zip',source/'actual-producer-source-inventory.json',scopes=('app','src','tools','tests'))
  provider=a.output/'original-provider';prepared=user_prepare.prepare(provider);assert prepared['original_model_executions']==0;user_prepare.validate(provider);prep_raw=(provider/'PREPARED.json').read_bytes();prep=json.loads(prep_raw);assert prep['source_archives']['SWAP.ZIP']=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151';q['actual_PREPARED_sha256']=H(prep_raw)
  sources={}
  for n,pin in SOURCE_LF.items():
   raw=(provider/'build/swap-selected'/n).read_bytes();assert H(raw.replace(b'\r\n',b'\n'))==pin and H(raw)==prep['provider_files']['build/swap-selected/'+n];sources[n]=dict(raw_sha256=H(raw),LF_sha256=pin)
  proof=a.output/'fresh-numeric-provider-proof.json';proof.write_text(json.dumps(dict(status='FRESH_LINUX_PROVIDER_EXACT_ORIGINAL_MEAN7_NUMERIC_SOURCE_LF_BINDING_NO_OLD_OBJECT_REUSE',actual_source=head,actual_PREPARED_sha256=H(prep_raw),actual_numeric_sources=sources),indent=2)+'\n',encoding='utf8');module=a.output/'numeric-A-build';module.mkdir();numeric=a.output/'numeric-A';numeric.mkdir()
  run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_table60_module.py','--provider',provider,'--build',module,'--evidence',numeric,'--optimization',a.optimization,'--portable-provider-proof',proof],'original-lookup-numeric-A',180)
  inputs=a.output/'inputs';inputs.mkdir()
  with ExitStack() as stack:
   archive=Archive(GitArchiveSource(R,DATA),STEM,stack);raw=archive.get('actual-inputs/INPUTS.json');manifest=json.loads(raw);(inputs/'INPUTS.json').write_bytes(raw)
   for item in manifest['cases']:
    for n,pin in item['input_inventory'].items():
     body=archive.get('actual-inputs/'+item['name']+'/'+n);assert H(body)==pin;target=inputs/item['name']/n;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body)
  assert len(manifest['cases'])==16;q.update(actual_input_data=DATA,actual_input_manifest_sha256=H(raw));save();emission=a.output/'source-only-interfaces';emission.mkdir()
  run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_thermal62_source_interfaces.py','--inputs',inputs,'--reference',provider,'--output',emission,'--report',a.output/'SOURCE_INTERFACES.json'],'sixteen-current-source-interfaces',240)
  builds=a.output/'builds';builds.mkdir();profiles=a.output/'profiles';profiles.mkdir();native=a.output/'native-temperature';native.mkdir();probe_builds=a.output/'native-temperature-builds';probe_builds.mkdir();context=[]
  public_cases={'water-ordinary-numerical','reactive-cde-ordinary-analytical','reactive-cde-log81-numerical','age-ordinary-numerical'}
  for item in manifest['cases']:
   name=item['name'];build=builds/name;build.mkdir();profile=profiles/name;run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_thermal62_feedback.py','--inputs',inputs/name,'--reference-work',provider,'--build',build,'--output',profile,'--optimization',a.optimization],name+'-new-primary-and-own-cold',600)
   work=probe_builds/name;work.mkdir();run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_thermal62_native_temperature_probe.py','--inputs',inputs/name,'--reference-work',provider,'--build',build/'bundle','--profile',profile,'--work',work,'--output',native/name],name+'-zero-day-native-temperature',180)
   run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_thermal62_native_temperature_controls.py','--inputs',inputs/name,'--reference-work',provider,'--build',build/'bundle','--profile',profile,'--probe',native/name,'--probe-build',work,'--output',a.output/(name+'-temperature-native-controls')],name+'-temperature-native-B',180)
   if name=='reactive-cde-ordinary-numerical':
    work=a.output/'decay-component-build';work.mkdir();run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_thermal62_decay_component.py','--build',build/'bundle','--work',work,'--output',a.output/'decay-component-A','--optimization',a.optimization],'original-thermal-decay-component-A',180)
   if name in public_cases:run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_thermal62_public_transactions.py','--inputs',inputs/name,'--build',build/'bundle','--reference-work',provider,'--profile',profile,'--output',a.output/(name+'-public-B'),'--day','2'],name+'-public-interface-B',600)
   context.append(dict(name=name,profile=str(profile),native_temperature=str(native/name),source=head));q['contexts']=context;save()
  q.update(status='SIXTEEN_FRESH_CURRENT_LINUX_THERMAL_MEAN7_PRIMARY_NATIVE_COLD_TEMPERATURE_GUARD_AND_SELECTED_PUBLIC_INTERFACES_PASS_NOT_ADMITTED',primary_contexts=16,primary_days=64,full_native_and_original_output_cold_windows=16,zero_day_native_temperature_initializations=48,private_numeric_nonfinite_temperature_refusals=8,analytic_derived_cache_controls=8,original_decay_component_A_cases=600,selected_public_contexts=4,public_one_day_trials_separate=16,public_endpoints=32,heat_energy_PDE_equivalence_claimed=False)
 except Exception as error:q.update(status='FAILED_OR_CENSORED_PORTABLE_THERMAL_MEAN7_ACTUAL_ROLES_RETAINED_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)
if __name__=='__main__':main()
