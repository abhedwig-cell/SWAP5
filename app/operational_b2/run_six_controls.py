"""Six original PFT/5-AOI native controls, never a population physics GO.

Preparation pins literal inputs and source-owned validation code without a
model process. Execution requires the exact owner's healthy-prefix marker.
Unique scientific runs are protected evidence, never disposable registration.
"""
import argparse,ast,concurrent.futures,hashlib,importlib.util,json,os,shutil,subprocess,sys,time
from pathlib import Path

CELLS=['helsinki_5146_4213','kalmthout_3912_3140','bratislava_4840_2807',
       'catalunya_3521_2099','lemvig_4205_3695','lemvig_4204_3702']
PFTS={'forest','grass','maize','shrub','wetland','bare'}
AREAS={'helsinki','kalmthout','bratislava','catalunya','lemvig'}

def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()

def require(ok,why):
 if not ok:raise ValueError(why)

def write(path,value):
 path=Path(path);p=path.with_suffix(path.suffix+'.partial')
 p.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n');p.replace(path)

def pin(path):return dict(path=str(Path(path).resolve()),sha256=sha(path))
def check(p):require(sha(p['path'])==p['sha256'],'pinned bytes changed: '+p['path']);return Path(p['path'])

def protect(tool,task,paths):
 for p in paths:
  subprocess.run([sys.executable,'-B',str(tool),'protect','--task',task,'--path',str(p)],
                 check=True,capture_output=True,text=True)

