"""Preserve actual original-operator delivery, negative roles and old caller relink."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(work):
 assert not git('status','--porcelain=v1','--untracked-files=all');base=work/'energy26-original-delivery-O2-v1';r=json.loads((base/'delivery/RESULT.json').read_bytes());abi=json.loads((base/'relinked/RESULT.json').read_bytes());assert r['actual_source']=='0bcae88c556846ecd7fb95077670e623e869cdfe' and r['expected_fail_closed_controls']==2 and r['accepted_event_controls']==5 and not r['full_original_application_qualified'] and abi['actual_new_module_producer']==r['actual_source'] and abi['all_complete_old_stdout_and_semantic_owner_native_bytes_exact'] and abi['new_Fortran_compiles']==0
 members={};inventory={};duplicates={};known={}
 for p in sorted(base.rglob('*')):
  if not p.is_file():continue
  assert not p.is_symlink();n='local/'+p.relative_to(base).as_posix();b=p.read_bytes();pin=H(b);inventory[n]=dict(bytes=len(b),sha256=pin)
  if pin in known:duplicates[n]=dict(**inventory[n],retained_member=known[pin])
  else:members[n]=b;known[pin]=n
 for folder,prefix in [('app/soil_energy26','component'),('tests/nomacro_energy26','method'),('integration/nomacro-energy26','contract')]:
  for p in (ROOT/folder).iterdir():
   if p.is_file():members[prefix+'/'+p.name]=p.read_bytes()
 for p in (work/'energy26-capacity-event-contract-v1').iterdir():
  if p.is_file():members['audit/'+p.name]=p.read_bytes()
 members['ORIGINAL_LOCAL_INVENTORY.json']=(json.dumps(inventory,indent=2)+'\n').encode();members['IDENTICAL_INTERNAL_FILES.json']=(json.dumps(duplicates,indent=2)+'\n').encode();source=git('rev-parse','HEAD').decode().strip();mf=dict(schema='SWAP5_ENERGY26_ORIGINAL_OPERATOR_DELIVERY_CHECKPOINT01',retention_source=source,actual_delivery_unit_producer=r['actual_source'],actual_compatibility_link_method=abi['actual_link_method_source'],role='Actual original scalar interception2/3, integral4 and reset_crop through new heat-event witnesses, explicit LIQUID_EXPORT and seeded admitted heat state. Preserve both genuine fail-closed negative runs, partial staged-but-unaccepted record and absence of accepted native/event outputs. Reuse actual old compiled callers for complete output/snapshot/native compatibility. No B1 step, model period or full original-application qualification.',full_original_application_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in members.items()});members['MANIFEST.json']=(json.dumps(mf,indent=2)+'\n').encode();buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=buf.getvalue();assert len(body)<30*1024**2;parent='7eb2b91cacbcd5775dc36777bc527c23b4d34f6b';path='integration/nomacro-energy26/RAW/ENERGY26_DELIVERY_CHECKPOINT01.zip';spec=importlib.util.spec_from_file_location('writer',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w);stage=w.put_files(parent,{path:body},'refs/heads/codex/nomacro-energy26-delivery-staging','Preserve actual original operator delivery and fail-closed roles');commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',parent,'-p',source,'-m','Retain scalar original-operator and compiled-client delivery proof without full-application promotion').decode().strip();actual=git('cat-file','blob',commit+':'+path);assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual)) as z:
  assert z.testzip() is None
  for n,pin in mf['files'].items():b=z.read(n);assert H(b)==pin['sha256'] and len(b)==pin['bytes']
 git('update-ref','refs/heads/codex/nomacro-energy26-data01',commit,parent);r=dict(data_commit=commit,path=path,sha256=H(body),bytes=len(body),members=len(members),original_files=len(inventory),identical_files=len(duplicates),actual_delivery_source=r['actual_source'],full_original_application_qualified=False);(work/'energy26-capacity-event-contract-v1/DELIVERY_CHECKPOINT_RESULT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work)
