"""Bounded full native composition of an explicitly declared hot surface."""
import argparse,importlib.util,json,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def run(out,opt):
 spec=importlib.util.spec_from_file_location('seasonal',ROOT/'tests/b2-native/seasonal_run.py')
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);rows={}
 for mode in ['source-surface','declared-surface']:
  args=['60','hot-domain','cached-origin','reference-surface','previous-heat','relaxed-hydraulic','reference-capacity','source-exchange',mode]
  r=m.run(out,opt,60,native_args=args);rows[mode]=r
  if mode=='source-surface':
   assert r['returncode']!=0 and 'SEASONAL_RESULT F           3' in r['stdout']
  else:
   assert r['returncode']==0,r['stdout'][-2000:]+r['stderr']
   assert 'INDEPENDENT_HOT_SURFACE' in r['stdout'] and 'HOT_DECLARED_SURFACE' in r['stdout']
 receipt={'qualification':'EXPERIMENTAL_NOT_QUALIFIED','status':'PASS_BOUNDED_NATIVE_DECLARED_HOT_DOMAIN','opt':opt,
  'controls':rows,'source_sha256':next(iter(rows.values()))['source_sha256'],'actual_full_case':'REQUIRED_SEPARATELY'}
 dest=out/('hot_domain_'+str(time.time_ns())+'.json');dest.write_text(json.dumps(receipt,indent=2))
 print(json.dumps({'status':receipt['status'],'receipt':str(dest)}));return receipt
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
 a=p.parse_args();run(a.output.resolve(),a.opt)
