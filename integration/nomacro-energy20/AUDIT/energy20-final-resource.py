"""Own disposable release only after exact accepted local/native/admission custody."""
import hashlib,importlib.util,io,json,pathlib,subprocess,sys,zipfile
E=pathlib.Path(__file__).parent;W=E.parent;T=W/'energy20-coupled-canopy-contract-v1';R=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
tool=pathlib.Path('C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren/tools/storage/cleanup.py');task='01a1e8b4-228b-75f1-8ac4-b07ca1e15713';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=R)
data='5b8ff873bd5354546848d2c6fe5cc84860baee98';prefix='integration/nomacro-energy20/';checks=[]
assert git('rev-parse','refs/heads/codex/nomacro-energy20-data01').decode().strip()==data
assert not git('status','--porcelain=v1','--untracked-files=all')
for path,pin in [('RAW/ENERGY20_LOCAL_CHECKPOINT01.zip','deb37fb876d90779d5d9bb6690503ede83bb4c108a59be937c5cac36aa8ab56b'),('RAW/ENERGY20_RAW_V1.zip','66b27248eeeb8001c57a1e1e9fa66e6e21948a060414cd652fb30a15bb7c1237'),('AUDIT/ENERGY20_ADMISSION_RAW_V1.zip','b8e8ed49655ca0f05a2fc267c20b8ad2d0a24312182e93ceb922f3908955dc56'),('AUDIT/ENERGY20_METADATA_SCOPE_V1.zip','3b7c09e52e6ddd8774121bf444e13ce55bfa8f030d1731e93e99eb2324f68c6d')]:
 body=git('cat-file','blob',data+':'+prefix+path);assert H(body)==pin
 with zipfile.ZipFile(io.BytesIO(body)) as z:
  assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
  for n,p in mf['files'].items():assert H(z.read(n))==p['sha256'] and len(z.read(n))==p['bytes']
 checks.append(dict(path=path,sha256=pin,CRC_and_all_member_hashes=True))
receipt=dict(schema='SWAP5_ENERGY20_FINAL_RESOURCE_RECEIPT_V1',retained_data=data,code='6d0064968c5d2d7cc8fc0a6ab380750da758361a',metadata='87bbaa08129b64f9c419c3180a654b6a07d45069',checks=checks,actions=[],previous_E19_builds_superseded_after_newest_E20_releases=True,active_migration_task_not_finished=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
meta={label:json.loads((T/('META_'+label+'_ALL_RUNS_FINAL.json')).read_bytes()) for label in ('C','M')}
assert all(r['status']=='completed' for q in meta.values() for r in q['workflow_runs'])
receipt['actual_terminal_metadata_roles']=meta
receipt['metadata_label_correction']='Initial unavailable GitHub merge-ref led to a real C scope observation under an S filename. Original actual_head C bytes are retained and explicitly labelled administrative; genuine S6c0631a589ad89398cdd9e2e6e0c4b858ba5e1fa was independently fetched and its actual parents checked before admission. No compiler/model replay or fake HEAD.'
out=E/'ENERGY20_FINAL_RESOURCE_RECEIPT_V1.json'
def run(*a,allowed=(0,)):
 q=subprocess.run([sys.executable,'-B',str(tool),*a],capture_output=True,timeout=240)
 row=dict(args=list(a),exit_code=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'));receipt['actions'].append(row);out.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8');assert q.returncode in allowed;return row
run('release','--task',task,'--path',str(W/'energy20-O0-v1'))
run('release','--task',task,'--path',str(W/'energy20-O2-v1'))
run('release','--task',task,'--path',str(T))
run('cleanup','--task',task,allowed=(0,3));run('cleanup','--apply','--task',task,allowed=(0,3));run('heartbeat','--task',task)
assert not T.exists();assert (W/'energy20-O0-v1').exists() and (W/'energy20-O2-v1').exists()
state=json.loads(pathlib.Path('C:/Users/Veldh012/.codex/storage/swap5/state.json').read_bytes());assert state['tasks'][task]['state']=='active'
receipt['final_retained_builds']=['energy20-O0-v1','energy20-O2-v1'];receipt['explicit_current_dependencies']=['energy20-O0-v1/component-v1','energy20-O2-v1/component-v1'];receipt['E19_builds_exist_after_policy']={n:(W/n).exists() for n in ('energy19-O0-v1','energy19-O2-v1')};out.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8');body=out.read_bytes()
spec=importlib.util.spec_from_file_location('writer',R/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
record=dict(sha256=H(body),bytes=len(body),active_migration_task_not_finished=True,retained_data=data)
new=w.put_files(data,{prefix+'AUDIT/ENERGY20_FINAL_RESOURCE_RECEIPT_V1.json':body,prefix+'AUDIT/energy20-final-resource.py':pathlib.Path(__file__).read_bytes(),prefix+'RESOURCE_CUSTODY.json':(json.dumps(record,indent=2)+'\n').encode()},'refs/heads/codex/nomacro-energy20-data01','Retain exact complete soil skin leaf energy custody and normal own-resource release while migration remains active')
assert git('cat-file','blob',new+':'+prefix+'AUDIT/ENERGY20_FINAL_RESOURCE_RECEIPT_V1.json')==body
result=dict(data_commit=new,**record);(E/'ENERGY20_FINAL_RESOURCE_RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result))
