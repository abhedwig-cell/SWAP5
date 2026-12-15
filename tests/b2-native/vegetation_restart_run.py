"""Actual-input native cold restart checks, including independent corruption refusals.
No daily or seasonal qualification follows from this bounded prefix experiment.
"""
import argparse,csv,hashlib,json,shutil,subprocess,time
from pathlib import Path

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(build,case,vegetation,out):
 out.mkdir(exist_ok=True,parents=True)
 receipt=json.loads((build/'BUILD_VEGETATION.json').read_text());exe=Path(receipt['executable'])
 assert digest(exe)==receipt['executable_sha256']
 def trial(name,stop,restart=None,veg=vegetation,success=True):
  target=out/name;target.mkdir(exist_ok=False)
  argv=[str(exe),str(case/'case.in'),str(case/'forcing.in'),str(target),'900',str(restart) if restart else '-', 'arithmetic','rsl',str(case/'phase.in'),str(veg),str(case/'daily_weather.in'),str(stop)]
  t=time.perf_counter();a=subprocess.run(argv,capture_output=True,timeout=600)
  (target/'stdout.txt').write_bytes(a.stdout);(target/'stderr.txt').write_bytes(a.stderr)
  r=dict(argv=argv,returncode=a.returncode,seconds=time.perf_counter()-t)
  (target/'receipt.json').write_text(json.dumps(r,indent=2))
  assert (a.returncode==0)==success,(name,a.stdout,a.stderr)
  return target
 full=trial('continuous-3h',10800);prefix=trial('prefix-1h',3600)
 suffix=trial('cold-suffix-2h',10800,prefix/'final.b2state')
 equal={name:(full/name).read_bytes()==(suffix/name).read_bytes() for name in ['final.b2state','final.winter','final.canopy','final.crop']}
 assert all(equal.values()),equal
 def lines(p):return p.read_bytes().splitlines()
 assert lines(full/'intervals.csv')==lines(prefix/'intervals.csv')+lines(suffix/'intervals.csv')[1:]
 original={str(p):digest(p) for p in prefix.glob('final.*')}
 corrupt=out/'corrupt';corrupt.mkdir()
 for p in prefix.glob('final.*'):shutil.copyfile(p,corrupt/p.name)
 p=corrupt/'final.crop';b=bytearray(p.read_bytes());b[len(b)//2]^=1;p.write_bytes(b)
 trial('refuse-corrupt-native-crop',7200,corrupt/'final.b2state',success=False)
 mixed=out/'mixed';mixed.mkdir()
 for p in prefix.glob('final.*'):shutil.copyfile(p,mixed/p.name)
 shutil.copyfile(full/'final.crop',mixed/'final.crop')
 trial('refuse-mixed-physical-crop-generation',7200,mixed/'final.b2state',success=False)
 altered=out/'altered-source-packets';shutil.copytree(vegetation,altered)
 p=altered/'grass_owners.in';raw=p.read_bytes();p.write_bytes(raw.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n') if b'\r\n' not in raw else raw.replace(b'\r\n',b'\n'))
 assert digest(p)!=digest(vegetation/p.name)
 trial('refuse-valid-parameter-bytes-changed',7200,prefix/'final.b2state',altered,False)
 assert all(digest(Path(p))==h for p,h in original.items())
 proof=dict(scope='Bounded actual Lemvig grass chronological prefix; native physical and crop/accepted-window cold restart; NOT full-day or seasonal qualification',executable_sha256=digest(exe),source_build_sha256=digest(build/'BUILD_VEGETATION.json'),image_identity=receipt['image_identity'],native_files_byte_equal=equal,interval_ledger_byte_equal=True,negative_controls=['native crop CRC corruption','mixed physical/crop generation','valid source packet byte change'],source_prefix_unchanged=True)
 (out/'proof.json').write_text(json.dumps(proof,indent=2));print(json.dumps(proof,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--build',type=Path,required=True);p.add_argument('--case',type=Path,required=True);p.add_argument('--vegetation',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.build.resolve(),a.case.resolve(),a.vegetation.resolve(),a.output.resolve())
