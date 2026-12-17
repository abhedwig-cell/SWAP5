"""Synthetic storage-contract checks only; these bytes are not scientific runs."""
import argparse,hashlib,importlib.util,json,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(out):
 out.mkdir(exist_ok=False,parents=True)
 spec=importlib.util.spec_from_file_location('builder',ROOT/'app/b2_native/vegetation_build.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 def fixture(name):
  p=out/name;s=p/'vegetation_app_sources/src/p.f90';s.parent.mkdir(parents=True);s.write_bytes(b'SYNTHETIC_SOURCE_NOT_PHYSICS\n')
  e=p/'vegetation_column.exe';e.write_bytes(b'SYNTHETIC_EXE_NOT_EXECUTABLE\n')
  (p/'BUILD_VEGETATION.json').write_text(json.dumps({'status':'BUILT','executable_sha256':sha(e),'source_sha256':{'src/p.f90':sha(s)}}))
  return p
 def unchanged_refusal(p):
  snapshot=lambda:{str(f.relative_to(p)):sha(f) for f in p.rglob('*') if f.is_file()}
  before=snapshot()
  try:m.preserve_prior_image(p)
  except (ValueError,zipfile.BadZipFile):pass
  else:raise AssertionError('Expected custody refusal')
  assert before==snapshot(),'Refusal changed original files'
 p=fixture('positive');m.preserve_prior_image(p);m.preserve_prior_image(p)
 archives=list((p/'prior_images').glob('*.zip'));assert len(archives)==1
 with zipfile.ZipFile(archives[0]) as z:assert z.read('vegetation_column.exe')==(p/'vegetation_column.exe').read_bytes()
 p=fixture('changed-source');(p/'vegetation_app_sources/src/p.f90').write_bytes(b'changed');unchanged_refusal(p)
 p=fixture('changed-executable');(p/'vegetation_column.exe').write_bytes(b'changed');unchanged_refusal(p)
 p=fixture('failed-prior');r=json.loads((p/'BUILD_VEGETATION.json').read_text());r['status']='FAILED';(p/'BUILD_VEGETATION.json').write_text(json.dumps(r));unchanged_refusal(p)
 p=fixture('unknown-prior');(p/'BUILD_VEGETATION.json').unlink();unchanged_refusal(p)
 p=fixture('corrupt-archive');m.preserve_prior_image(p);next((p/'prior_images').glob('*.zip')).write_bytes(b'corrupt');unchanged_refusal(p)
 result={'scope':'Synthetic build-storage contract only; no native science','status':'PASS','original_prior_image_readback':True,'idempotent_preservation':True,'unchanged_refusals':['source mismatch','executable mismatch','failed prior','unknown prior','corrupt archive']}
 (out/'custody_contract.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args();run(a.output)
