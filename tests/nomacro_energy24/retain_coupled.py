"""Preserve actual coupled prototype evidence, including original negative roles."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(work):
 parent='4dad240c4de6123e404ba7925aa7155b2e8d551f';known={};prefix='integration/nomacro-energy24/'
 for data,path in [('270ba9a29f8a2e01aee7e7b5a6f7811b6f806b97','integration/nomacro-energy20/RAW/ENERGY20_LOCAL_CHECKPOINT01.zip'),('a71c5b310f08c3e66dd62c5350146cb8ebf5086f','integration/nomacro-energy22/RAW/ENERGY22_COUPLED_CHECKPOINT01.zip'),(parent,prefix+'RAW/ENERGY24_LEAF_CHECKPOINT01.zip')]:
  raw=git('cat-file','blob',data+':'+path)
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   assert z.testzip() is None
   for n in z.namelist():
    if n.endswith(('.o','.mod')):known.setdefault(H(z.read(n)),dict(data=data,path=path,member=n))
 members={};external={};contexts=[]
 for opt in ('O0','O2'):
  root=work/('energy24-coupled-'+opt+'-v1')/'component';r=json.loads((root/'RESULT.json').read_bytes())
  assert r['actual_source']=='cc4551c58db606a791cdaf21d069bae173422d74' and r['status']=='FINITE_CANOPY_COUPLED_LOCAL_PASS' and r['positive_controls']==15 and r['refusal_controls']==30 and r['full_input_result_retry_controls']==45 and r['late_leaf_refusals_after_actual_soil']==15 and not r['original_Rutter_application_qualified'];contexts.append(dict(optimization=opt,actual_source=r['actual_source']))
  for p in root.iterdir():
   if not p.is_file():continue
   n='local/'+opt+'/coupled/'+p.name;b=p.read_bytes()
   if p.suffix in ('.o','.mod') and H(b) in known:external[n]=dict(bytes=len(b),sha256=H(b),retained=known[H(b)])
   else:members[n]=b
 for folder,label in [('tests/nomacro_energy24','method'),('app/soil_energy24','model'),('integration/nomacro-energy24','contract')]:
  for p in (ROOT/folder).iterdir():
   if p.is_file():members[label+'/'+p.name]=p.read_bytes()
 members['EXTERNAL_REUSED_COMPILER_BYTES.json']=(json.dumps(external,indent=2)+'\n').encode();source=git('rev-parse','HEAD').decode().strip()
 manifest=dict(schema='SWAP5_ENERGY24_COUPLED_CHECKPOINT01',retention_source=source,contexts=contexts,role='Local manufactured finite inventory controls with independent cell/skin/leaf/whole ledger, real late refusal and exact full retry. Original Rutter mapping, native state and canonical admission remain outstanding.',original_Rutter_application_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())});members['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode();out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=out.getvalue();assert len(body)<15*1024**2
 spec=importlib.util.spec_from_file_location('writer',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
 path=prefix+'RAW/ENERGY24_COUPLED_CHECKPOINT01.zip';stage=w.put_files(parent,{path:body},'refs/heads/codex/nomacro-energy24-coupled-staging','Preserve actual finite canopy coupled component raw evidence')
 commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',parent,'-p',source,'-m','Preserve finite canopy coupled local qualification without original/native promotion').decode().strip();actual=git('cat-file','blob',commit+':'+path);assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual)) as z:
  assert z.testzip() is None
  for n,pin in manifest['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
 git('update-ref','refs/heads/codex/nomacro-energy24-data01',commit,parent);result=dict(data_commit=commit,sha256=H(body),bytes=len(body),members=len(members),external_compiler_files=len(external));(work/'energy24-finite-canopy-contract-v1/COUPLED_CHECKPOINT01_RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work.resolve())
