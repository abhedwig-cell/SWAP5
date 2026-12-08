"""Independent original HTTP byte reader; no compiler or model executions."""
import argparse,hashlib,importlib.util,io,json,re,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];SCI='f023bb9da6af24be7dfaa981907d931d55654a2e';H=lambda b:hashlib.sha256(b).hexdigest()
def module(name):
 s=importlib.util.spec_from_file_location('energy19_'+name,ROOT/'tests/nomacro_energy19'/(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def read(body,artifact_id,sha):
 assert H(body)==sha
 with zipfile.ZipFile(io.BytesIO(body)) as z:
  assert z.testzip() is None
  names=z.namelist();assert 'RESULT.json' in names and 'SOURCE.json' in names
  report=json.loads(z.read('RESULT.json'));source=json.loads(z.read('SOURCE.json'));leaf=json.loads(z.read('leaf/RESULT.json'));meteo=json.loads(z.read('meteo/RESULT.json'));producer=json.loads(z.read('meteo/PRODUCER.json'))
  for q in (report,leaf,meteo,producer):assert q['actual_source']==SCI
  assert source['actual_head']==SCI and source['actual_tree']==subprocess.check_output(['git','rev-parse',SCI+'^{tree}'],cwd=ROOT).decode().strip()
  assert report['status']=='ACTUAL_NATIVE_CANOPY_PARTITION_ORIGINAL_ABI_AND_DRY_LEAF_COMPONENT_PASS' and report['qualified_for_declared_components']
  assert not report['whole_crop_energy_qualified'] and not report['whole_SWAP_energy_qualified'] and not report['canonical_admitted']
  compiler=report['compiler_sha256'];opt=report['optimization'];assert opt in ('O0','O2')
  assert len(compiler)==64 and all(q['compiler_sha256']==compiler and q['optimization']==opt for q in (leaf,meteo,producer))
  assert leaf['compiler_version']==meteo['compiler_version']==report['compiler_version']
  leaf_observations=module('run').observe(z.read('leaf/run.stdout'));assert leaf_observations==leaf['observations']
  meteo_module=module('meteo');meteo_observations=meteo_module.observe(z.read('meteo/query-run.stdout'));assert meteo_observations==meteo['observations']
  for path,pin in leaf['sources'].items():
   b=subprocess.check_output(['git','cat-file','blob',SCI+':'+path],cwd=ROOT)
   assert pin in {H(b),H(b.replace(b'\n',b'\r\n'))}
  pm='src/process/mod_pmdirect_swetr0_process.f90';assert producer['production_source_sha256']==H(subprocess.check_output(['git','cat-file','blob',SCI+':'+pm],cwd=ROOT))
  original_body,identity=meteo_module.original();assert meteo['original_source']==identity==json.loads(z.read('meteo/ORIGINAL_SOURCE.json'))
  assert z.read('meteo/original_penman19.f90').replace(b'\r\n',b'\n')==original_body.encode()
  baseline=z.read('meteo/baseline/PUBLIC_RESULTS.bin');assert baseline==z.read('meteo/replacement/PUBLIC_RESULTS.bin')==z.read('meteo/PUBLIC_RESULTS.bin') and H(baseline)==meteo['full_public_result_sha256']
  assert H(z.read('meteo/baseline/old_caller.o'))==meteo['old_caller_object_sha256']
  # Both link commands must refer to the SAME original baseline caller object.
  links=[c for c in meteo['commands'] if any(str(x).endswith(('driver.exe','driver')) for x in c) and '-o' in c]
  assert len(links)==2 and all(any(str(x).endswith('baseline/old_caller.o') or str(x).endswith('baseline\\old_caller.o') for x in c) for c in links)
  assert meteo['original_comparisons']==5 and meteo['old_compiled_caller_cases']==10 and meteo['old_public_entries_per_case']==3
  assert leaf['positive_controls']==5 and leaf['refusal_controls']==15 and leaf['full_input_result_retry_controls']==20
  assert all(q.get('excluded_pair_actual_selections',0)==q.get('excluded_pair_negative_selections',0)==0 for q in (report,leaf,meteo,source))
  result=dict(status='INDEPENDENT_ORIGINAL_NATIVE_CANOPY_PARTITION_ABI_AND_LEAF_HTTP_PASS',artifact_id=artifact_id,sha256=sha,bytes=len(body),actual_scientific_source=SCI,optimization=opt,compiler_sha256=compiler,compiler_version=report['compiler_version'],leaf_positive_controls=5,leaf_refusal_controls=15,full_input_result_retry_controls=20,actual_original_Penman_comparisons=5,old_compiled_caller_cases=10,old_public_entries_per_case=3,original_daily_scientific_routines_literal=3,complete_original_body_inverses=True,whole_crop_energy_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0,excluded_pair_negative_selections=0)
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--zip',type=Path,required=True);p.add_argument('--id',type=int,required=True);p.add_argument('--sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=read(a.zip.read_bytes(),a.id,a.sha256);a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(json.dumps(q))
