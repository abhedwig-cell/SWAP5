"""Preserve original native HTTP ZIPs and independently reread every member."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest();SCI='9a801a7e0fcb687f9c561612b8551f6c002a53a1'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(audit):
 members={};run=json.loads((audit/'SCI_RUN_FINAL.json').read_bytes());jobs=json.loads((audit/'SCI_JOBS_FINAL.json').read_bytes());artifacts=json.loads((audit/'SCI_HTTP_METADATA_FINAL.json').read_bytes());assert run['id']==48068971693 and run['head_sha']==SCI and run['conclusion']=='success' and len(jobs['jobs'])==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in jobs['jobs']);assert len(artifacts['artifacts'])==4;seen=set()
 for a in artifacts['artifacts']:
  aid=a['id'];body=(audit/(str(aid)+'.zip')).read_bytes();assert H(body)==a['digest'].split(':')[1] and len(body)==a['size_in_bytes'];r=json.loads((audit/('READ-'+str(aid)+'-v3.json')).read_bytes());assert r['sha256']==H(body) and r['actual_scientific_source']==SCI and r['compiler_executions']==r['model_executions']==0 and r['status']=='INDEPENDENT_ACTUAL_FINITE_RUTTER_COMPLETE_ENERGY_POSITIVE_STOCK_NATIVE_AND_B1_ROLLBACK_HTTP_PASS';seen.add((r['host'],r['optimization']))
  with zipfile.ZipFile(io.BytesIO(body)) as z:
   assert z.testzip() is None
   for n,pin in r['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
  members['audit/'+str(aid)+'.zip']=body;members['audit/READ-'+str(aid)+'-v3.json']=(audit/('READ-'+str(aid)+'-v3.json')).read_bytes()
 assert seen=={(h,o) for h in ('Windows','Ubuntu') for o in ('O0','O2')}
 for p in audit.iterdir():
  if p.is_file() and not p.name.startswith('download-') and p.suffix!='.zip':members['audit/'+p.name]=p.read_bytes()
 for folder,label in [('tests/nomacro_energy24','method'),('app/soil_energy24','model')]:
  for p in (ROOT/folder).iterdir():
   if p.is_file():members[label+'/'+p.name]=p.read_bytes()
 source=git('rev-parse','HEAD').decode().strip();mf=dict(schema='SWAP5_ENERGY24_ORIGINAL_NATIVE_RAW_V1',retention_source=source,actual_science=SCI,scientific_run=48068971693,role='Original four native HTTP artifacts and independent exact-source/100-digit inventory/native/rollback readers. Every negative/cancel/reader-setup role remains explicit. No whole SWAP or historical/global scientific equivalence is inferred.',local_evidence_data='f012a28b2741d199d83118bfee24c36b2f06b9de',files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())},whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0);members['MANIFEST.json']=(json.dumps(mf,indent=2)+'\n').encode();out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=out.getvalue();assert len(body)<99*1024**2;prefix='integration/nomacro-energy24/';parent='f012a28b2741d199d83118bfee24c36b2f06b9de';path=prefix+'RAW/ENERGY24_RAW_V1.zip';custody=dict(path=path,sha256=H(body),bytes=len(body),members=len(members),actual_science=SCI,scientific_run=48068971693,contexts=sorted(seen),local_evidence_data=parent,role='Original native evidence bytes, separate from later code admission')
 spec=importlib.util.spec_from_file_location('writer',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w);stage=w.put_files(parent,{path:body,prefix+'RAW_CUSTODY.json':(json.dumps(custody,indent=2)+'\n').encode()},'refs/heads/codex/nomacro-energy24-raw-staging','Preserve original four-context finite Rutter native raw evidence');commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',parent,'-p',source,'-m','Preserve real finite Rutter native complete energy and scoped B1 transaction evidence').decode().strip();actual=git('cat-file','blob',commit+':'+path);assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual)) as z:
  assert z.testzip() is None
  for n,pin in mf['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
 git('update-ref','refs/heads/codex/nomacro-energy24-data01',commit,parent);r=dict(data_commit=commit,**custody);(audit/'RAW_RESULT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--audit',type=Path,required=True);a=p.parse_args();retain(a.audit.resolve())
