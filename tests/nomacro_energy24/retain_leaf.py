"""Checkpoint isolated finite-water leaf; no coupled/native Rutter promotion."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(work):
 known={}
 for data,path,pin in [('270ba9a29f8a2e01aee7e7b5a6f7811b6f806b97','integration/nomacro-energy20/RAW/ENERGY20_LOCAL_CHECKPOINT01.zip','deb37fb876d90779d5d9bb6690503ede83bb4c108a59be937c5cac36aa8ab56b'),('a71c5b310f08c3e66dd62c5350146cb8ebf5086f','integration/nomacro-energy22/RAW/ENERGY22_COUPLED_CHECKPOINT01.zip','03f3d51796a114d60d13d3ef170d41799583133b0f5eb72eebeefe05a66d8204')]:
  raw=git('cat-file','blob',data+':'+path);assert H(raw)==pin
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   assert z.testzip() is None
   for name in z.namelist():
    if name.endswith(('.o','.mod')):known.setdefault(H(z.read(name)),dict(data=data,path=path,member=name))
 members={};external={};contexts=[]
 for opt in ('O0','O2'):
  root=work/('energy24-leaf-'+opt+'-v1')/'component';report=json.loads((root/'RESULT.json').read_bytes());assert report['actual_source']=='99d83428fec4a0d6d73e0a1beac996e2302cf615' and report['positive_controls']==12 and report['refusal_controls']==24 and report['full_input_result_retry_controls']==36 and report['old_compiled_dry_coupled_cases']==20 and report['old_compiled_wet_coupled_cases']==33 and not report['original_Rutter_application_qualified'];contexts.append(dict(optimization=opt,actual_source=report['actual_source']))
  for p in root.iterdir():
   if not p.is_file():continue
   name='local/'+opt+'/leaf/'+p.name;body=p.read_bytes()
   if p.suffix in ('.o','.mod') and H(body) in known:external[name]=dict(bytes=len(body),sha256=H(body),retained=known[H(body)])
   else:members[name]=body
 audit=work/'energy24-finite-canopy-contract-v1'
 for p in audit.iterdir():
  if p.is_file() and not p.name.startswith('download-'):members['audit/'+p.name]=p.read_bytes()
 for folder,label in [('tests/nomacro_energy24','method'),('app/soil_energy24','model')]:
  for p in (ROOT/folder).iterdir():
   if p.is_file():members[label+'/'+p.name]=p.read_bytes()
 members['EXTERNAL_REUSED_COMPILER_BYTES.json']=(json.dumps(external,indent=2)+'\n').encode();source=git('rev-parse','HEAD').decode().strip();mf=dict(schema='SWAP5_ENERGY24_ISOLATED_FINITE_WATER_LEAF_CHECKPOINT01',retention_source=source,contexts=contexts,role='Actual isolated finite-water leaf controls and exact old compiled dry/wet callers. No finite soil/skin coupling, original Rutter application, owned persistent state or native qualification is inferred.',files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())},original_Rutter_application_qualified=False,whole_energy24_qualified=False,whole_SWAP_energy_qualified=False,canonical_admitted=False,excluded_pair_actual_selections=0);members['MANIFEST.json']=(json.dumps(mf,indent=2)+'\n').encode();out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=out.getvalue();assert len(body)<15*1024**2;parent='47ef5c15fcaeaa23a83b6bbb6764e65f2109be44';prefix='integration/nomacro-energy24/';spec=importlib.util.spec_from_file_location('energy24_writer',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
 stage=w.put_files(parent,{prefix+'RAW/ENERGY24_LEAF_CHECKPOINT01.zip':body},'refs/heads/codex/nomacro-energy24-leaf-staging','Preserve actual finite-water leaf and old compiled caller component evidence');commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',parent,'-p',source,'-m','Preserve scoped isolated finite canopy-water heat evidence without Rutter/native promotion').decode().strip();actual=git('cat-file','blob',commit+':'+prefix+'RAW/ENERGY24_LEAF_CHECKPOINT01.zip');assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual)) as z:
  assert z.testzip() is None
  for n,pin in mf['files'].items():assert len(z.read(n))==pin['bytes'] and H(z.read(n))==pin['sha256']
 git('update-ref','refs/heads/codex/nomacro-energy24-data01',commit,'0'*40);result=dict(data_commit=commit,sha256=H(body),bytes=len(body),members=len(members),external_compiler_files=len(external));(audit/'LEAF_CHECKPOINT01_RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work.resolve())
