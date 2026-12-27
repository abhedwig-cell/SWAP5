"""Verify exact baseline/candidate native and file-project relocation evidence."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

BASE='c3bdf4f7875c95f1e4782774176c6b8d5b00e1ce'
CAND='cb9d8dad9db59dcebe2423ead59a5f8a6c81bfb6'
OLD='src/runtime/mod_fmr_serialized_reference_backend.f90'
NEW='src/runtime/mod_fmr_legacy_swbotb2_bottom_boundary_provider.f90'
TAGS=['baseline-O0','baseline-O2','candidate-O0','candidate-O2']
PAIRS=[('baseline-O0','candidate-O0'),('baseline-O2','candidate-O2'),('candidate-O0','candidate-O2')]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def keys(x):return [{k:r[k]for k in ['driver','mode','returncode','censored','stdout','stderr']}for r in x['drivers']]

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();d=a.root.resolve()
 native={tag:read(d/tag/'REPORT.json')for tag in TAGS};checks={}
 for tag,n in native.items():
  assert n['status']=='ALL_PASS' and n['source_head']==(BASE if tag.startswith('baseline')else CAND)
  assert 'GNU Fortran (Debian 14.2.0-19) 14.2.0' in n['compiler_version']
  assert len(n['drivers'])==6 and all(not r['censored'] and r['returncode']==0 for r in n['drivers'])
  checks[tag]={'report_sha256':sha(d/tag/'REPORT.json'),'sources':n['shared_source_count'],'opt':n['optimization']}
 for opt in ['O0','O2']:
  old=native['baseline-'+opt]['source_sha256'];new=native['candidate-'+opt]['source_sha256']
  assert set(new)-set(old)=={NEW} and not set(old)-set(new)
  assert {x for x in old if old[x]!=new[x]}=={OLD}
 for i,j in PAIRS:assert keys(native[i])==keys(native[j]),(i,j)
 # Recheck the public compatibility test and native active zero override.
 baseline=d/'baseline-O0'
 for stream in ['stdout','stderr']:
  direct=d/'standalone-test/O0'/stream
  assert direct.read_bytes()==(d/'standalone-test/O2'/stream).read_bytes()
  for tag in TAGS:
   assert direct.read_bytes()==(d/tag/f'swbotb2_compat.{stream}').read_bytes()
   assert (baseline/f'swbotb2_override.{stream}').read_bytes()==(d/tag/f'swbotb2_override.{stream}').read_bytes()
 # Nonzero adaptation of the hydrostatic test is not a PASS. Compare stable
 # stdout and refusal marker; retain raw stderr separately (address noise).
 for tag in TAGS:
  assert (baseline/'swbotb2_active.stdout').read_bytes()==(d/tag/'swbotb2_active.stdout').read_bytes()
  assert 'PPA_WU05A8_FMR_FAIL first actual off trial' in (d/tag/'swbotb2_active.stderr').read_text()
  assert '|TEMP_REJ=5|' in (d/tag/'swbotb2_active.stdout').read_text()
 projects={};paths=[]
 for tag in TAGS:
  x=d/('seasonal-'+tag); r=read(x/'result.json'); b=read(d/('project-'+tag)/'column/build-complete.json')
  assert r['candidate']==(BASE if tag.startswith('baseline')else CAND) and r['status']=='SEASONAL_BOTTOM_COMPOSITION_PASS'
  assert b['candidate']==r['candidate'] and b['status']=='BUILT' and all(e['returncode']==0 for e in b['events'])
  assert len(r['events'])==7 and sum(e['expected_success']==False for e in r['events'])==1
  assert all((e['returncode']==0)==e['expected_success']for e in r['events'])
  assert all(c['days']==8 and c['restart_exact'] and c['water_max_residual']<1e-10 and c['solute_max_residual']<1e-10 for c in r['cases'].values())
  flux=[float(v['bottom_up_cm'])for v in csv.DictReader((x/'seasonal/full/budget.csv').open())]; assert min(flux)<0<max(flux)
  projects[tag]={'receipt_sha256':sha(x/'result.json'),'build_sha256':sha(d/('project-'+tag)/'column/build-complete.json'),'compiled_providers':b['provider_count'],'budget':r['cases'],'seasonal_bottom_cm':{'minimum':min(flux),'maximum':max(flux),'sum':sum(flux)}}
  for case in ['default','seasonal']:
   for stage in ['full','split','resumed']:
    for name in ['budget.csv','endpoint.csv','restart.bin','state.csv','input.swp','stdout','stderr']:
     p=f'{case}/{stage}/{name}';paths.append(p) if tag==TAGS[0]else None
     if tag==TAGS[0]:continue
     # Science and original normalized-input bytes must be exact; provenance
     # manifest and generated input.nml embed different local paths/commits.
     assert (x/p).read_bytes()==(d/('seasonal-'+TAGS[0])/p).read_bytes(),(tag,p)
 for opt in ['O0','O2']:
  old=read(d/('project-baseline-'+opt)/'column/build-complete.json')['input_sha256'];new=read(d/('project-candidate-'+opt)/'column/build-complete.json')['input_sha256']
  assert set(new)-set(old)=={NEW} and not set(old)-set(new) and {x for x in old if old[x]!=new[x]}=={OLD}
 result={'status':'BOUNDED_NATIVE_RELOCATION_EXACT','baseline':BASE,'candidate':CAND,'native_arms':checks,'native_pairwise_exact_count':len(PAIRS)*6,
   'standalone_stdout_sha256':sha(d/'standalone-test/O0/stdout'),'active_override_stdout_sha256':sha(baseline/'swbotb2_override.stdout'),
   'nonzero_hydrostatic_refusal_stdout_sha256':sha(baseline/'swbotb2_active.stdout'),'project_arms':projects,
   'raw_scientific_and_input_stream_files_per_arm':len(paths),'project_comparison_count':len(paths)*3,
   'project_raw_hashes':{p:sha(d/('seasonal-'+TAGS[0])/p)for p in paths},'formal_admission':'HOLD; historical seals unchanged'}
 a.output.write_text(json.dumps(result,indent=2)+'\n');print(result['status'],result['native_pairwise_exact_count'],result['project_comparison_count'])
if __name__=='__main__':main()
