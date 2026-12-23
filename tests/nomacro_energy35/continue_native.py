"""Continue actual original Ubuntu binaries and accepted primary; no compilation."""
import argparse,hashlib,io,json,pathlib,stat,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy35 import qualify
H=lambda b:hashlib.sha256(b).hexdigest()
SOURCE='5e8e4d6ce488de1770712460b89170eee9526761'
def run(artifact,output,opt):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 pins=json.loads((ROOT/'integration/nomacro-energy35/ORIGINAL_NATIVE_INPUTS.json').read_bytes());p=pins['artifacts']['ENERGY35-ubuntu-latest-'+opt]
 body=artifact.read_bytes();assert H(body)==p['sha256'] and len(body)==p['bytes'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
 def tree(ref):return {n:h for row in subprocess.check_output(['git','ls-tree','-r','-z',ref],cwd=ROOT).split(b'\0') if row for h,n in [row.split(b'\t',1)]}
 old,current=tree(SOURCE),tree('HEAD');changed={p.decode() for p in set(old)|set(current) if old.get(p)!=current.get(p)}
 assert changed=={'tests/nomacro_energy35/read_application.py','tests/nomacro_energy35/continue_native.py','integration/nomacro-energy35/ORIGINAL_NATIVE_INPUTS.json','.github/workflows/nomacro-energy35-continuation.yml'}
 output.mkdir(exist_ok=False);original=output/'original';original.mkdir()
 assert {n:dict(bytes=len(z.read(n)),sha256=H(z.read(n))) for n in z.namelist() if not n.endswith('/')}==p['files']
 for item in z.infolist():
  if item.is_dir():continue
  rel=pathlib.PurePosixPath(item.filename);assert not rel.is_absolute() and '..' not in rel.parts and not stat.S_ISLNK(item.external_attr>>16)
  path=original/rel;assert path.resolve().is_relative_to(original.resolve());path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(z.read(item.filename))
  if path.name in ['energy35-donor','day_kernel']:path.chmod(path.stat().st_mode|0o111)
 build=json.loads((original/'build/BUILD.json').read_bytes());assert build['actual_source']==SOURCE and build['optimization']==opt
 original_before={p.relative_to(original).as_posix():H(p.read_bytes()) for p in original.rglob('*') if p.is_file()}
 result=qualify.qualify(original/'build',original/'scenario/case',original/'scenario/energy35.dat',original/'full',output/'continued-suite')
 assert original_before=={p.relative_to(original).as_posix():H(p.read_bytes()) for p in original.rglob('*') if p.is_file()}
 result=dict(result,actual_continuation_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),original_scientific_source=SOURCE,original_scientific_run=48226193390,original_HTTP_id=p['id'],original_HTTP_sha256=p['sha256'],optimization=opt,compiler_sha256=build['compiler_sha256'],compiler_executions=0,original_accepted_primary_days_repeated=0,original_raw_bytes_unchanged=True,original_endpoint_reader_failure_preserved=True)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--artifact',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.artifact,a.output,a.opt)
