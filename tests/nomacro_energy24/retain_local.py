"""Preserve actual local finite-water science, original failures and exact reusable bytes."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(work):
 parent='91b346a0832528cd625ccfbc23d89e26ebc15223';prefix='integration/nomacro-energy24/';known={}
 for data,path in [('d2ec304d472c2ff7ca1b18a2c4959e8af7fbc048','integration/nomacro-energy09/RAW/ENERGY09_RAW_V1.zip'),('4dad240c4de6123e404ba7925aa7155b2e8d551f',prefix+'RAW/ENERGY24_LEAF_CHECKPOINT01.zip'),(parent,prefix+'RAW/ENERGY24_COUPLED_CHECKPOINT01.zip')]:
  raw=git('cat-file','blob',data+':'+path)
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   assert z.testzip() is None
   for n in z.namelist():
    b=z.read(n);known.setdefault(H(b),dict(data=data,path=path,member=n,bytes=len(b)))
 roots=[('energy24-compat-'+o+'-v1','compat/'+o) for o in ('O0','O2')]+[('energy24-state-'+o+'-v1','state/'+o) for o in ('O0','O2')]+[('energy24-routing-'+o+'-v1','routing/'+o) for o in ('O0','O2')]+[('energy24-rutter-O2-v1','rutter/v1-negative'),('energy24-rutter-O2-v2','rutter/v2-steady'),('energy24-rutter-native-O2-v1','rutter/native-fill-drain'),('energy24-rollback-O2-v1','rollback/O2')]
 members={};external={};duplicates={};local={};inventory={}
 for folder,label in roots:
  directory=work/folder;assert directory.is_dir()
  for p in sorted(directory.rglob('*')):
   if not p.is_file():continue
   assert not p.is_symlink();n='local/'+label+'/'+p.relative_to(directory).as_posix();b=p.read_bytes();pin=H(b);inventory[n]=dict(bytes=len(b),sha256=pin)
   if pin in known:external[n]=dict(**inventory[n],retained=known[pin])
   elif pin in local:duplicates[n]=dict(**inventory[n],retained_member=local[pin])
   else:members[n]=b;local[pin]=n
 for folder,label in [('tests/nomacro_energy24','method'),('app/soil_energy24','model'),('integration/nomacro-energy24','contract')]:
  for p in (ROOT/folder).iterdir():
   if p.is_file():members[label+'/'+p.name]=p.read_bytes()
 audit=work/'energy24-finite-canopy-contract-v1'
 for p in audit.iterdir():
  if p.is_file() and not p.name.startswith('download-'):members['audit/'+p.name]=p.read_bytes()
 for n,o in [('EXTERNAL_REUSED_FILES.json',external),('IDENTICAL_INTERNAL_FILES.json',duplicates),('ORIGINAL_LOCAL_INVENTORY.json',inventory)]:members[n]=(json.dumps(o,indent=2)+'\n').encode()
 # All physical input/provider/parent/output identities remain recoverable;
 # original failed/reader-only roles are explicit, never promoted to science.
 roles=dict(initial_actual_Rutter_v1='DOMAIN2401 on first emerged step after one accepted dormant day: instantaneous-only aintc equality remained. Original negative outputs/checkpoint retained.',corrected_actual_Rutter_v2='Three new actual days,1443 steps,609 stored-water steps; independent complete energy PASS. Not a positive-stock native continuation claim.',native_fill_drain='Three new actual days,1226 steps plus one cold day318 steps. Positive original stock0.00035cm/T13.392570976234554 recovered; full result.end/macro.bin and complete physical suffix exact.',first_native_reader='6d160a31f8: cold model execution completed; reader-only activity assertion refused because it counted rain inflow but omitted actual evaporation from prior stored water. No numerical failure. Corrected reader c832ddaccc reads the same physical cold bytes without reexecution.',rollback='Two controlled positives and three real post-B1 refusals; two late leaves; complete thermal/input/pending-heat preservation and accepted heat exact retry. Manufactured stock witness, not original integral in this fixture.',routing='Per O0/O2 sixteen literal-original Rutter controls: seven original unclosed negative roles retained, nine original closed outputs exact, named correction all16 closed.')
 source=git('rev-parse','HEAD').decode().strip();mf=dict(schema='SWAP5_ENERGY24_LOCAL_CHECKPOINT01',retention_source=source,roles=roles,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())},whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0);members['MANIFEST.json']=(json.dumps(mf,indent=2)+'\n').encode();out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=out.getvalue();assert len(body)<200*1024**2
 spec=importlib.util.spec_from_file_location('writer',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w);path=prefix+'RAW/ENERGY24_LOCAL_CHECKPOINT01.zip';stage=w.put_files(parent,{path:body},'refs/heads/codex/nomacro-energy24-local-staging','Preserve actual local finite-water native and negative evidence')
 commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',parent,'-p',source,'-m','Preserve finite canopy local application native real B1 rollback and literal-original negatives').decode().strip();actual=git('cat-file','blob',commit+':'+path);assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual)) as z:
  assert z.testzip() is None
  for n,pin in mf['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
 git('update-ref','refs/heads/codex/nomacro-energy24-data01',commit,parent);r=dict(data_commit=commit,path=path,sha256=H(body),bytes=len(body),members=len(members),original_files=len(inventory),external_reused_files=len(external),internal_identical_files=len(duplicates));(audit/'LOCAL_CHECKPOINT01_RESULT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work.resolve())
