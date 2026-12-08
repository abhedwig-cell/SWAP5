"""Preserve actual local complete energy and old public ABI bytes once."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(work):
 members={};audit=work/'energy20-coupled-canopy-contract-v1'
 for dirname,prefix in [('energy20-O0-v1','local/O0'),('energy20-O2-v1','local/O2'),('energy20-coupled-canopy-contract-v1','audit')]:
  for p in (work/dirname).rglob('*'):
   if p.is_file() and not p.name.startswith('download-'):
    assert '__pycache__' not in p.parts;members[prefix+'/'+p.relative_to(work/dirname).as_posix()]=p.read_bytes()
 for p in (ROOT/'tests/nomacro_energy20').iterdir():
  if p.is_file():members['method/'+p.name]=p.read_bytes()
 for opt in ('O0','O2'):
  component=json.loads(members['local/'+opt+'/component-v1/RESULT.json']);abi=json.loads(members['local/'+opt+'/abi-v1/RESULT.json'])
  assert component['positive_controls']==8 and component['refusal_controls']==12 and component['full_input_result_retry_controls']==20 and component['late_refusals_after_actual_soil']==3
  assert abi['old_public_cases']==10 and abi['modern_production_recompiles']==0 and abi['actual_production_source']==component['actual_source']
 source=git('rev-parse','HEAD').decode().strip();mf=dict(schema='SWAP5_ENERGY20_LOCAL_RAW01',retention_source=source,actual_production_source='e3cecc64c932606112186c80cc670f3bf37a11cb',actual_ABI_reader_source='c9944e30c92e9f24a152607074cfdd626780aeb9',role='Actual local coupled complete external and old compiled public ABI controls only; native/current admission pending, no whole application or private rollback promotion.',files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())},whole_SWAP_energy_qualified=False,canonical_admitted=False,excluded_pair_actual_selections=0)
 members['MANIFEST.json']=(json.dumps(mf,indent=2)+'\n').encode();out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=out.getvalue();assert len(body)<10*1024**2
 custody=dict(schema='SWAP5_ENERGY20_LOCAL_CUSTODY01',bytes=len(body),sha256=H(body),members=len(members),retention_source=source,whole_SWAP_energy_qualified=False,canonical_admitted=False)
 spec=importlib.util.spec_from_file_location('writer',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
 prefix='integration/nomacro-energy20/';stage=w.put_files(source,{prefix+'RAW/ENERGY20_LOCAL_CHECKPOINT01.zip':body,prefix+'LOCAL_CUSTODY01.json':(json.dumps(custody,indent=2)+'\n').encode()},'refs/heads/codex/nomacro-energy20-local-staging','Stage actual local complete soil skin leaf and old ABI evidence')
 commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',source,'-p','b202993fcd9616ef7c5c6b7646428acfd490ddf3','-m','Retain actual local full soil skin leaf external balance and old ABI evidence without whole application promotion').decode().strip()
 actual=git('cat-file','blob',commit+':'+prefix+'RAW/ENERGY20_LOCAL_CHECKPOINT01.zip');assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual)) as z:
  assert z.testzip() is None
  for n,pin in mf['files'].items():assert H(z.read(n))==pin['sha256'] and len(z.read(n))==pin['bytes']
 git('update-ref','refs/heads/codex/nomacro-energy20-data01',commit,'0'*40);result=dict(data_commit=commit,**custody);(audit/'LOCAL_CHECKPOINT_RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work.resolve())
