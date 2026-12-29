from pathlib import Path
import json,os,subprocess,sys
E=Path(__file__).parent;W=E.parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
T='01a1e8b4-228b-75f1-8ac4-b07ca1e15713';C='56da8e6afb7a6e8bb5e918606585b798d8d30d1e'
g=lambda *a,**kw:subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*a],cwd=R,**kw)
parent='b4ad4ddac9af613686104c15dc0cd9739c24e64d';ref='refs/heads/codex/nomacro-coefficient55-data01'
proof=json.loads((E/'COEFFICIENT55_CLOSED_BUILD_RELEASE_PROOF_V1.json').read_bytes())
assert len(proof['resources'])==8 and all(v['eligible_for_owned_release'] for v in proof['resources'])
assert g('rev-parse','HEAD').decode().strip()==C and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
note=dict(status='OWN_FETCH_PACK_FORMATION_STOPPED_NO_OBJECT_FILE_DELETED',command=['git','fetch','--no-tags','origin','refs/pull/1848/merge'],reason='Owned fetch spawned large pack-objects local-link repacking. Only its verified PID49196 parent54828 was stopped. Fetch/index-pack failed; no success or FETCH_HEAD claim.',fallback='Exact official signed synthetic commit bytes independently matched Git SHA1 and imported using the preserved original API and genuine signed-object importer.',actual_synthetic='e1e7ce7b212cca3ddc3db2d8de7bfef40ff60d89',whole_tree='6c5a4f9939ce77f0844066bb86cef130dae011f3',original_stderr_bytes_claimed=False,compiler_executions=0,model_executions=0)
(E/'COEFFICIENT55_FETCH_PACK_OPERATIONAL_FAILURE_V1.json').write_bytes(json.dumps(note,indent=2).encode()+b'\n')
names=['COEFFICIENT55_CLOSED_BUILD_RELEASE_PROOF_V1.json','coefficient55-build-release-proof-v1.py','COEFFICIENT56_NEXT_SOURCE_SELECTION_V1.json','COEFFICIENT55_FETCH_PACK_OPERATIONAL_FAILURE_V1.json',Path(__file__).name]
idx=W/'t54final-index-v1/coefficient55-data14.index';assert not idx.exists();env=dict(os.environ,GIT_INDEX_FILE=str(idx));g('read-tree',parent,env=env)
for name in names:
 raw=(E/name).read_bytes();blob=g('hash-object','-w','--stdin',input=raw).decode().strip();assert g('cat-file','blob',blob)==raw
 g('update-index','--add','--cacheinfo','100644,'+blob+',integration/f-ci/nomacro-complete01/'+name,env=env)
tree=g('write-tree',env=env).decode().strip();commit=g('commit-tree',tree,'-p',parent,'-m','Preserve exact closed55 build custody proof and next source-valid CDE batch selection').decode().strip();g('update-ref',ref,commit,parent)
subprocess.run(['git','-c','gc.auto=0','-c','maintenance.auto=false','-c','pack.threads=2','-c','pack.window=0','push','origin',ref+':'+ref],cwd=R,check=True,timeout=180)
print('RELEASE_PROOF_PUSHED',commit,flush=True)
cleanup=Path('C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren/tools/storage/cleanup.py')
for v in proof['resources']:
 p=Path(v['path']);assert p.parent==W and p.is_dir()
 subprocess.run([sys.executable,'-B',str(cleanup),'release','--task',T,'--path',str(p)],cwd=cleanup.parents[2],check=True,capture_output=True)
v=subprocess.run([sys.executable,'-B',str(cleanup),'cleanup','--apply','--task',T],cwd=cleanup.parents[2],capture_output=True,timeout=300)
(E/'COEFFICIENT55_CLOSED_BUILD_CLEANUP_V1.stdout.json').write_bytes(v.stdout);(E/'COEFFICIENT55_CLOSED_BUILD_CLEANUP_V1.stderr.txt').write_bytes(v.stderr)
q=json.loads(v.stdout);result=dict(status='OWN_CLOSED_BUILDS_RELEASED_SHARED_CLEANUP_RETURNED',returncode=v.returncode,proof_data=commit,free_before=q['free_before'],free_after=q['free_after'],net_free_change=q['net_free_change'],results=q['results'],blocked_count=q['blocked_count'],task_remains_active=True,unique_scientific_evidence_deleted=False)
(E/'COEFFICIENT55_CLOSED_BUILD_CLEANUP_V1.json').write_bytes(json.dumps(result,indent=2).encode()+b'\n')
print(json.dumps({k:v for k,v in result.items() if k!='results'}),flush=True)
assert v.returncode in (0,3)
assert all(x.get('reason')=='Resource is absent; no deletion attempted' for x in q['results'] if x['status']=='blocked')
assert (E/'COEFFICIENT55_CURRENT_SOURCE_GATE_RECEIPT_V1.json').exists() and g('rev-parse','HEAD').decode().strip()==C
