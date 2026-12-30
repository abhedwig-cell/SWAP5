"""Native conditional 2FD proposal controls; no physical computation in Python."""
import argparse,importlib.util,json,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def run(out,opt,reference_archive):
 with zipfile.ZipFile(reference_archive) as z:
  overrides={str(Path(k)):z.read(k) for k in z.namelist() if k not in ['src/runtime/mod_b2_seasonal_coupled_interval.f90','app/b2_native/seasonal_probe.f90']}
 spec=importlib.util.spec_from_file_location('seasonal',ROOT/'tests/b2-native/seasonal_run.py')
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);rows={}
 for mode in ['reference-surface-step','joint-surface']:
  args=['900','joint-warm','cached-origin','reference-surface','previous-heat','relaxed-hydraulic','reference-capacity','source-exchange','source-surface',mode]
  r=m.run(out,opt,900,native_args=args,source_overrides=overrides);rows[mode]=r
  assert r['returncode']==0,r['stdout'][-2000:]+r['stderr']
  assert 'INDEPENDENT_JOINT_WARM' in r['stdout']
  if mode=='joint-surface':assert 'JOINT_SURFACE_METRICS' in r['stdout'] and 'SEASONAL_ROOT_ENDPOINT' in r['stdout']
 args=['900','root-cycle','cached-origin','reference-surface','previous-heat','reference-hydraulic','reference-capacity','source-exchange','source-surface','joint-surface']
 r=m.run(out,opt,900,native_args=args,source_overrides=overrides);rows['physical-negative']=r
 assert r['returncode']!=0 and 'SEASONAL_RESULT F           8         160' in r['stdout']
 assert all(r['source_sha256']==next(iter(rows.values()))['source_sha256'] for r in rows.values())
 receipt={'qualification':'EXPERIMENTAL_NOT_QUALIFIED','status':'PASS_BOUNDED_NATIVE_JOINT_SURFACE_PROPOSAL','opt':opt,
  'controls':rows,'source_sha256':next(iter(rows.values()))['source_sha256'],'reference_source_archive':str(reference_archive),
  'actual_original_seed_May':'REQUIRED_SEPARATELY'}
 dest=out/('joint_surface_'+str(time.time_ns())+'.json');dest.write_text(json.dumps(receipt,indent=2))
 print(json.dumps({'status':receipt['status'],'receipt':str(dest)}));return receipt
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('reference_archive',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
 a=p.parse_args();run(a.output.resolve(),a.opt,a.reference_archive.resolve())
