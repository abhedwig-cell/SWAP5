"""Keep actual local leaf/original/ABI bytes and negative reader roles once."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(work):
 members={};audit=work/'energy19-canopy-contract-v1'
 for dirname,prefix in [('energy19-O0-v1','local/O0'),('energy19-O2-v1','local/O2'),('energy19-canopy-contract-v1','audit')]:
  for p in (work/dirname).rglob('*'):
   if p.is_file() and not p.name.startswith('download-'):
    assert '__pycache__' not in p.parts;members[prefix+'/'+p.relative_to(work/dirname).as_posix()]=p.read_bytes()
 for p in (ROOT/'tests/nomacro_energy19').iterdir():
  if p.is_file():members['method/'+p.name]=p.read_bytes()
 for opt in ('O0','O2'):
  leaf=json.loads(members['local/'+opt+'/leaf-v1/RESULT.json']);meteo=json.loads(members['local/'+opt+'/meteo-v1/INDEPENDENT_RECOVERY_RESULT.json'])
  assert leaf['positive_controls']==5 and leaf['refusal_controls']==15 and leaf['full_input_result_retry_controls']==20
  assert meteo['original_comparisons']==5 and meteo['old_compiled_caller_cases']==10 and meteo['compiler_executions_by_recovery']==0
 source=git('rev-parse','HEAD').decode().strip();mf=dict(schema='SWAP5_ENERGY19_LOCAL_RAW01',retention_source=source,leaf_source='7845cf7cdadfe45db98c3182dcde4ec3230eb2e3',meteo_source='94c99bfbc7102007a3a2fc5476f0dcb67f44ca03',meteo_reader='55e18a8144ce1bbc91ae6f070f982d95176a6234',role='Local only; preserve initial zero-radiation reader failure and exact completed cases. Native/current admission pending.',files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())},whole_SWAP_energy_qualified=False,canonical_admitted=False,excluded_pair_actual_selections=0)
 members['MANIFEST.json']=(json.dumps(mf,indent=2)+'\n').encode();out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=out.getvalue();assert len(body)<10*1024**2
 custody=dict(schema='SWAP5_ENERGY19_LOCAL_CUSTODY01',bytes=len(body),sha256=H(body),members=len(members),retention_source=source,whole_SWAP_energy_qualified=False,canonical_admitted=False)
 spec=importlib.util.spec_from_file_location('writer',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
 prefix='integration/nomacro-energy19/';stage=w.put_files(source,{prefix+'RAW/ENERGY19_LOCAL_CHECKPOINT01.zip':body,prefix+'LOCAL_CUSTODY01.json':(json.dumps(custody,indent=2)+'\n').encode()},'refs/heads/codex/nomacro-energy19-local-staging','Stage actual local canopy ownership and original ABI evidence')
 commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',source,'-p','38ba72ce0d6c753a3a641d490970ddff5dd85ba6','-m','Retain local canopy leaf and original source ABI evidence without whole-energy promotion').decode().strip()
 actual=git('cat-file','blob',commit+':'+prefix+'RAW/ENERGY19_LOCAL_CHECKPOINT01.zip');assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual)) as z:
  assert z.testzip() is None
  for n,pin in mf['files'].items():assert H(z.read(n))==pin['sha256'] and len(z.read(n))==pin['bytes']
 git('update-ref','refs/heads/codex/nomacro-energy19-data01',commit,'0'*40);result=dict(data_commit=commit,**custody);(audit/'LOCAL_CHECKPOINT_RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work.resolve())
