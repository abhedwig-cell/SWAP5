"""Own disposable release only after exact accepted local/native/admission custody."""
import hashlib,importlib.util,io,json,pathlib,subprocess,sys,zipfile
E=pathlib.Path(__file__).parent;W=E.parent;T=W/'energy18-original-phase-contract-v1';R=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
tool=pathlib.Path('C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren/tools/storage/cleanup.py');task='01a1e8b4-228b-75f1-8ac4-b07ca1e15713';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=R)
data='38ba72ce0d6c753a3a641d490970ddff5dd85ba6';prefix='integration/nomacro-energy18/';checks=[]
assert git('rev-parse','refs/heads/codex/nomacro-energy18-data01').decode().strip()==data
assert not git('status','--porcelain=v1','--untracked-files=all')
for path,pin in [('RAW/ENERGY18_LOCAL_CHECKPOINT01.zip','d5af31d4e4632162695cc3b343e10b9deedc5f17a14f033c1a79f7c8cab1c851'),('RAW/ENERGY18_RAW_V1.zip','40951fcc8f03a33ec3e2f06c2e2ccf0d6d2b259965b65259b69d47c23e48776b'),('AUDIT/ENERGY18_ADMISSION_RAW_V1.zip','6e19a4cf9165e22dc1f8ec758fd5ef19a7963167e011504021c1a4ec99f03796'),('AUDIT/ENERGY18_METADATA_SCOPE_V1.zip','42013655cbf68c57125a34c4831e937c6c255558719fc63e693c77e1efdad541')]:
 body=git('cat-file','blob',data+':'+prefix+path);assert H(body)==pin
 with zipfile.ZipFile(io.BytesIO(body)) as z:
  assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
  for n,p in mf['files'].items():assert H(z.read(n))==p['sha256'] and len(z.read(n))==p['bytes']
 checks.append(dict(path=path,sha256=pin,CRC_and_all_member_hashes=True))
receipt=dict(schema='SWAP5_ENERGY18_FINAL_RESOURCE_RECEIPT_V1',retained_data=data,code='6a1791a5b8a9dd5e85924b9275e59699fc9bf18b',metadata='bdd2eb5179b67fb511989d2b2fbab91e099b26d9',checks=checks,actions=[],prior_E17_O0_absent_after_newest_E18_released_build_retention=True,active_migration_task_not_finished=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
out=E/'ENERGY18_FINAL_RESOURCE_RECEIPT_V1.json'
def run(*a,allowed=(0,)):
 q=subprocess.run([sys.executable,'-B',str(tool),*a],capture_output=True,timeout=240)
 row=dict(args=list(a),exit_code=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'));receipt['actions'].append(row);out.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8');assert q.returncode in allowed;return row
run('release','--task',task,'--path',str(W/'energy18-O2-v1'))
run('release','--task',task,'--path',str(T))
run('cleanup','--task',task,allowed=(0,3));run('cleanup','--apply','--task',task,allowed=(0,3));run('heartbeat','--task',task)
assert not T.exists();assert (W/'energy18-O0-v2').exists() and (W/'energy18-O2-v1').exists()
state=json.loads(pathlib.Path('C:/Users/Veldh012/.codex/storage/swap5/state.json').read_bytes());assert state['tasks'][task]['state']=='active'
receipt['final_retained_builds']=['energy18-O0-v2','energy18-O2-v1'];receipt['E17_O2_exists_after_policy']=(W/'energy17-final-O2-v1').exists();out.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8');body=out.read_bytes()
spec=importlib.util.spec_from_file_location('writer',R/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
record=dict(sha256=H(body),bytes=len(body),active_migration_task_not_finished=True,retained_data=data)
new=w.put_files(data,{prefix+'AUDIT/ENERGY18_FINAL_RESOURCE_RECEIPT_V1.json':body,prefix+'AUDIT/energy18-final-resource.py':pathlib.Path(__file__).read_bytes(),prefix+'RESOURCE_CUSTODY.json':(json.dumps(record,indent=2)+'\n').encode()},'refs/heads/codex/nomacro-energy18-data01','Retain exact snow phase custody and normal own-resource release while migration remains active')
assert git('cat-file','blob',new+':'+prefix+'AUDIT/ENERGY18_FINAL_RESOURCE_RECEIPT_V1.json')==body
result=dict(data_commit=new,**record);(E/'ENERGY18_FINAL_RESOURCE_RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result))
