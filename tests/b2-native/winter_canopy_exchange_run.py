"""Full native interval certificate controls, no physics in Python."""
import argparse,importlib.util,json,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def run(out,opt):
 spec=importlib.util.spec_from_file_location('seasonal',ROOT/'tests/b2-native/seasonal_run.py')
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);rows={}
 for mode in ['source-exchange','certified-exchange']:
  args=['3600','canopy-nullspace','cached-origin','previous-surface','previous-heat','relaxed-hydraulic','reference-capacity',mode]
  r=m.run(out,opt,3600,native_args=args);rows[mode]=r
  assert r['returncode']==0,r['stdout'][-2000:]+r['stderr']
  assert 'INDEPENDENT_OBSERVABLE_CANOPY' in r['stdout']
  if mode=='certified-exchange':assert 'CANOPY_CERTIFICATE T' in r['stdout']
 args=['900','root-cycle','cached-origin','previous-surface','previous-heat','reference-hydraulic','reference-capacity','certified-exchange']
 r=m.run(out,opt,900,native_args=args);rows['physical-negative']=r
 assert r['returncode']!=0 and 'SEASONAL_RESULT F           8         160' in r['stdout']
 assert 'CANOPY_CERTIFICATE F' in r['stdout']
 assert all(r['source_sha256']==next(iter(rows.values()))['source_sha256'] for r in rows.values())
 receipt={'qualification':'EXPERIMENTAL_NOT_QUALIFIED','status':'PASS_BOUNDED_NATIVE_CANOPY_CERTIFICATE','opt':opt,
 'source_sha256':next(iter(rows.values()))['source_sha256'],'controls':rows,'actual_annual_full_case':'REQUIRED_SEPARATELY'}
 dest=out/('canopy_exchange_'+str(time.time_ns())+'.json');dest.write_text(json.dumps(receipt,indent=2))
 print(json.dumps({'status':receipt['status'],'receipt':str(dest)}));return receipt
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
 a=p.parse_args();run(a.output.resolve(),a.opt)
