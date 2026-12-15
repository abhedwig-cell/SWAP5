"""Actual-input native cold restart checks, including independent corruption refusals.
No daily or seasonal qualification follows from this bounded prefix experiment.
"""
import argparse,csv,hashlib,json,shutil,subprocess,time
from pathlib import Path

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(build,case,vegetation,out,horizon_seconds=10800,split_seconds=3600,numerical_mode='strict',forcing=None,daily_weather=None):
 out.mkdir(exist_ok=True,parents=True)
 receipt=json.loads((build/'BUILD_VEGETATION.json').read_text());exe=Path(receipt['executable'])
 assert digest(exe)==receipt['executable_sha256']
 def trial(name,stop,restart=None,veg=vegetation,success=True):
  target=out/name;target.mkdir(exist_ok=False)
  argv=[str(exe),str(case/'case.in'),str(forcing or case/'forcing.in'),str(target),'900',str(restart) if restart else '-', 'arithmetic','rsl',str(case/'phase.in'),str(veg),str(daily_weather or case/'daily_weather.in'),str(stop),numerical_mode]
  t=time.perf_counter();a=subprocess.run(argv,capture_output=True,timeout=600)
  (target/'stdout.txt').write_bytes(a.stdout);(target/'stderr.txt').write_bytes(a.stderr)
  r=dict(argv=argv,returncode=a.returncode,seconds=time.perf_counter()-t)
  (target/'receipt.json').write_text(json.dumps(r,indent=2))
  assert (a.returncode==0)==success,(name,a.stdout,a.stderr)
  return target
 if not 0<split_seconds<horizon_seconds:raise ValueError('Require split strictly inside native horizon')
 full=trial('continuous',horizon_seconds);prefix=trial('prefix',split_seconds)
 suffix=trial('cold-suffix',horizon_seconds,prefix/'final.b2state')
 equal={name:(full/name).read_bytes()==(suffix/name).read_bytes() for name in ['final.b2state','final.winter','final.canopy','final.crop']}
 assert all(equal.values()),equal
 def lines(p):return p.read_bytes().splitlines()
 assert lines(full/'intervals.csv')==lines(prefix/'intervals.csv')+lines(suffix/'intervals.csv')[1:]
 n=len(lines(full/'parameters.csv'))-1
 assert lines(full/'profiles.csv')==lines(prefix/'profiles.csv')+lines(suffix/'profiles.csv')[1+n:]
 assert lines(full/'crop_daily.csv')==lines(prefix/'crop_daily.csv')+lines(suffix/'crop_daily.csv')[1:]
 original={str(p):digest(p) for p in prefix.glob('final.*')}
 corrupt=out/'corrupt';corrupt.mkdir()
 for p in prefix.glob('final.*'):shutil.copyfile(p,corrupt/p.name)
 p=corrupt/'final.crop';b=bytearray(p.read_bytes());b[len(b)//2]^=1;p.write_bytes(b)
 trial('refuse-corrupt-native-crop',horizon_seconds,corrupt/'final.b2state',success=False)
 mixed=out/'mixed';mixed.mkdir()
 for p in prefix.glob('final.*'):shutil.copyfile(p,mixed/p.name)
 shutil.copyfile(full/'final.crop',mixed/'final.crop')
 trial('refuse-mixed-physical-crop-generation',horizon_seconds,mixed/'final.b2state',success=False)
 altered=out/'altered-source-packets';shutil.copytree(vegetation,altered)
 p=altered/('grass_owners.in' if (altered/'grass_owners.in').exists() else sorted(vegetation.glob('*.in'))[0].name);raw=p.read_bytes();p.write_bytes(raw.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n') if b'\r\n' not in raw else raw.replace(b'\r\n',b'\n'))
 assert digest(p)!=digest(vegetation/p.name)
 trial('refuse-valid-parameter-bytes-changed',horizon_seconds,prefix/'final.b2state',altered,False)
 assert all(digest(Path(p))==h for p,h in original.items())
 proof=dict(scope='Actual source native physical and crop/accepted-window chronological cold restart; no seasonal/observational qualification claim',horizon_seconds=horizon_seconds,split_seconds=split_seconds,numerical_mode=numerical_mode,executable_sha256=digest(exe),source_build_sha256=digest(build/'BUILD_VEGETATION.json'),image_identity=receipt['image_identity'],native_files_byte_equal=equal,interval_ledger_byte_equal=True,profiles_byte_equal=True,crop_daily_byte_equal=True,negative_controls=['native crop CRC corruption','mixed physical/crop generation','valid source packet byte change'],source_prefix_unchanged=True)
 (out/'proof.json').write_text(json.dumps(proof,indent=2));print(json.dumps(proof,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--build',type=Path,required=True);p.add_argument('--case',type=Path,required=True);p.add_argument('--vegetation',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--horizon-seconds',type=float,default=10800);p.add_argument('--split-seconds',type=float,default=3600);p.add_argument('--forcing',type=Path);p.add_argument('--daily-weather',type=Path);p.add_argument('--numerical-mode',choices=['strict','budget'],default='strict');a=p.parse_args();run(a.build.resolve(),a.case.resolve(),a.vegetation.resolve(),a.output.resolve(),a.horizon_seconds,a.split_seconds,a.numerical_mode,a.forcing,a.daily_weather)
