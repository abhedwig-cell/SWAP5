"""Preserve actual small phase component originals, failures and native HTTP once."""
import argparse,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy13.retain_raw import put_files
PARENT='a266c28654b2862aae23e5080c60086594328ad3'
SCI='4d8031d18006d3b32f507fb6a5fd31791dec02d9'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(audit,o0,o2):
 assert not git('status','--porcelain=v1','--untracked-files=all')
 api=json.loads((audit/'SCI_NATIVE_API.json').read_bytes());assert api['source']==SCI and api['run']==48197651867
 assert len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs'])
 for q in api['artifacts']:
  b=(audit/'http'/(str(q['id'])+'.zip')).read_bytes();assert H(b)==q['digest'].split(':')[1] and len(b)==q['size_in_bytes']
  r=json.loads((audit/('HTTP_READ_'+str(q['id'])+'_V1.json')).read_bytes());assert r['status']=='ORIGINAL_NATIVE_HTTP_PURE_WATER_PHASE_INVERSE_INDEPENDENT_BALANCES_AND_REAL_REFUSAL_RETRY_PASS' and r['actual_scientific_source']==SCI
 members={}
 for label,folder in [('audit',audit),('local-O0',o0),('local-O2',o2),('method',ROOT/'tests/nomacro_energy31'),('contract',ROOT/'integration/nomacro-energy31')]:
  for p in sorted(folder.rglob('*')):
   if p.is_file():assert '__pycache__' not in p.parts;members[label+'/'+p.relative_to(folder).as_posix()]=p.read_bytes()
 for name in ['mod_phase_energy13.f90','mod_pure_water_phase31.f90']:members['production/'+name]=(ROOT/'src/process'/name).read_bytes()
 mf=dict(schema='SWAP5_ENERGY31_CLOSED_BULK_PURE_WATER_ORIGINAL_RAW_V1',original_scientific_source=SCI,original_scientific_run=api['run'],actual_storage_source=git('rev-parse','HEAD').decode().strip(),local_actual_compiled_source='991514248fe08ae8d825d3df0ed63043b6e56d5c',closed_E30_original_data=PARENT,old_model_periods_repeated=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())});members['MANIFEST.json']=(json.dumps(mf,indent=2)+'\n').encode();out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=out.getvalue();assert len(body)<8*1024**2;path='integration/nomacro-energy31/RAW/ENERGY31_RAW_V1.zip'
 stage=put_files(PARENT,{path:body},'refs/heads/codex/nomacro-energy31-raw-staging','Preserve small actual phase caloric inverse science and original native HTTP')
 commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',PARENT,'-p',git('rev-parse','HEAD').decode().strip(),'-m','Retain Energy31 original closed phase model, native and actual local raw roles').decode().strip()
 actual=git('cat-file','blob',commit+':'+path);assert actual==body;z=zipfile.ZipFile(io.BytesIO(actual));assert z.testzip() is None
 for n,p in mf['files'].items():b=z.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
 git('update-ref','refs/heads/codex/nomacro-energy31-data01',commit,'0'*40)
 result=dict(data_commit=commit,path=path,sha256=H(body),bytes=len(body),members=len(members),all_original_actual_Git_bytes_verified=True,old_model_periods_repeated=0);(audit/'RAW_CUSTODY_RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--audit',type=pathlib.Path,required=True);p.add_argument('--O0',type=pathlib.Path,required=True);p.add_argument('--O2',type=pathlib.Path,required=True);a=p.parse_args();retain(a.audit,a.O0,a.O2)
