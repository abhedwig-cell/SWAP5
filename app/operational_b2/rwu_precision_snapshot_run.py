"""Parent-invoked single Kalm IO replay. No scientific parameters are changed."""
import argparse,hashlib,json,os,subprocess,time
from pathlib import Path
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--build',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
 ap.add_argument('--timeout',type=int,default=600);a=ap.parse_args();assert 0<a.timeout<=600
 ready=a.build/'BUILD_READY.json';r=json.loads(ready.read_text());exe=Path(r['exe']);work=a.build.parent
 assert r['scope']=='NO_QUERY_RWU_INPUT_SNAPSHOT_ONLY_NO_MODEL_STARTED' and sha(exe)==r['exe_sha256']
 base=work/'operational-b2-warm-double-scalar-budget-O2'
 assert sha(base/'BUILD_OPERATIONAL.json')==r['base_build_sha256']
 for name,value in r['unchanged_objects'].items():assert sha(exe.parent/name)==value==sha(base/'gnu'/name)
 for name,value in r['changed_objects'].items():assert sha(exe.parent/name)==value
 for name,value in r['compiled_overrides'].items():assert sha(exe.parent/'source'/name)==value
 assert len(r['unchanged_objects'])==270 and len(r['changed_objects'])==3
 case=work/'operational-b2-warm-double-scalar-budget-six-controls/kalmthout_3912_3140/ON'
 manifest=json.loads((case/'input_manifest.json').read_text());master=json.loads((case/'MASTER_CASE_MANIFEST.json').read_text())
 inputs=dict(manifest['input_sha256']);inputs.update({'operational_b2_'+n:master['files'][n] for n in ['case.in','forcing.in','phase.in']})
 for name,value in inputs.items():assert sha(case/name)==value
 original={n:sha(case/n) for n in ['operational_b2_boundary.csv','operational_b2_daily.csv']}
 a.out.mkdir(parents=False,exist_ok=False)
 cleanup='C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren/tools/storage/cleanup.py'
 protect=['python','-B',cleanup,'protect','--task','01a27a0c-edd8-7c51-aa55-d41b0ef63f68','--path',str(a.out)]
 subprocess.run(protect,check=True)
 for name in ['input_manifest.json','MASTER_CASE_MANIFEST.json',*inputs]:(a.out/name).write_bytes((case/name).read_bytes())
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',SWAP_OPERATIONAL_B2='1',SWAP_OPERATIONAL_TRACE='0',
  SWAP_OPERATIONAL_FAILURE_TRACE='0',SWAP_IO_OBSERVER_SECONDS='429.36369320377548',SWAP_RWU_SNAPSHOT_ON='1')
 env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH'];started=time.monotonic();timed_out=False;rc=None
 with(a.out/'stdout.txt').open('wb') as stdout,(a.out/'stderr.txt').open('wb') as stderr:
  try:rc=subprocess.run([str(exe)],cwd=a.out,env=env,stdout=stdout,stderr=stderr,timeout=a.timeout).returncode
  except subprocess.TimeoutExpired:timed_out=True
 roles=[];outputs=[]
 for line in (a.out/'stdout.txt').open(errors='replace'):
  if 'RWU12STATE_INPUT_ROLE_NL_MICRO_OPT' in line:roles.append(int(line.split('RWU12STATE_INPUT_ROLE_NL_MICRO_OPT',1)[1].split()[0]))
  if 'RWU12STATE_OUTPUT_ROLE_TPOT' in line:outputs.append(int(line.split('RWU12STATE_OUTPUT_ROLE_TPOT',1)[1].split()[0]))
 receipt={'scope':'ONE_NO_QUERY_RWU_STATE_CAPTURE_NOT_PRECISION_REPAIR','source_ref':r['source_ref'],
  'observer_executable_sha256':sha(exe),'base_executable_sha256':r['base_executable_sha256'],
  'build_receipt_sha256':sha(ready),'runner_sha256':sha(__file__),'returncode':rc,'timed_out':timed_out,
  'wall_seconds':time.monotonic()-started,'host_budget_seconds':a.timeout,'inputs_sha256':inputs,
  'inputs_unchanged':all(sha(a.out/n)==v==sha(case/n) for n,v in inputs.items()),
  'accepted_prefix_byteexact':{n:(a.out/n).exists() and sha(a.out/n)==v==sha(case/n) for n,v in original.items()},
  'original_outputs_sha256':original,'snapshot_input_roles':roles,'snapshot_output_roles':outputs,
  'required_snapshot_coverage':sorted(roles)==[1,2] and sorted(outputs)==[1,2],
  'unchanged_original_objects':270,'IO_original_objects':3,'failure_trace':False}
 (a.out/'RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');subprocess.run(protect,check=True)
 print(json.dumps(receipt,indent=2),flush=True)
 assert not timed_out and rc==1 and receipt['inputs_unchanged'] and all(receipt['accepted_prefix_byteexact'].values())
 assert receipt['required_snapshot_coverage']
if __name__=='__main__':main()
