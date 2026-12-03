"""Index official current-reader control artifacts without repacking."""
from pathlib import Path,PurePosixPath
import hashlib,json,zipfile,subprocess
E=Path(__file__).parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');SHA=lambda b:hashlib.sha256(b).hexdigest();mapping={};summary=[]
api=E/'TILLAGE48_CURRENT_CONTROLS_ARTIFACTS_ORIGINAL_API_V1.json';official=json.loads(api.read_bytes())['artifacts'];assert len(official)==14
for a in official:
 stem=f"TILLAGE48_UBUNTU_CURRENT_CONTROLS_{a['id']}_ORIGINAL_ARTIFACT_V1";path=E/(stem+'.zip');raw=path.read_bytes();assert SHA(raw)==a['digest'].removeprefix('sha256:') and len(raw)==a['size_in_bytes']
 members={}
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
  for name in z.namelist():
   p=PurePosixPath(name);assert not p.is_absolute() and '..' not in p.parts and ':' not in name
   body=z.read(name);members[name]=dict(bytes=len(body),sha256=SHA(body))
  q=json.loads(z.read('RESULT.json'));assert q['status']=='CURRENT48_PORTABLE_COMPILED_PUBLIC_AND_EARLY_PREFLIGHT_CONTEXTS_PASS' and q['actual_observer_source']==z.read('actual-source.txt').decode().strip()=='c8e258394b2535ca6b9af3703fdefabfdd23024e'
  assert q['full_qualified_periods_reexecuted']==0 and q['original_SOURCE_BUILD_or_native_rebound'] is False
  for c in q['contexts']:
   assert c['compiled']['physical_model_days']==0 and c['preflight']['physical_model_days']==0 and not c['preflight']['model_process_attempts'] and not c['preflight']['model_prepare_attempts']
   assert c['public']['public_endpoints']==4 and c['public']['discard_no_state_advance'] and c['public']['replay_exact'] and c['public']['recovered_following_day_exact']
   assert all(v['ready']==v['role'].startswith('genuine') for v in c['compiled']['controls'])
  counts={k:q[k] for k in ('compiled_native_refusals','compiled_genuine_controls','public_interface_endpoints','early_whole_public_refusals')}
  summary.append(dict(artifact_id=a['id'],seed=q['seed'],optimization=q['optimization'],contexts=len(q['contexts']),**counts))
 record=dict(archive=path.name,bytes=len(raw),sha256=SHA(raw),parts=[dict(file=path.name,bytes=len(raw),sha256=SHA(raw))],members=members,artifact_id=a['id'],original_artifact_name=a['name'],original_API_digest=a['digest'],original_API_snapshot=api.name,original_API_snapshot_sha256=SHA(api.read_bytes()),run_id=47011490292,actual_source=q['actual_observer_source'],actual_tree=z.read('actual-tree.txt').decode().strip() if False else subprocess.check_output(['git','rev-parse',q['actual_observer_source']+'^{tree}'],cwd=R,text=True).strip(),platform='Ubuntu',optimization=q['optimization'],seed=q['seed'],role='UNTOUCHED_ORIGINAL_CURRENT_READER_COMPILED_PUBLIC_AND_EARLY_REFUSAL_CONTROLS',official_original_zip_not_repacked=True,original_paths_or_SOURCE_BUILD_native_not_rebound=True,canonical_admission=False,counts=counts,contexts=len(q['contexts']))
 out=E/(stem+'.json');assert not out.exists();out.write_text(json.dumps(record,indent=2)+'\n');prefix='integration/f-ci/nomacro-complete01/';mapping[prefix+out.name]=str(out);mapping[prefix+path.name]=str(path);d=E/(stem+'_DOWNLOAD.json');mapping[prefix+d.name]=str(d)
 print('ORIGINAL_CURRENT_CONTROLS_INDEXED',a['id'],len(q['contexts']),counts,flush=True)
assert sum(v['contexts'] for v in summary)==42
s=dict(status='ALL14_ORIGINAL_CURRENT_CONTROL_ARTIFACTS_EXACT_OFFICIAL_DIGEST_CRC_MEMBER_INDEX_PASS_NOT_ADMITTED',artifacts=summary,contexts=42,counts={k:sum(v[k] for v in summary) for k in counts},qualified_full_periods_reexecuted=0)
out=E/'TILLAGE48_CURRENT_PORTABLE_CONTROLS_ORIGINAL_ARTIFACT_CUSTODY_V1.json';out.write_text(json.dumps(s,indent=2)+'\n')
for p in (api,out,E/'TILLAGE48_CURRENT_CONTROLS_JOBS_ORIGINAL_API_V3.json',E/'TILLAGE48_CURRENT_CONTROLS_RUN_TERMINAL_ORIGINAL_API_V1.json',Path(__file__)):mapping['integration/f-ci/nomacro-complete01/'+p.name.replace('tillage48-preserve-current-control-artifacts-v1.py','TILLAGE48_CURRENT_CONTROL_ARTIFACT_CUSTODY_METHOD_V1.py')]=str(p)
(E/'TILLAGE48_CURRENT_PORTABLE_CONTROL_ARTIFACTS_DATA_MANIFEST_V1.json').write_text(json.dumps(mapping,indent=2)+'\n');print(s['counts'])
