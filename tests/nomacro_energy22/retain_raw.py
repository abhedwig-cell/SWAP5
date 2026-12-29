"""Preserve all original native E22 HTTP bytes with identities and roles."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(work):
 audit=work/'energy22-wet-canopy-contract-v1';source=git('rev-parse','HEAD').decode().strip();parent='d0087e6374da26da8e8372b8481ccb569fb1a0e0';prefix='integration/nomacro-energy22/'
 old=git('cat-file','blob',parent+':'+prefix+'RAW/ENERGY22_LOCAL_CHECKPOINT01.zip');assert H(old)=='71530f99ded9b37fd9b291006dd5972c3eaac9c058addb177e3e7b4ee377ffa3'
 with zipfile.ZipFile(io.BytesIO(old)) as z:
  assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
  for n,pin in mf['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
 run=json.loads((audit/'SCI_RUN_FINAL.json').read_bytes());jobs=json.loads((audit/'SCI_JOBS_FINAL.json').read_bytes())['jobs'];artifacts=json.loads((audit/'SCI_HTTP_METADATA_FINAL.json').read_bytes())['artifacts'];assert run['id']==48043233104 and run['head_sha']=='15243a18e8e653907068ecd36c6ac343b697fb23' and run['status']=='completed' and run['conclusion']=='success';assert len(jobs)==len(artifacts)==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in jobs)
 members={}
 for p in audit.iterdir():
  if p.is_file() and not p.name.startswith('download-'):members['audit/'+p.name]=p.read_bytes()
 for p in (ROOT/'tests/nomacro_energy22').iterdir():
  if p.is_file():members['method/'+p.name]=p.read_bytes()
 seen=set()
 for a in artifacts:
  assert a['workflow_run']['id']==run['id'] and a['workflow_run']['head_sha']==run['head_sha'];aid=a['id'];assert H(members['audit/'+str(aid)+'.zip'])==a['digest'].removeprefix('sha256:')
  q=json.loads(members['audit/READ_HTTP_'+str(aid)+'.json']);assert q['status']=='INDEPENDENT_ORIGINAL_NATIVE_INSTANTANEOUS_WET_CROP_COMPLETE_ENERGY_ROLLBACK_HTTP_PASS' and q['actual_scientific_source']==run['head_sha'] and q['managed_refusals']==10 and q['actual_late_leaf_refusals']==2 and q['actual_wet_coupled_refusals']==24 and q['model_executions']==q['compiler_executions']==0;seen.add((q['host'],q['optimization']))
 assert seen=={(host,opt) for host in ('Windows','Ubuntu') for opt in ('O0','O2')}
 local=dict(data=parent,path=prefix+'RAW/ENERGY22_LOCAL_CHECKPOINT01.zip',sha256=H(old),all_member_bytes_verified=True)
 mf=dict(schema='SWAP5_ENERGY22_ORIGINAL_NATIVE_RAW_V1',retention_source=source,original_scientific_source=run['head_sha'],original_scientific_run=run['id'],local_checkpoint=local,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())},whole_original_Gash_application_qualified=False,whole_crop_energy_qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);members['MANIFEST.json']=(json.dumps(mf,indent=2)+'\n').encode();out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=out.getvalue();assert len(body)<90*1024**2;custody=dict(sha256=H(body),bytes=len(body),members=len(members),original_scientific_source=run['head_sha'],original_scientific_run=run['id'],local_checkpoint=local,whole_SWAP_energy_qualified=False)
 spec=importlib.util.spec_from_file_location('writer22native',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
 stage=w.put_files(parent,{prefix+'RAW/ENERGY22_RAW_V1.zip':body,prefix+'RAW_CUSTODY.json':(json.dumps(custody,indent=2)+'\n').encode()},'refs/heads/codex/nomacro-energy22-raw-staging','Preserve original native wet crop energy and scoped B1 transaction HTTPs')
 commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',parent,'-p',source,'-m','Preserve E22 instantaneous wet Braden science; global and Gash application scope unqualified').decode().strip();actual=git('cat-file','blob',commit+':'+prefix+'RAW/ENERGY22_RAW_V1.zip');assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual)) as z:
  assert z.testzip() is None
  for n,pin in mf['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
 git('update-ref','refs/heads/codex/nomacro-energy22-data01',commit,parent);result=dict(data_commit=commit,**custody);(audit/'RAW_RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work.resolve())
