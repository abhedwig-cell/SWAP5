"""Publication and input negatives against an exact, already built public binary."""
import argparse,hashlib,json,os,shutil,struct,subprocess,sys,time,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from macro_public08 import prepare
def H(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--result',type=Path,required=True);p.add_argument('--prepared',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 prior=json.loads(a.result.read_text());assert prior['complete'];exe=Path(prior['executable']);assert H(exe)==prior['executable_sha256']
 out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
 declaration=json.loads((a.prepared/'declaration.json').read_text());m=prepare(a.prepared/'case',declaration,out/'input')
 native_input=out/'input';rows={};env={**os.environ,'PATH':'C:/msys64/ucrt64/bin'+os.pathsep+os.environ.get('PATH',''),'PYTHONDONTWRITEBYTECODE':'1'}
 def call(label,mode,extra=(),expected=0):
  target=out/(label+'.bin');argv=list(map(str,[exe,mode,native_input,target,m.material_id,*extra]));start=time.monotonic()
  try:q=subprocess.run(argv,capture_output=True,env=env,timeout=20);code=q.returncode;stdout=q.stdout.decode(errors='replace');stderr=q.stderr.decode(errors='replace');censored=False
  except subprocess.TimeoutExpired as e:code=None;stdout=str(e.stdout);stderr=str(e.stderr);censored=True
  rows[label]=dict(argv=argv,seconds=time.monotonic()-start,limit_seconds=20,returncode=code,stdout=stdout,stderr=stderr,censored=censored)
  (out/'result.json').write_text(json.dumps(dict(complete=False,runs=rows),indent=2)+'\n')
  assert not censored and ((code==0)if expected==0 else(code!=0))
  assert not target.exists()and not Path(str(target)+'-initial.bin').exists()
 for name in ('material.bin','forcing.bin','controls.bin'):
  path=native_input/name;original=path.read_bytes();path.write_bytes(original[:-8])
  call('truncated-'+name,'refuse-input');path.write_bytes(original)
 path=native_input/'controls.bin';original=path.read_bytes();changed=bytearray(original[:-4]);changed[8:16]=struct.pack('<q',m.material_id+1)
 path.write_bytes(changed+struct.pack('<I',zlib.crc32(changed)));call('foreign-control-id','refuse-input');path.write_bytes(original)
 corrupt=out/'corrupt-native-input.bin';b=bytearray((a.result.parent/'hot.bin-first.bin').read_bytes());b[-15]^=1;corrupt.write_bytes(b)
 call('corrupt-native','cold',[corrupt],expected=1)
 assert H(corrupt)==hashlib.sha256(b).hexdigest()
 rejected=[]
 for label,change in [('missing-explicit-operator',lambda d:d.pop('physical_operator')),('wrong-operator',lambda d:d.update(physical_operator='manual-darcy-surface-connection-v1'))]:
  d=json.loads(json.dumps(declaration));change(d);dest=out/label
  try:prepare(a.prepared/'case',d,dest)
  except ValueError:rejected.append(label)
  else:raise AssertionError(label)
  assert not dest.exists()
 case=out/'changed-case';shutil.copytree(a.prepared/'case',case);path=case/'swap.swp';path.write_bytes(path.read_bytes().replace(b'  CFBS = 1.2 ',b'  CFBS = 1.3 ',1))
 try:prepare(case,declaration,out/'changed-public')
 except ValueError:rejected.append('changed-active-source')
 else:raise AssertionError('changed-active-source')
 assert not(out/'changed-public').exists()
 result=dict(complete=True,source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
  executable_sha256=H(exe),prior_result_sha256=H(a.result),runs=rows,preflight_refusals=rejected,
  no_partial_publication=True,valid_primary_routes_repeated=0,canonical_admitted=False)
 (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(complete=True,native_refusals=len(rows),preflight_refusals=len(rejected))))
if __name__=='__main__':main()
