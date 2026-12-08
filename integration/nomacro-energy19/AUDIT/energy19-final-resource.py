"""Own disposable release only after exact accepted local/native/admission custody."""
import hashlib,importlib.util,io,json,pathlib,subprocess,sys,zipfile
E=pathlib.Path(__file__).parent;W=E.parent;T=W/'energy19-canopy-contract-v1';R=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
tool=pathlib.Path('C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren/tools/storage/cleanup.py');task='01a1e8b4-228b-75f1-8ac4-b07ca1e15713';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=R)
data='0a24a9154f3b9faae0a213a3f47fe5cab75c287c';prefix='integration/nomacro-energy19/';checks=[]
assert git('rev-parse','refs/heads/codex/nomacro-energy19-data01').decode().strip()==data
assert not git('status','--porcelain=v1','--untracked-files=all')
for path,pin in [('RAW/ENERGY19_LOCAL_CHECKPOINT01.zip','c19174b2664c472c491234a508f3aa0a79ec2ef2673b2fd8d06bb5c616c6aae8'),('RAW/ENERGY19_RAW_V1.zip','7adfd4b26bbb9e71bca317de3d6880874c3f1b49bc8fac26a312e009de50f587'),('AUDIT/ENERGY19_ADMISSION_RAW_V1.zip','ea41dfcfa1e109d9333f4ef85be34fc8304e1e2d936882785ad7f463dc8a9dfc'),('AUDIT/ENERGY19_METADATA_SCOPE_V1.zip','6f9526c9c5a2262b4f86c9e498ede68986c00f00d09c9b110a7cb6e0eece11f4')]:
 body=git('cat-file','blob',data+':'+prefix+path);assert H(body)==pin
 with zipfile.ZipFile(io.BytesIO(body)) as z:
  assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
  for n,p in mf['files'].items():assert H(z.read(n))==p['sha256'] and len(z.read(n))==p['bytes']
 checks.append(dict(path=path,sha256=pin,CRC_and_all_member_hashes=True))
receipt=dict(schema='SWAP5_ENERGY19_FINAL_RESOURCE_RECEIPT_V1',retained_data=data,code='ebe0c6063a919ef58c648f21b55bc135037486d4',metadata='c9684dfaa887d0761c069984b64a8f15b97749d9',checks=checks,actions=[],previous_E18_builds_deleted_by_policy_after_newest_E19_releases=True,active_migration_task_not_finished=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
meta={label:json.loads((T/('META_'+label+'_ALL_RUNS_FINAL.json')).read_bytes()) for label in ('C','M')}
assert all(r['status']=='completed' for q in meta.values() for r in q['workflow_runs'])
receipt['actual_terminal_metadata_roles']=meta
receipt['earlier_metadata_snapshot_caveat']='Retained metadata ZIP0a24 contains an earlier observed META_C cancellation snapshot despite FINAL in its filename. Its actual in-progress states remain unchanged in that original archive. This later receipt records the real terminal observations. All metadata auto-runs are NOT_SELECTED_METADATA_ONLY, never a numerical PASS.'
out=E/'ENERGY19_FINAL_RESOURCE_RECEIPT_V1.json'
def run(*a,allowed=(0,)):
 q=subprocess.run([sys.executable,'-B',str(tool),*a],capture_output=True,timeout=240)
 row=dict(args=list(a),exit_code=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'));receipt['actions'].append(row);out.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8');assert q.returncode in allowed;return row
run('release','--task',task,'--path',str(T))
run('cleanup','--task',task,allowed=(0,3));run('cleanup','--apply','--task',task,allowed=(0,3));run('heartbeat','--task',task)
assert not T.exists();assert (W/'energy19-O0-v1').exists() and (W/'energy19-O2-v1').exists()
state=json.loads(pathlib.Path('C:/Users/Veldh012/.codex/storage/swap5/state.json').read_bytes());assert state['tasks'][task]['state']=='active'
receipt['final_retained_builds']=['energy19-O0-v1','energy19-O2-v1'];receipt['E18_builds_exist_after_policy']={n:(W/n).exists() for n in ('energy18-O0-v2','energy18-O2-v1')};out.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8');body=out.read_bytes()
spec=importlib.util.spec_from_file_location('writer',R/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
record=dict(sha256=H(body),bytes=len(body),active_migration_task_not_finished=True,retained_data=data)
new=w.put_files(data,{prefix+'AUDIT/ENERGY19_FINAL_RESOURCE_RECEIPT_V1.json':body,prefix+'AUDIT/energy19-final-resource.py':pathlib.Path(__file__).read_bytes(),prefix+'RESOURCE_CUSTODY.json':(json.dumps(record,indent=2)+'\n').encode()},'refs/heads/codex/nomacro-energy19-data01','Retain exact canopy ownership custody and normal own-resource release while migration remains active')
assert git('cat-file','blob',new+':'+prefix+'AUDIT/ENERGY19_FINAL_RESOURCE_RECEIPT_V1.json')==body
result=dict(data_commit=new,**record);(E/'ENERGY19_FINAL_RESOURCE_RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result))
