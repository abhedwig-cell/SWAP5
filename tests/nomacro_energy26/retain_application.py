"""Preserve actual local application, current B1 refusal and original failures."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(work):
 assert not git('status','--porcelain=v1','--untracked-files=all');base=work/'energy26-application-O2-v1'
 results={n:json.loads((base/n/'APPLICATION_RESULT.json').read_bytes()) for n in ('application-v2','later-harvest')}
 assert all(r['status']=='LOCAL_COMPLETE_ENERGY_WITH_ORIGINAL_CROP_LOSS_AND_NATIVE_COLD_PASS' and r['actual_binary_source']=='8c7600965ad232fb954181cf31c932d43acdc771' for r in results.values())
 assert [e['kind'] for e in results['later-harvest']['reports']['full']['events']]==[1,2]
 rollback=json.loads((base/'rollback/RESULT.json').read_bytes());fresh=json.loads((base/'rollback/fresh-energy/RESULT.json').read_bytes())
 assert rollback['complete_semantic_export_owner_refusal_bytes']==204 and not rollback['strict_private_B1_workspace_restored'] and fresh['frames']==68 and fresh['maximum_whole']<=1e-9
 members={};inventory={};duplicates={};known={}
 for p in sorted(base.rglob('*')):
  if not p.is_file():continue
  assert not p.is_symlink();n='local/'+p.relative_to(base).as_posix();body=p.read_bytes();pin=H(body);inventory[n]=dict(bytes=len(body),sha256=pin)
  if pin in known:duplicates[n]=dict(**inventory[n],retained_member=known[pin])
  else:members[n]=body;known[pin]=n
 for folder,prefix in [('app/soil_energy26','component'),('tests/nomacro_energy26','method'),('integration/nomacro-energy26','contract')]:
  for p in sorted((ROOT/folder).iterdir()):
   if p.is_file():members[prefix+'/'+p.name]=p.read_bytes()
 for name in ('APPLICATION_ROLE_HISTORY_V1.json','STORAGE_OPERATOR_RECEIPT_20261208.json'):
  members['audit/'+name]=(work/'energy26-capacity-event-contract-v1'/name).read_bytes()
 members['ORIGINAL_LOCAL_INVENTORY.json']=(json.dumps(inventory,indent=2)+'\n').encode();members['IDENTICAL_INTERNAL_FILES.json']=(json.dumps(duplicates,indent=2)+'\n').encode();source=git('rev-parse','HEAD').decode().strip()
 mf=dict(schema='SWAP5_ENERGY26_LOCAL_APPLICATION_CHECKPOINT01',retention_source=source,actual_application_binary_producer='8c7600965ad232fb954181cf31c932d43acdc771',actual_current_B1_fixture_producer='32422bd81400f6ef78b3cbc320164fe0f8641d24',role='Actual new combined capacity/harvest and separate capacity/later-harvest periods, positive and bare native cold, complete independent local and endpoint energy, actual original source operators, current204-byte export owner refusal preservation, strict private B1 byte restoration FALSE, exact retry and poison-safe outputs. Preserve failed first application and all original process/refusal files. Early uncommitted readers and unchanged before-commit local metadata are development snapshots, not admission authority.',results=results,rollback_fresh_frames=68,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in members.items()})
 members['MANIFEST.json']=(json.dumps(mf,indent=2)+'\n').encode();buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=buf.getvalue();assert len(body)<60*1024**2
 parent='2f9b4f0de1984ee5e7ee54bb3e301ff04b4dd18f';path='integration/nomacro-energy26/RAW/ENERGY26_LOCAL_APPLICATION_CHECKPOINT01.zip';spec=importlib.util.spec_from_file_location('writer',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
 stage=w.put_files(parent,{path:body},'refs/heads/codex/nomacro-energy26-application-staging','Preserve actual local crop-loss application and complete current heat-owner refusal evidence')
 commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',parent,'-p',source,'-m','Retain full local crop-loss energy native continuation and original failure roles without general science promotion').decode().strip();actual=git('cat-file','blob',commit+':'+path);assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual)) as z:
  assert z.testzip() is None
  for n,pin in mf['files'].items():b=z.read(n);assert H(b)==pin['sha256'] and len(b)==pin['bytes']
 git('update-ref','refs/heads/codex/nomacro-energy26-data01',commit,parent)
 result=dict(data_commit=commit,path=path,sha256=H(body),bytes=len(body),members=len(members),original_files=len(inventory),identical_files=len(duplicates),actual_application_source=mf['actual_application_binary_producer'],canonical_admitted=False)
 (work/'energy26-capacity-event-contract-v1/APPLICATION_CHECKPOINT_RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work)
