"""Mechanical common-outer extraction parity against retained native binaries."""
import argparse,hashlib,importlib.util,json,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def scientific_words(stdout):
 return [x.rstrip() for x in stdout.splitlines() if not x.strip().startswith('SURFACE_NUMERICAL_METRICS')]
def run(out,opt,reference):
 before=json.loads(reference.read_text())[opt]
 exe=Path(next(iter(before['cases'].values()))['argv'][0])
 archive=exe.parent/('sources_'+exe.stem.removeprefix('seasonal_probe_')+'.zip')
 with zipfile.ZipFile(archive) as z:overrides={str(Path(k)):z.read(k) for k in z.namelist() if k!='src/runtime/mod_b2_seasonal_coupled_interval.f90'}
 assert all(hashlib.sha256(v).hexdigest()==before['source_sha256'][k] for k,v in overrides.items())
 spec=importlib.util.spec_from_file_location('seasonal',ROOT/'tests/b2-native/seasonal_run.py')
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);rows={}
 for name,old in before['cases'].items():
  args=old['argv'][1:];r=m.run(out,opt,float(args[0]),native_args=args,source_overrides=overrides)
  changed={k for k in before['source_sha256'] if before['source_sha256'][k]!=r['source_sha256'].get(k)}
  assert changed=={r'src\runtime\mod_b2_seasonal_coupled_interval.f90'},changed
  assert set(r['source_sha256'])-set(before['source_sha256']) in (set(),{r'src\adapter\mod_b2_two_coordinate_step.f90'})
  assert r['returncode']==old['returncode'],name
  assert scientific_words(r['stdout'])==scientific_words(old['stdout']),name
  rows[name]=r
 receipt={'qualification':'EXPERIMENTAL_NOT_QUALIFIED','status':'PASS_COMMON_OUTER_EXTRACTION_WORD_EXACT','opt':opt,
  'reference':str(reference),'reference_source_archive':str(archive),'controls':rows,'source_sha256':next(iter(rows.values()))['source_sha256']}
 dest=out/('outer_extraction_'+str(time.time_ns())+'.json');dest.write_text(json.dumps(receipt,indent=2))
 print(json.dumps({'status':receipt['status'],'receipt':str(dest)}));return receipt
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('reference',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
 a=p.parse_args();run(a.output.resolve(),a.opt,a.reference.resolve())
