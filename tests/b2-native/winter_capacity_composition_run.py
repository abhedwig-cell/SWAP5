"""Actual native interval controls for structural canopy release."""
import argparse,importlib.util,json,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def run(out,opt):
 spec=importlib.util.spec_from_file_location('seasonal',ROOT/'tests/b2-native/seasonal_run.py')
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);rows={}
 for fixture in ['capacity-release','capacity-ice-release','capacity-zero-release']:
  args=['60',fixture,'cached-origin','previous-surface','previous-heat','relaxed-hydraulic']
  r=m.run(out,opt,60,native_args=args);rows[fixture]=r
  assert r['returncode']==0,r['stdout'][-2000:]+r['stderr']
  assert 'INDEPENDENT_CAPACITY_EVENT' in r['stdout'] and 'CAPACITY_REFERENCE F' in r['stdout']
 for mode in ['reference-capacity','release-capacity']:
  args=['60','frozen-column','cached-origin','previous-surface','previous-heat','reference-hydraulic',mode]
  r=m.run(out,opt,60,native_args=args);rows[mode]=r
  assert r['returncode']==0,r['stdout'][-2000:]+r['stderr']
 def physical(r):
  prefixes=('SOIL_PHASE_COMPARE','SURFACE_PHYSICAL_COMPARE','BUDGET','B2_NATIVE_SEASONAL_FULL_RICHARDS=PASS')
  return [s.strip() for s in r['stdout'].splitlines() if s.strip().startswith(prefixes)]
 assert physical(rows['reference-capacity'])==physical(rows['release-capacity'])
 assert all(r['source_sha256']==next(iter(rows.values()))['source_sha256'] for r in rows.values())
 receipt={'qualification':'EXPERIMENTAL_NOT_QUALIFIED','status':'PASS_BOUNDED_NATIVE_CAPACITY_COMPOSITION','opt':opt,
 'source_sha256':next(iter(rows.values()))['source_sha256'],'controls':rows,'actual_regional_and_cold_continuation':'REQUIRED_SEPARATELY'}
 dest=out/('capacity_composition_'+str(time.time_ns())+'.json');dest.write_text(json.dumps(receipt,indent=2))
 print(json.dumps({'status':receipt['status'],'receipt':str(dest)}));return receipt
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
 a=p.parse_args();run(a.output.resolve(),a.opt)
