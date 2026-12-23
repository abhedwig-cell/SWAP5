"""Preserve actual local private-byte negatives and accepted-state/poison controls."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(work):
 members={};duplicates={};known={};originals={}
 for folder,label in [('energy25-private-O2-v1','bottom1'),('energy25-private-bottom2-O2-v1','bottom2')]:
  directory=work/folder/'private';r=json.loads((directory/'RESULT.json').read_bytes());assert not r['strict_all_private_bytes_restored'] and r['accepted_physical_rollback_and_exact_retry'] and r['production_source_compiles']==r['original_legacy_compiles']==r['original_project_periods_executed']==0
  for name,q in r['observations'].items():
   if name.startswith('refuse-'):assert not q['strict_private_workspace_bytes_restored'] and q['configuration_descriptors_unchanged'] and q['accepted_physical_heat_and_private_retry_exact']
  for p in sorted(directory.rglob('*')):
   if not p.is_file():continue
   assert not p.is_symlink();n='local/'+label+'/'+p.relative_to(directory).as_posix();b=p.read_bytes();pin=H(b);originals[n]=dict(bytes=len(b),sha256=pin)
   if pin in known:duplicates[n]=dict(**originals[n],retained_member=known[pin])
   else:members[n]=b;known[pin]=n
 for folder,label in [('tests/nomacro_energy25','method'),('integration/nomacro-energy25','contract')]:
  for p in (ROOT/folder).iterdir():
   if p.is_file():members[label+'/'+p.name]=p.read_bytes()
 audit=work/'energy25-private-b1-contract-v1'
 for p in audit.iterdir():
  if p.is_file():members['audit/'+p.name]=p.read_bytes()
 members['IDENTICAL_INTERNAL_FILES.json']=(json.dumps(duplicates,indent=2)+'\n').encode();members['ORIGINAL_LOCAL_INVENTORY.json']=(json.dumps(originals,indent=2)+'\n').encode();source=git('rev-parse','HEAD').decode().strip();mf=dict(schema='SWAP5_ENERGY25_PRIVATE_B1_LOCAL_CHECKPOINT01',retention_source=source,role='Actual reachable prior accepted step. All eight original private work vectors change after a managed refusal: strict private-byte restoration is false. Public thermal/input and pending heat restoration and accepted retry remain exact. Clean visibility, finite and NaN poison give exact complete numerical outputs for top1/bottom1 and top1/bottom2. No scratch-ownership source/native/canonical promotion is inferred from this local probe.',strict_all_private_bytes_restored=False,private_workspace_ownership_not_yet_admitted=True,configuration_heap_table_values_unexercised_when_unallocated=True,original_project_periods_executed=0,canonical_admitted=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',files={n:dict(bytes=len(b),sha256=H(b)) for n,b in members.items()});members['MANIFEST.json']=(json.dumps(mf,indent=2)+'\n').encode();out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=out.getvalue();assert len(body)<30*1024**2;parent='ca6775ad150d048d024776975f32477824d0bcfe';prefix='integration/nomacro-energy25/';path=prefix+'RAW/ENERGY25_LOCAL_CHECKPOINT01.zip';spec=importlib.util.spec_from_file_location('writer',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w);stage=w.put_files(parent,{path:body},'refs/heads/codex/nomacro-energy25-local-staging','Preserve actual private B1 byte-change negative and poison-safe outputs');commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',parent,'-p',source,'-m','Preserve B1 private workspace local evidence without byte-rollback or global promotion').decode().strip();actual=git('cat-file','blob',commit+':'+path);assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual)) as z:
  assert z.testzip() is None
  for n,pin in mf['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
 git('update-ref','refs/heads/codex/nomacro-energy25-data01',commit,'0'*40);r=dict(data_commit=commit,path=path,sha256=H(body),bytes=len(body),members=len(members),original_files=len(originals),identical_files=len(duplicates));(audit/'LOCAL_CHECKPOINT01_RESULT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work.resolve())