def prepare(a):
 require(not a.out.exists(),'new protected output/control root required')
 require(1<=a.workers<=6,'one to six native control workers required')
 require(a.timeout_seconds>0,'positive explicit host time limit required')
 marker=json.loads(a.gate.read_text());build_dir=Path(marker['build']);build_path=build_dir/'BUILD_OPERATIONAL.json'
 b=json.loads(build_path.read_text())
 require(marker['schema']=='OPERATIONAL_B2_HEALTHY_PREFIX_V1' and marker['status']=='PASS' and
  marker['scope']=='HEALTHY_PREFIX_NOT_FULL_GO','missing actual healthy-prefix release')
 require(marker['OFF']['rows']==1036 and marker['OFF']['report_days']==669 and
  marker['OFF']['comparison_to_B0']['exact_parsed'] and marker['OFF']['original_daily_audit']['days']==1035,
  'healthy gate lacks complete original OFF control')
 require(marker['ON']['completed_days']>=1 and not marker['ON']['component_gates']['native_component_failures'],
  'healthy gate lacks admitted actual ON daily component gates')
 require(b['status']=='BUILT' and
  sha(build_path)==marker['build_receipt_sha256'] and sha(b['executable'])==b['executable_sha256']==marker['executable_sha256'],
  'candidate build/source/executable differs from release')
 require(sha(b['compiler'])==b['compiler_sha256'],'compiler changed')
 vpath=build_dir/'COMPILED_SOURCE_VERIFICATION.json';v=json.loads(vpath.read_text())
 require(v['status']=='PASS' and v['executable_sha256']==b['executable_sha256'] and
  v.get('source_ref',v.get('operational_source_ref'))==marker['source_ref'],'compiled-source verification not bound')
 source_pin=build_dir/'OPERATIONAL_SOURCE.json'
 require(json.loads(source_pin.read_text())['git_source']==marker['source_ref'],'operational Git source not bound')
 schema_path=Path(marker['diagnostic_schema']);require(sha(schema_path)==marker['diagnostic_schema_sha256'],'schema SHA')
 schema=json.loads(schema_path.read_text());daily=build_dir/'operational_sources'/schema['native_daily_source_name']
 require(sha(daily)==schema['native_daily_source_sha256']==marker['compiled_daily_source_sha256']==
  b['compiled_source_sha256'][daily.name],'daily ABI not compiled from actual pinned source')
 reference=json.loads(a.reference_build.read_text())
 require(reference['scope']=='ORIGINAL_O2_ONLY_NATIVE_MFP_ENDPOINT_DEFINEDNESS_FIX_NOT_B2' and
  reference['exe_sha256']==sha(a.reference_exe),'corrected original-only reference authority missing')
 baseline=json.loads((a.baselines/'SIX_BASELINES.json').read_text())
 require({r['cell_id'] for r in baseline['cases']}==set(CELLS),'different six reference cases')
 population=json.loads(a.master.read_text());master_by_id={r['cell_id']:r for r in population['cells']}
 require(len(master_by_id)==8479,'literal MASTER is not full original8479')
 inventory=[json.loads(s) for s in a.inventory.read_text().splitlines() if s.strip()]
 require(len(inventory)==8479,'original authority inventory not8479');by_id={r['cell_id']:r for r in inventory}
 cases=[]
 for cell in CELLS:
  original=a.originals/cell;manifest=original/'input_manifest.json';m=json.loads(manifest.read_text());r=by_id[cell]
  require(m['cell_id']==cell and m['route']==r['route']==master_by_id[cell]['route'],'case/PFT lineage')
  require(sha(manifest)==r['manifest_sha256'] and m['input_sha256']==r['input_sha256'],'original manifest authority')
  inputs={n:pin(original/n) for n in m['input_sha256']}
  require(all(p['sha256']==m['input_sha256'][n] for n,p in inputs.items()),'original input changed')
  mm=Path(master_by_id[cell]['manifest_path']) if 'manifest_path' in master_by_id[cell] else a.master.parent/'cases'/cell/'manifest.json'
  master=json.loads(mm.read_text());require(master['cell_id']==cell and master['selected_hours']==24840,'MASTER chronology/cell')
  packets={n:pin(master['native_input_paths'][n]) for n in ['case.in','phase.in','forcing.in']}
  require(all(p['sha256']==master['files'][n] for n,p in packets.items()),'literal MASTER packet changed')
  cases.append(dict(cell_id=cell,route=m['route'],original_manifest=pin(manifest),inputs=inputs,
   master_manifest=pin(mm),master_identity=master['identity'],packets=packets,
   historical_windows_output=pin(a.baselines/cell/'result_output.csv')))
 require({r['route'] for r in cases}==PFTS and {r['cell_id'].split('_')[0] for r in cases}==AREAS,'six-PFT/five-AOI coverage')
 a.out.mkdir(parents=True)
 protect(a.storage_tool,a.task,[a.out,a.originals,a.baselines,a.master.parent,a.inventory.parent,
                              a.reference_build.parent,build_dir])
 worker=a.out/'worker';worker.mkdir();workflow=a.sym/'workflows/swap-wofost'
 names=set(marker['validator_sha256'])|{'b2_run_original_operational_baselines.py'};pending=list(names)
 while pending:
  name=pending.pop();path=workflow/name;require(path.is_file(),'validator local import absent '+name)
  for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
   mods=[]
   if isinstance(node,ast.Import):mods=[x.name.split('.')[0] for x in node.names]
   if isinstance(node,ast.ImportFrom) and node.module:mods=[node.module.split('.')[0]]
   for mod in mods:
    n=mod+'.py'
    if (workflow/n).is_file() and n not in names:names.add(n);pending.append(n)
 for name in sorted(names):
  if name in marker['validator_sha256']:require(sha(workflow/name)==marker['validator_sha256'][name],'release validator changed '+name)
  shutil.copyfile(workflow/name,worker/name)
 shutil.copyfile(Path(__file__),worker/Path(__file__).name)
 shutil.copyfile(schema_path,a.out/'DAILY_SCHEMA.json')
 config=dict(schema='OPERATIONAL_SIX_CONTROLS_V1',scope='SIX_PFT_FIVE_AOI_VALIDATION_NOT_FULL8479_OR_PHYSICS_GO',
  status='PREPARED_RELEASE_GATE_VERIFIED_NO_MODEL_STARTED',workers=a.workers,native_timeout_seconds=a.timeout_seconds,
  terminal_failure_trace=a.failure_trace,
  diagnostic_trace_scope='LOCAL_UNADMITTED_FAILURE_REPLAYS_MAY_RECOVER_IN_NATIVE_CORRECTORS' if a.failure_trace else 'NO_EXTRA_LOCAL_REPLAYS_TERMINAL_SUMMARY_RETAINED',
  root=str(a.out.resolve()),release=pin(a.gate),build=pin(build_path),source_verification=pin(vpath),
  source_ref=marker['source_ref'],original_native_source_ref=b.get('original_native_source_ref',b['source_ref']),operational_source=pin(source_pin),
  executable=pin(b['executable']),compiler=pin(b['compiler']),
  schema_pin=pin(a.out/'DAILY_SCHEMA.json'),daily_source=pin(daily),original_inventory=pin(a.inventory),master_population=pin(a.master),
  reference_build=pin(a.reference_build),reference_executable=pin(a.reference_exe),
  historical_six_receipt=pin(a.baselines/'SIX_BASELINES.json'),
  reference_scope='Only original native MFP three-endpoint definedness repair; historical15611ab comparisons disclosed, never forced',
  original_inputs_changed=False,model_processes_started=0,cases=cases,
  code={p.name:pin(p) for p in worker.glob('*.py')})
 write(a.out/'CONFIG.json',config);return config

