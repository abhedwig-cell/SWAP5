"""Preserve actual coupled controls, retaining reused compiler bytes by identity."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(work):
 parent='17601cbcd99064954c38ff1ce6e0759abf7d781e';prefix='integration/nomacro-energy22/';known={}
 for data,path in [(parent,prefix+'RAW/ENERGY22_COMPONENT_CHECKPOINT01.zip'),('270ba9a29f8a2e01aee7e7b5a6f7811b6f806b97','integration/nomacro-energy20/RAW/ENERGY20_LOCAL_CHECKPOINT01.zip')]:
  raw=git('cat-file','blob',data+':'+path)
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   assert z.testzip() is None
   for n in z.namelist():
    if n.endswith(('.o','.mod')):known.setdefault(H(z.read(n)),dict(data=data,path=path,member=n))
 files={};external={};contexts=[]
 for opt in ('O0','O2'):
  root=work/('energy22-coupled-'+opt+'-v1')/'probe';q=json.loads((root/'RESULT.json').read_bytes())
  assert q['actual_source']=='85e9215c112a30aea2ebf7242f290da3c96b4fdd' and q['positive_controls']==9 and q['refusal_controls']==24 and q['full_input_result_retry_controls']==33 and q['old_compiled_coupled_cases']==20
  contexts.append(dict(optimization=opt,actual_source=q['actual_source']))
  for p in root.iterdir():
   if not p.is_file():continue
   n='local/'+opt+'/coupled/'+p.name;b=p.read_bytes()
   if p.suffix in ('.o','.mod') and H(b) in known:external[n]=dict(sha256=H(b),bytes=len(b),retained=known[H(b)])
   else:files[n]=b
 files['EXTERNAL_REUSED_COMPILER_BYTES.json']=(json.dumps(external,indent=2)+'\n').encode()
 manifest=dict(role='Actual one-soil/skin wet-leaf component controls; no original wet project/native or global qualification',contexts=contexts,retention_source=git('rev-parse','HEAD').decode().strip(),files={n:dict(sha256=H(b),bytes=len(b)) for n,b in files.items()},whole_energy22_qualified=False,whole_SWAP_energy_qualified=False,canonical_admitted=False,excluded_pair_actual_selections=0)
 files['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode();out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(files.items()):z.writestr(n,b)
 body=out.getvalue();spec=importlib.util.spec_from_file_location('writer22',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
 stage=w.put_files(parent,{prefix+'RAW/ENERGY22_COUPLED_CHECKPOINT01.zip':body},'refs/heads/codex/nomacro-energy22-coupled-staging','Preserve actual coupled wet-leaf independent energy and rollback controls')
 commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',parent,'-p',manifest['retention_source'],'-m','Preserve scoped actual E22 coupled component evidence').decode().strip();actual=git('cat-file','blob',commit+':'+prefix+'RAW/ENERGY22_COUPLED_CHECKPOINT01.zip');assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual)) as z:
  assert z.testzip() is None
  for n,pin in manifest['files'].items():assert H(z.read(n))==pin['sha256'] and len(z.read(n))==pin['bytes']
 git('update-ref','refs/heads/codex/nomacro-energy22-data01',commit,parent);result=dict(data_commit=commit,sha256=H(body),bytes=len(body),members=len(files),external_compiler_files=len(external));(work/'energy22-wet-canopy-contract-v1/COUPLED_CHECKPOINT01_RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work.resolve())
