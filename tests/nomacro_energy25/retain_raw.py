"""Preserve original native HTTP bytes, exact inspections and negative roles."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(audit):
 assert not git('status','--porcelain=v1','--untracked-files=all');source=git('rev-parse','HEAD').decode().strip();api=json.loads((audit/'SCI_NATIVE_API.json').read_bytes());assert len(api['jobs'])==len(api['artifacts'])==4 and all(j['status']=='completed' and j['conclusion']=='success' for j in api['jobs'])
 members={};rows=[]
 for a in api['artifacts']:
  aid=a['id'];body=(audit/'http'/(str(aid)+'.zip')).read_bytes();assert H(body)==a['digest'].split(':')[1] and len(body)==a['size_in_bytes'];members['audit/'+str(aid)+'.zip']=body
  report=json.loads((audit/('inspection-'+str(aid)+'-v2')/'RESULT.json').read_bytes());assert report['status']=='ORIGINAL_NATIVE_HTTP_PRIVATE_STATE_AND_FRESH_ENERGY_READ_PASS' and report['actual_science_source']==api['source'] and not report['strict_all_private_workspace_bytes_restored'] and report['bounded_scratch_overwrite_ownership_demonstrated'];rows.append(report)
  for p in (audit/('inspection-'+str(aid)+'-v2')).rglob('*'):
   if p.is_file():members['inspection/'+str(aid)+'/'+p.relative_to(audit/('inspection-'+str(aid)+'-v2')).as_posix()]=p.read_bytes()
 assert {(r['compiler_sha256'],r['optimization']) for r in rows}=={(p,o) for p in ('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e') for o in ('O0','O2')}
 for p in audit.iterdir():
  if p.is_file() and not p.name.startswith('download-'):members['audit/'+p.name]=p.read_bytes()
 for p in (audit/'native-object-visibility-v1').rglob('*'):
  if p.is_file():members['visibility/'+p.relative_to(audit/'native-object-visibility-v1').as_posix()]=p.read_bytes()
 for folder,prefix in [('tests/nomacro_energy25','method'),('integration/nomacro-energy25','contract')]:
  for p in (ROOT/folder).iterdir():
   if p.is_file():members[prefix+'/'+p.name]=p.read_bytes()
 mf=dict(schema='SWAP5_ENERGY25_PRIVATE_B1_NATIVE_RAW_V1',retention_source=source,actual_science_source=api['source'],actual_science_run=api['run'],roles='Strict private-byte rollback is FALSE in all contexts. Bounded scratch overwrite ownership, clean visibility, finite/NaN poison numerical independence and physical/input/pending-heat exact retry are distinct positive findings. No whole historical or universal private rollback promotion.',strict_all_private_workspace_bytes_restored=False,bounded_scratch_ownership_qualified=True,canonical_admitted=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',files={n:dict(bytes=len(b),sha256=H(b)) for n,b in members.items()});members['MANIFEST.json']=(json.dumps(mf,indent=2)+'\n').encode();out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=out.getvalue();assert len(body)<30*1024**2;parent='9d933a8f6e83fb3d4d91f2578cd333ce8936a0c0';path='integration/nomacro-energy25/RAW/ENERGY25_RAW_V1.zip';spec=importlib.util.spec_from_file_location('writer',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w);stage=w.put_files(parent,{path:body},'refs/heads/codex/nomacro-energy25-native-staging','Preserve actual native B1 private-state and complete energy evidence');tree=git('rev-parse',stage+'^{tree}').decode().strip();commit=git('commit-tree',tree,'-p',parent,'-p',source,'-m','Retain all original Energy25 native bytes and strict-private-byte negative').decode().strip();actual=git('cat-file','blob',commit+':'+path);assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual)) as z:
  assert z.testzip() is None
  for n,pin in mf['files'].items():b=z.read(n);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
 git('update-ref','refs/heads/codex/nomacro-energy25-data01',commit,parent);r=dict(data_commit=commit,path=path,sha256=H(body),bytes=len(body),members=len(members),original_HTTP_artifacts=4,native_independent_energy_frames=sum(q['independent_energy_frames'] for r in rows for b in r['contexts'].values() for q in b.values()),maximum_absolute_whole_J_cm2=max(q['maximum_absolute_residuals']['whole'] for r in rows for b in r['contexts'].values() for q in b.values()),actual_original_reader_source=rows[0]['actual_reader_source']);(audit/'RAW_RESULT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--audit',type=Path,required=True);a=p.parse_args();retain(a.audit)
