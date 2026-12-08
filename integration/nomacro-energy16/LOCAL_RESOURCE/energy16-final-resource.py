import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');E=Path(__file__).parent;W=E.parent
def git(*a):return subprocess.check_output(['git',*a],cwd=R)
H=lambda b:hashlib.sha256(b).hexdigest();p=argparse.ArgumentParser();p.add_argument('--after-cleanup',action='store_true');a=p.parse_args()
ref='refs/heads/codex/nomacro-energy16-data01';parent=git('rev-parse',ref).decode().strip();prefix='integration/nomacro-energy16/'
pins=[('RAW/ENERGY16_RAW_V1.zip','414f71979cf316ffe84e4ba027a935f20210204239ac15fde6b76b9c1f31f63b'),('AUDIT/ENERGY16_ADMISSION_RAW_V1.zip','6bfb9938e07389c47a6cd8f98c72724f77ef3a83808334a2a1ac2c08ed825ce1'),('AUDIT/ENERGY16_METADATA_SCOPE_V1.zip','be6fb265dbec4c9314562fa4fb2a70620050d0a281856a4deb917e613d8087a3')]
archives=[]
for path,sha in pins:
 body=git('cat-file','blob',parent+':'+prefix+path);assert H(body)==sha
 with zipfile.ZipFile(io.BytesIO(body)) as z:
  assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
  for name,pin in mf['files'].items():
   b=z.read(name);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
  if path.startswith('RAW/'):
   for opt in ('O0','O2'):
    native=('native/RESULT.json','native/full-INDEPENDENT.json','native/cold-INDEPENDENT.json') if opt=='O0' else ('native/QTOP_NATIVE_RESULT.json','native/full-qtop-INDEPENDENT.json','native/cold-qtop-INDEPENDENT.json')
    for sub in ('qtop-v2/RESULT.json','native/WRONG_MODEL_ONLY.json',*native):
     assert (W/('energy16-'+opt+'-v1')/sub).read_bytes()==z.read('local/'+opt+'/'+sub)
 archives.append(dict(path=path,sha256=sha,bytes=len(body),members=len(z.namelist())))
assert git('rev-parse','HEAD').decode().strip()=='4881f3a5eb56626963c5e108d02fd968b4c7e4df' and not git('status','--porcelain=v1','--untracked-files=all')
state=json.loads(Path('C:/Users/Veldh012/.codex/storage/swap5/state.json').read_text(encoding='utf8'));assert state['tasks']['01a1e8b4-228b-75f1-8ac4-b07ca1e15713']['state']=='active'
result=dict(status='ACTUAL_E16_CENTRAL_ARCHIVE_MEMBERS_NATIVE_RESULTS_AND_ACTIVE_TASK_PASS',canonical='4881f3a5eb56626963c5e108d02fd968b4c7e4df',actual_code='38bc813f147943a162a2ab226ba72be306f4ac3e',data_parent=parent,archives=archives,build_logical_bytes={'energy16-O0-v1':124206788,'energy16-O2-v1':127038272},capacity_plan_deviation='The initial below100MiB local target was exceeded: two retained native/provider builds total251245060 bytes. No large model period was selected; normal100GiB check remained failed and no claim otherwise is made.',whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0,task_state='active',compiler_executions=0,model_executions=0,after_cleanup=a.after_cleanup)
result['capacity_plan_deviation']='The initial below100MiB local target was exceeded: two retained native/provider builds total251245060 bytes. No large model period was selected; normal100GiB check failed at resumption. No later normal-space PASS is claimed.'
if a.after_cleanup:
 assert not (W/'energy16-meteo-water-v1').exists()
 result['cleanup']=json.loads((E/'ENERGY16_CLEANUP_APPLY.json').read_text(encoding='utf8'))
 result['known_absent_old_registrations']='Two old absent worktree registrations remain policy-blocked. No force or permissions workaround; active task and unique original evidence retained.'
 name='ENERGY16_FINAL_RESOURCE_RECEIPT.json'
else:name='ENERGY16_CUSTODY_PREFLIGHT.json'
(E/name).write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
if a.after_cleanup:
 spec=importlib.util.spec_from_file_location('writer',R/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
 names=[name,'energy16-final-resource.py','energy16-cleanup.py','ENERGY16_CUSTODY_PREFLIGHT.json','ENERGY16_CLEANUP_PREVIEW.json','ENERGY16_CLEANUP_APPLY.json','ENERGY16_RELEASES.json','ENERGY16_METADATA_C_RUNS_FINAL.json','ENERGY16_METADATA_M_RUNS_FINAL.json']
 files={prefix+'LOCAL_RESOURCE/'+n:(E/n).read_bytes() for n in names};commit=w.put_files(parent,files,ref,'Record E16 original evidence post-cleanup verification and active goal lifecycle')
 print(json.dumps(dict(data_commit=commit,receipt_sha256=H((E/name).read_bytes()),task_state='active',archive_count=len(archives))))
else:print(json.dumps(dict(status=result['status'],archive_count=len(archives))))
