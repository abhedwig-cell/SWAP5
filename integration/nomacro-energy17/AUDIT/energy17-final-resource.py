"""Final own-resource release after actual Git evidence/admission custody."""
import hashlib,importlib.util,io,json,pathlib,subprocess,sys,zipfile
E=pathlib.Path(__file__).parent;W=E.parent;T=W/'energy17-pond-contract-v1';R=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
tool=pathlib.Path('C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren/tools/storage/cleanup.py');task='01a1e8b4-228b-75f1-8ac4-b07ca1e15713'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=R)
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024**2),b''):h.update(b)
    return h.hexdigest()
assert git('rev-parse','HEAD').decode().strip()=='39ce2fde07fe21b2bc2a6110566eb9ab06d5b29d'
assert not git('status','--porcelain=v1','--untracked-files=all')
data=git('rev-parse','refs/heads/codex/nomacro-energy17-data01').decode().strip();assert data=='3cfa184583c3c56fbe28d8ddfe06b630d0f3a154'
prefix='integration/nomacro-energy17/';checks=[]
for path,pin in [('AUDIT/ENERGY17_ADMISSION_RAW_V1.zip','2c53a991c1b12249199ebf7c228479afe745b05ab330d17dd171313fa2179fd2'),('AUDIT/ENERGY17_METADATA_SCOPE_V1.zip','0ec435f96438fd2c163075fe108b88332e58d76098eac75e047babf05bb78dfa')]:
    raw=git('cat-file','blob',data+':'+prefix+path);assert H(raw)==pin
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
        for n,p in mf['files'].items():assert H(z.read(n))==p['sha256'] and len(z.read(n))==p['bytes']
    checks.append(dict(path=path,sha256=pin,CRC_and_all_member_hashes=True))
custody=json.loads(git('cat-file','blob',data+':'+prefix+'RAW_CUSTODY.json'));h=hashlib.sha256()
for pin in custody['parts']:
    b=git('cat-file','blob',data+':'+pin['path']);assert len(b)==pin['bytes'] and H(b)==pin['sha256'];h.update(b)
assert h.hexdigest()==custody['sha256']=='2a383bfb569aff3e0189d34b20a1430a10093404d07f1539c1030fc76bf8bd4b'
meta=json.loads((E/'ENERGY17_META_RUNS_FINAL.json').read_bytes())
assert all(r['status']=='completed' and r['conclusion']=='cancelled' for q in meta.values() for r in q['workflow_runs'])
builds=json.loads((T/'FINAL_BUILD_COPIES.json').read_bytes());build_checks=[]
for item in builds:
    root=pathlib.Path(item['path']);manifest=root/'EXACT_COPY_MANIFEST.json';assert digest(manifest)==item['manifest_sha256'];q=json.loads(manifest.read_bytes())
    for name,p in q['files'].items():assert digest(root/name)==p['sha256'] and (root/name).stat().st_size==p['bytes']
    build_checks.append(dict(**item,actual_source=q['actual_build_source'],all_compact_dependency_bytes_verified=True))
old_actions=json.loads((T/'FINAL_RESOURCE_ACTIONS.json').read_bytes())
receipt=dict(schema='SWAP5_ENERGY17_FINAL_RESOURCE_RECEIPT_V1',actual_canonical='39ce2fde07fe21b2bc2a6110566eb9ab06d5b29d',actual_code='fa393e1b42699ae861aa3ca30719ede992eb3fef',retained_data=data,raw_custody=custody,admission_and_metadata_checks=checks,compact_current_dependencies=build_checks,previous_build_cleanup_actions=old_actions,metadata_terminal_roles=meta,actions=[],active_migration_task_not_finished=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
source=E/'ENERGY17_RAW_V1.zip';dest=W/'energy17-raw-reconstruction-v1/ENERGY17_RAW_V1.zip'
assert source.resolve().parent==E.resolve() and dest.resolve().is_relative_to(W.resolve()) and not dest.exists()
assert digest(source)==custody['sha256'] and source.stat().st_size==custody['bytes'];source.rename(dest);assert digest(dest)==custody['sha256']
receipt['exact_retained_raw_reconstruction_moved_to_registered_temp']=dict(source=str(source),destination=str(dest),sha256=custody['sha256'])
out=E/'ENERGY17_FINAL_RESOURCE_RECEIPT_V1.json'
def run(*a,allowed=(0,)):
    q=subprocess.run([sys.executable,'-B',str(tool),*a],capture_output=True,timeout=240)
    row=dict(args=list(a),exit_code=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'));receipt['actions'].append(row)
    out.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8');assert q.returncode in allowed,(a,q.returncode);return row
run('release','--task',task,'--path',str(W/'energy17-raw-reconstruction-v1'))
run('release','--task',task,'--path',str(T))
run('cleanup','--task',task,allowed=(0,3));run('cleanup','--apply','--task',task,allowed=(0,3));run('heartbeat','--task',task)
receipt['task_remains_active']=True;receipt['final_compact_dependencies_exist']=all(pathlib.Path(p['path']).is_dir() for p in builds)
assert receipt['final_compact_dependencies_exist'] and not T.exists() and not dest.parent.exists()
out.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8');body=out.read_bytes()
spec=importlib.util.spec_from_file_location('pond17_final_writer',R/'tests/nomacro_energy13/retain_raw.py');writer=importlib.util.module_from_spec(spec);spec.loader.exec_module(writer)
record=dict(sha256=H(body),bytes=len(body),active_migration_task_not_finished=True,retained_data=data)
new=writer.put_files(data,{prefix+'AUDIT/ENERGY17_FINAL_RESOURCE_RECEIPT_V1.json':body,prefix+'AUDIT/energy17-final-resource.py':pathlib.Path(__file__).read_bytes(),prefix+'RESOURCE_CUSTODY.json':(json.dumps(record,indent=2)+'\n').encode()},'refs/heads/codex/nomacro-energy17-data01','Retain final exact pond evidence custody and own released-resource cleanup while migration stays active')
assert git('cat-file','blob',new+':'+prefix+'AUDIT/ENERGY17_FINAL_RESOURCE_RECEIPT_V1.json')==body
result=dict(data_commit=new,**record);(E/'ENERGY17_FINAL_RESOURCE_RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result))
