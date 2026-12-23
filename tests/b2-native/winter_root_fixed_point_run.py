"""Bounded actual native root/Richards/phase counterexample and certificate."""
import argparse,importlib.util,json,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def run(out,opt):
 spec=importlib.util.spec_from_file_location('seasonal',ROOT/'tests/b2-native/seasonal_run.py')
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 rows={}
 for fixture,seconds in [('root-cycle',900),('frozen-column',60)]:
  for policy in ['reference-hydraulic','relaxed-hydraulic']:
   args=[str(seconds),fixture,'cached-origin','previous-surface','previous-heat',policy]
   r=m.run(out,opt,seconds,native_args=args)
   rows[fixture+'/'+policy]=r
   negative=fixture=='root-cycle' and policy=='reference-hydraulic'
   if negative:
    assert r['returncode']!=0 and 'SEASONAL_RESULT F           8         160' in r['stdout'],r['stdout'][-2000:]
   else:assert r['returncode']==0,r['stdout'][-2000:]+r['stderr']
   if fixture=='root-cycle' and not negative:
    assert 'INDEPENDENT_ROOT_FIXED_POINT' in r['stdout'] and 'SEASONAL_ROOT_ENDPOINT' in r['stdout']
 def physical(r):
  prefixes=('SOIL_PHASE_COMPARE','SURFACE_PHYSICAL_COMPARE','BUDGET','B2_NATIVE_SEASONAL_FULL_RICHARDS=PASS')
  return [s.strip() for s in r['stdout'].splitlines() if s.strip().startswith(prefixes)]
 assert physical(rows['frozen-column/reference-hydraulic'])==physical(rows['frozen-column/relaxed-hydraulic'])
 assert all(r['source_sha256']==next(iter(rows.values()))['source_sha256'] for r in rows.values())
 receipt={'qualification':'EXPERIMENTAL_NOT_QUALIFIED','status':'PASS_BOUNDED_NATIVE_CONTROL','opt':opt,
  'source_sha256':next(iter(rows.values()))['source_sha256'],'controls':rows,
  'actual_regional_and_cold_continuation':'REQUIRED_SEPARATELY'}
 dest=out/('root_fixed_point_'+str(time.time_ns())+'.json')
 dest.write_text(json.dumps(receipt,indent=2));print(json.dumps({'status':receipt['status'],'receipt':str(dest)}))
 return receipt
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
 a=p.parse_args();run(a.output.resolve(),a.opt)
