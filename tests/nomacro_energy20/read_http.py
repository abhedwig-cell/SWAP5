"""Read original native full inventories/late refusals/old ABI at actual source."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];SCI='3f3e5fc84a0ff6c46285146215299500bc6838e7';H=lambda b:hashlib.sha256(b).hexdigest()
def load(name):
 s=importlib.util.spec_from_file_location('energy20_http_'+name,ROOT/'tests/nomacro_energy20'/(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def blob(ref,path):return subprocess.check_output(['git','cat-file','blob',ref+':'+path],cwd=ROOT)
def read(body,artifact_id,sha):
 assert H(body)==sha
 with zipfile.ZipFile(io.BytesIO(body)) as z:
  assert z.testzip() is None
  report=json.loads(z.read('RESULT.json'));source=json.loads(z.read('SOURCE.json'));component=json.loads(z.read('component/RESULT.json'));abi=json.loads(z.read('abi/RESULT.json'));producer=json.loads(z.read('component/PRODUCER.json'))
  for q in (report,component,producer):assert q['actual_source']==SCI
  assert abi['actual_reader_source']==abi['actual_production_source']==SCI
  assert source['actual_head']==SCI and source['actual_tree']==subprocess.check_output(['git','rev-parse',SCI+'^{tree}'],cwd=ROOT).decode().strip()
  assert report['status']=='ACTUAL_NATIVE_ONE_SOIL_SOLVE_SKIN_LEAF_COMPLETE_EXTERNAL_AND_OLD_ABI_PASS' and report['qualified_for_declared_components']
  assert not report['whole_crop_application_energy_qualified'] and not report['whole_SWAP_energy_qualified'] and not report['canonical_admitted'] and not report['universal_private_water_crop_rollback_qualified']
  compiler=report['compiler_sha256'];opt=report['optimization'];assert opt in ('O0','O2')
  assert len(compiler)==64 and all(q['compiler_sha256']==compiler and q['optimization']==opt for q in (component,abi,producer))
  assert component['compiler_version']==report['compiler_version']
  observations=load('run').observe(z.read('component/run.stdout'));assert observations==component['observations']
  for path,pin in component['sources'].items():
   b=blob(SCI,path);assert pin in {H(b),H(b.replace(b'\n',b'\r\n'))}
  renderer=load('render_skin');rendered,inverse=renderer.render();assert abi['complete_source_inverse']==inverse and rendered==blob(SCI,renderer.PATH)
  assert z.read('abi/baseline/mod_bare_surface_energy15.f90')==blob(renderer.BASE,renderer.PATH)
  old=z.read('abi/baseline/OLD_PUBLIC_RESULTS.bin');assert old==z.read('abi/replacement/OLD_PUBLIC_RESULTS.bin') and H(old)==abi['complete_public_result_sha256']
  assert z.read('abi/baseline/old-run.stdout')==z.read('abi/replacement/replacement-run.stdout')
  assert H(z.read('abi/baseline/abi_driver.o'))==abi['old_caller_object_sha256'] and H(z.read('abi/baseline/fixture.o'))==abi['old_fixture_object_sha256']
  for name,pin in abi['reused_compiler_coherent_unchanged_dependencies'].items():assert H(z.read('component/'+name))==pin
  links=[c for c in abi['commands'] if '-o' in c];assert len(links)==2
  for c in links:
   assert any(str(x).replace('\\','/').endswith('baseline/abi_driver.o') for x in c) and any(str(x).replace('\\','/').endswith('baseline/fixture.o') for x in c)
  assert component['positive_controls']==8 and component['refusal_controls']==12 and component['full_input_result_retry_controls']==20 and component['late_refusals_after_actual_soil']==3
  assert abi['old_public_cases']==10 and abi['modern_production_recompiles']==0 and inverse['actual_soil_solve_calls_in_one_shared_body']==1
  assert all(q.get('excluded_pair_actual_selections',0)==q.get('excluded_pair_negative_selections',0)==0 for q in (report,component,abi,source))
  from decimal import Decimal as D
  maximum=max(abs(D(q['complete_external_residual'])) for q in observations if q['produced'])
  result=dict(status='INDEPENDENT_ORIGINAL_NATIVE_COMPLETE_SOIL_SKIN_LEAF_EXTERNAL_AND_OLD_ABI_HTTP_PASS',artifact_id=artifact_id,sha256=sha,bytes=len(body),actual_scientific_source=SCI,optimization=opt,compiler_sha256=compiler,compiler_version=report['compiler_version'],positive_controls=8,refusal_controls=12,full_input_result_retry_controls=20,actual_late_refusals_after_real_soil=3,old_compiled_public_caller_cases=10,largest_independent_complete_external_residual_J_cm2=str(maximum),actual_one_shared_soil_solve_body=True,complete_source_inverse=True,whole_crop_application_energy_qualified=False,whole_SWAP_energy_qualified=False,universal_private_water_crop_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0,excluded_pair_negative_selections=0)
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--zip',type=Path,required=True);p.add_argument('--id',type=int,required=True);p.add_argument('--sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=read(a.zip.read_bytes(),a.id,a.sha256);a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(json.dumps(q))
