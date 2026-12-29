"""Retain genuine native HTTPs, independent readbacks and original source roles."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(audit):
 assert not git('status','--porcelain=v1','--untracked-files=all');api=json.loads((audit/'SCI_NATIVE_API.json').read_bytes());source=git('rev-parse','HEAD').decode().strip()
 assert api['source']=='86344ab8a8e706c87ad7eb15050e04e08f62baae' and api['run']==48118294324 and len(api['jobs'])==len(api['artifacts'])==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in api['jobs'])
 members={};readers={}
 for name in ('SCI_NATIVE_API.json','READER_ROLE_HISTORY_V1.json','QUALIFICATION_SUMMARY_V1.json'):members['audit/'+name]=(audit/name).read_bytes()
 for a in api['artifacts']:
  aid=str(a['id']);body=(audit/(aid+'.zip')).read_bytes();assert H(body)==a['digest'].split(':')[1] and len(body)==a['size_in_bytes'];members['audit/'+aid+'.zip']=body
  r=json.loads((audit/('read-'+aid+'-v3')/'RESULT.json').read_bytes());assert r['actual_science_source']==api['source'] and r['actual_reader_source']=='1a15f0319dc12c502363294ba5d8d1be6379c5a3' and r['original_HTTP_sha256']==H(body) and r['compiler_executions']==r['model_executions']==0;readers[aid]=r
  base=audit/('read-'+aid+'-v3');members['inspection/'+aid+'/RESULT.json']=(base/'RESULT.json').read_bytes()
  for case in ('application','later-harvest'):
   for p in (base/case).iterdir():
    if p.is_file() and (p.name=='APPLICATION_RESULT.json' or p.name.startswith('REFERENCE_')):members['inspection/'+aid+'/'+case+'/'+p.name]=p.read_bytes()
  for p in sorted((base/'independent-rollback').rglob('*')):
   if p.is_file():members['inspection/'+aid+'/rollback/'+p.relative_to(base/'independent-rollback').as_posix()]=p.read_bytes()
 # Preserve actual partial reader reports with their own original identities.
 for directory in sorted(audit.glob('read-*')):
  if not directory.is_dir() or directory.name.endswith('-v3'):continue
  for p in sorted(directory.glob('*/APPLICATION_RESULT.json')):members['development/'+directory.name+'/'+p.parent.name+'/'+p.name]=p.read_bytes()
 for folder,prefix in [('app/soil_energy26','component'),('tests/nomacro_energy26','method'),('integration/nomacro-energy26','contract')]:
  for p in sorted((ROOT/folder).iterdir()):
   if p.is_file():members[prefix+'/'+p.name]=p.read_bytes()
 mf=dict(schema='SWAP5_ENERGY26_GENUINE_NATIVE_COMPLETE_ENERGY_RAW_V1',retention_source=source,actual_scientific_source=api['source'],actual_scientific_run=api['run'],actual_independent_reader='1a15f0319dc12c502363294ba5d8d1be6379c5a3',native_contexts=4,original_native_jobs_all_success=True,independent_reader_contexts_all_pass=True,original_E24_objects_and_closed_E25_evidence_keep_their_own_identity=True,strict_private_B1_workspace_restored=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in members.items()})
 members['MANIFEST.json']=(json.dumps(mf,indent=2)+'\n').encode();buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=buf.getvalue();prefix='integration/nomacro-energy26/RAW/ENERGY26_RAW_V1.zip';size=40*1024**2;parts={prefix+'.part'+str(i//size).zfill(3):body[i:i+size] for i in range(0,len(body),size)}
 index=dict(schema='SWAP5_EXACT_ZIP_BYTE_PARTS_V1',bytes=len(body),sha256=H(body),parts=[dict(path=n,bytes=len(b),sha256=H(b)) for n,b in parts.items()]);files={**parts,prefix+'.parts.json':(json.dumps(index,indent=2)+'\n').encode()};parent='74b6deea460f09edd55a39263d12105db0833858'
 spec=importlib.util.spec_from_file_location('writer',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w);stage=w.put_files(parent,files,'refs/heads/codex/nomacro-energy26-native-staging','Preserve exact native HTTP artifact byte parts and independent full energy readers')
 commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',parent,'-p',source,'-m','Retain genuine four-context crop-loss energy native artifacts and independent readers without global promotion').decode().strip();actual=b''.join(git('cat-file','blob',commit+':'+p['path']) for p in index['parts']);assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual)) as z:
  assert z.testzip() is None
  for n,pin in mf['files'].items():b=z.read(n);assert H(b)==pin['sha256'] and len(b)==pin['bytes']
 git('update-ref','refs/heads/codex/nomacro-energy26-data01',commit,parent);result=dict(data_commit=commit,index=prefix+'.parts.json',bytes=len(body),sha256=H(body),parts=index['parts'],members=len(members),actual_science=api['source'],actual_independent_reader=mf['actual_independent_reader'],canonical_admitted=False)
 (audit/'RETAINED_NATIVE_V1.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--audit',type=Path,required=True);a=p.parse_args();retain(a.audit.resolve())