def run(config_path):
 c=json.loads(config_path.read_text());root=Path(c['root']);require(not (root/'EXECUTION.json').exists(),'unique execution; no silent restart')
 for p in c['code'].values():check(p)
 require(sha(__file__)==c['code'][Path(__file__).name]['sha256'],'run the frozen launcher')
 for key in ['release','build','source_verification','operational_source','executable','compiler','schema_pin','daily_source',
             'original_inventory','master_population','reference_build','reference_executable','historical_six_receipt']:check(c[key])
 require(json.loads(check(c['release']).read_text())['status']=='PASS','healthy release revoked')
 sys.path.insert(0,str(root/'worker'))
 import b2_operational_native_validator as validator
 from b2_run_original_operational_baselines import compare
 validator.bind_schema(json.loads(check(c['schema_pin']).read_text()),c['schema_pin']['sha256'])
 control=dict(scope=c['scope'],source_ref=c['source_ref'],executable_sha256=c['executable']['sha256'],
  status='RUNNING_SIX_CONTROLS',workers=c['workers'],results=[])
 write(root/'EXECUTION.json',control)
 def native(case,mode,exe,exe_sha):
  raw=root/case['cell_id']/mode;raw.mkdir(parents=True,exist_ok=False)
  shutil.copyfile(check(case['original_manifest']),raw/'input_manifest.json')
  shutil.copyfile(check(case['master_manifest']),raw/'MASTER_CASE_MANIFEST.json')
  for name,p in case['inputs'].items():require(Path(name).name==name,'unsafe original filename');shutil.copyfile(check(p),raw/name)
  for name,p in case['packets'].items():shutil.copyfile(check(p),raw/('operational_b2_'+name))
  require(sha(exe)==exe_sha,'executable changed before process')
  env=dict(os.environ);env.update(SWAP_OPERATIONAL_B2='1' if mode=='ON' else '0',PYTHONDONTWRITEBYTECODE='1')
  for name in ['SWAP_OPERATIONAL_TRACE','SWAP_OPERATIONAL_FAILURE_TRACE']:env.pop(name,None)
  if mode=='ON' and c.get('terminal_failure_trace',False):env['SWAP_OPERATIONAL_FAILURE_TRACE']='1'
  env['PATH']='C:/msys64/ucrt64/bin'+os.pathsep+env['PATH'];start=time.monotonic()
  receipt=dict(cell_id=case['cell_id'],mode=mode,executable_sha256=exe_sha,config_sha256=sha(config_path),
   source_ref=c['source_ref'] if mode!='REFERENCE_FIXED' else 'ORIGINAL_216_MFP_ENDPOINT_ONLY',status='RUNNING')
  with (raw/'stdout.txt').open('wb') as stdout,(raw/'stderr.txt').open('wb') as stderr:
   p=subprocess.Popen([str(exe)],cwd=raw,env=env,stdout=stdout,stderr=stderr);receipt['pid']=p.pid;write(raw/'run_receipt.json',receipt)
   try:p.wait(timeout=c['native_timeout_seconds']);receipt.update(returncode=p.returncode,timed_out=False)
   except subprocess.TimeoutExpired:p.kill();p.wait();receipt.update(returncode=p.returncode,timed_out=True)
  receipt.update(seconds=time.monotonic()-start,inputs_unchanged=all(sha(raw/n)==v['sha256'] for n,v in case['inputs'].items()))
  receipt['status']='HOST_TIMEOUT' if receipt['timed_out'] else 'NATIVE_COMPLETE' if p.returncode in (0,100) else 'GENUINE_NATIVE_FAILURE'
  write(raw/'run_receipt.json',receipt)
  require(receipt['status']=='NATIVE_COMPLETE' and receipt['inputs_unchanged'],'native process failed/censored/input changed '+str(raw))
  result=validator.validate_case(raw) if mode=='ON' else validator.validate_reference_case(raw)
  require(result['admissible'] and result['simulation_days']==1035,'native validator refuses '+str(raw))
  if mode=='ON':require(result['reporting_days']==669 and result['cell_id']==case['cell_id'],'ON reporting/cell mismatch')
  receipt.update(status='VALIDATED_CONTROL',validation=result,output_sha256=sha(raw/'result_output.csv'))
  write(raw/'run_receipt.json',receipt);write(raw/'OPERATIONAL_B2_VALIDATION.json',result)
  return raw,receipt
 def one(case):
  try:
   ref,rr=native(case,'REFERENCE_FIXED',Path(c['reference_executable']['path']),c['reference_executable']['sha256'])
   a,ra=native(case,'OFF_A',Path(c['executable']['path']),c['executable']['sha256'])
   b,rb=native(case,'OFF_B',Path(c['executable']['path']),c['executable']['sha256'])
   baseline=compare(ref/'result_output.csv',a/'result_output.csv');repeat=compare(a/'result_output.csv',b/'result_output.csv')
   require(baseline['parsed_values_exact'] and repeat['parsed_values_exact'],'OFF source preservation/repeatability failed')
   on,ro=native(case,'ON',Path(c['executable']['path']),c['executable']['sha256'])
   result=dict(cell_id=case['cell_id'],route=case['route'],status='ALL_NATIVE_CONTROL_GATES_PASS',
    corrected_original_comparison=baseline,optimized_OFF_repeat=repeat,
    historical_undefined_reference_difference=compare(check(case['historical_windows_output']),ref/'result_output.csv'),
    actual_control=dict(cell_id=case['cell_id'],route=case['route'],directory=str(on),validation_sha256=sha(on/'OPERATIONAL_B2_VALIDATION.json')),
    reference_repeat_pair=dict(cell_id=case['cell_id'],first=str(a),second=str(b),first_receipt='run_receipt.json',
     second_receipt='run_receipt.json',first_receipt_sha256=sha(a/'run_receipt.json'),second_receipt_sha256=sha(b/'run_receipt.json')))
  except Exception as e:result=dict(cell_id=case['cell_id'],route=case['route'],status='NOT_QUALIFIED',error=repr(e))
  write(root/case['cell_id']/'CONTROL_RESULT.json',result);return result
 with concurrent.futures.ThreadPoolExecutor(max_workers=c['workers']) as pool:
  futures=[pool.submit(one,case) for case in c['cases']]
  for f in concurrent.futures.as_completed(futures):control['results'].append(f.result());write(root/'EXECUTION.json',control)
 good=[r for r in control['results'] if r['status']=='ALL_NATIVE_CONTROL_GATES_PASS']
 control.update(status='ALL_SIX_CONTROLS_PASS_PENDING_OWNER_REVIEW' if len(good)==6 else 'INCOMPLETE_OR_REFUSED_CONTROLS',
  actual_controls=[r['actual_control'] for r in good],reference_repeat_pairs=[r['reference_repeat_pair'] for r in good],
  population_physics_go=False,completed_controls=len(good))
 write(root/'EXECUTION.json',control);return control

if __name__=='__main__':
 p=argparse.ArgumentParser();sub=p.add_subparsers(dest='command',required=True)
 q=sub.add_parser('prepare')
 for name in ['gate','sym','originals','baselines','master','inventory','reference-build','reference-exe','out','storage-tool']:
  q.add_argument('--'+name,type=Path,required=True)
 q.add_argument('--task',required=True)
 q.add_argument('--workers',type=int,default=5)
 q.add_argument('--timeout-seconds',type=int,default=3600,help='Host wall bound; expiration never counts as native scientific refusal')
 q.add_argument('--failure-trace',action='store_true',help='Verbose unadmitted local-failure replays; later native correctors may still recover. Exclude from production timing.')
 r=sub.add_parser('run');r.add_argument('config',type=Path)
 a=p.parse_args();result=prepare(a) if a.command=='prepare' else run(a.config)
 print(json.dumps({k:v for k,v in result.items() if k in ['status','scope','completed_controls','model_processes_started']},indent=2))
