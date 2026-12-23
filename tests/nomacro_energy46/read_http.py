"""Read original four-host products and independently audit new thermal graphs.

No downloaded binary is executed. All inherited objects are compared to their
actual accepted E45 HTTP bytes, and source/forcing/execution bindings are read
without reprojecting a closed scientific owner onto another HEAD.
"""
import argparse,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy35.read_http import extract
from tests.nomacro_energy46 import reference,retained,emit
from tests.nomacro_energy39.retained import archive,WIN
H=lambda b:hashlib.sha256(b).hexdigest();SCI='070057a109ee79c2a8a98cc34e103db7f87c802b';RUN=48311861293
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def read(path,sha,output):
 assert not git('status','--porcelain=v1','--untracked-files=all');body=path.read_bytes();assert H(body)==sha;output.mkdir(parents=True,exist_ok=False);root=output/'native';z=extract(body,root)
 api=json.loads((ROOT/'integration/nomacro-energy46/ORIGINAL_NATIVE_ARTIFACTS.json').read_bytes());entry=next(p for p in api['artifacts'] if p['digest']=='sha256:'+sha);assert len(body)==entry['size_in_bytes'] and entry['workflow_run']['head_sha']==api['source']==SCI and api['run']==RUN and len(api['jobs'])==4 and all(j['conclusion']=='success' for j in api['jobs'])
 bm=json.loads(z.read('build/BUILD.json'));scope=json.loads(z.read('SOURCE.json'));result=json.loads(z.read('trial/RESULT.json'));execution=json.loads(z.read('trial/EXECUTION.json'));em=json.loads(z.read('inputs/EMITTED46.json'));pin,opt=bm['compiler_sha256'],bm['optimization']
 assert bm['actual_source']==scope['actual_source']==execution['actual_execution_source']==result['actual_execution_source']==result['actual_build_source']==result['actual_reader_source']==em['actual_emission_source']==SCI
 assert scope['actual_canonical_metadata_baseline']=='ccfa5f31826ff35d645fac2b7c83089ca9a1a75c' and not scope['old_owners_replayed'] and scope['old_original_periods_executed']==0
 assert bm['compiler_executions']==2 and len(bm['invocations'])==2 and bm['invocations']==json.loads(z.read('build/INVOCATIONS.json')) and all(c['returncode']==0 for c in bm['invocations'])
 cmd=bm['invocations'][0]['argv'];assert '-c' in cmd and cmd[cmd.index('-c')+1].replace('\\','/').endswith('tests/nomacro_energy46/driver.f90') and '-'+opt in cmd and '-std=f2008' in cmd and '-fno-fast-math' in cmd
 assert len(bm['objects'])==7 and len(bm['reused_objects'])==6
 for n,sha_unit in bm['objects'].items():assert H(z.read('build/'+n))==sha_unit
 for n,sha_source in bm['sources'].items():
  b=git('cat-file','blob',SCI+':'+n);assert sha_source in [H(b),H(b.replace(b'\n',b'\r\n'))] and b==git('cat-file','blob','HEAD:'+n)
 old=archive(retained.DATA,'integration/nomacro-energy45/RAW/ENERGY45_CURRENT_RAW_V1.zip',retained.SHA);aid,old_sha=retained.PINS[pin,opt];old_body=old.read('native-main/'+aid+'.zip');assert H(old_body)==old_sha;oz=zipfile.ZipFile(io.BytesIO(old_body));assert oz.testzip() is None;old_build=oz.read('build/BUILD.json');ob=json.loads(old_build);assert ob['actual_source']==retained.SCI and ob['compiler_sha256']==pin and ob['optimization']==opt
 assert old_build==z.read('retained/BUILD.json') and H(old_build)==bm['original_E45_BUILD_sha256'];assert bm['retained_module_type_interface']==ob['retained_module_type_interface']
 for i in range(6):
  n=str(i)+'.o';assert oz.read('build/'+n)==z.read('retained/'+n)==z.read('build/'+n);r=bm['reused_objects'][n];assert r['sha256']==ob['objects'][n] and r['actual_predecessor_BUILD_sha256']==H(old_build)
  expected=ob['reused_objects'].get(n)
  if expected is None:expected=dict(original_actual_compilation_source=ob['actual_source'],unit=['src/process/mod_bare_surface_energy15.f90','src/process/mod_bare_atmosphere_soil45.f90'][i-4],original_actual_invocation=ob['invocations'][i-4])
  assert r['original_compilation_metadata']==expected and r['original_actual_compilation_source']==expected['original_actual_compilation_source'] and r['unit']==expected['unit'];actor=r['original_actual_compilation_source'];unit=r['unit'];assert git('cat-file','blob',actor+':'+unit)==git('cat-file','blob','HEAD:'+unit)
 for n in z.namelist():
  if n.startswith('build/') and n.endswith('.mod'):assert z.read(n)==oz.read(n)
 exe='thermal46.exe' if pin==WIN else 'thermal46';assert H(z.read('build/'+exe))==bm['executable_sha256']
 input_data=z.read('inputs/INPUT.dat');assert H(input_data)==em['input_sha256'];assert H(z.read('inputs/CASES.json'))==em['cases_sha256']
 # The prospective contract was hashed as actual checkout bytes. Linux LF and
 # Windows CRLF therefore bind different identities to exactly the same JSON
 # contract and numerical inputs. Preserve both genuine identities; no native
 # hash is replaced with the local Windows hash.
 contract=git('cat-file','blob',SCI+':tests/nomacro_energy46/CONTRACT_PROSPECTIVE_V1.json');assert em['binding']['contract_sha256'] in [H(contract),H(contract.replace(b'\n',b'\r\n'))]
 emitted=emit.emit(output/'independently-read-water-inputs');expected=(output/'independently-read-water-inputs/INPUT.dat').read_bytes();assert expected.splitlines()[0]==input_data.splitlines()[0] and expected.splitlines()[2:]==input_data.splitlines()[2:]
 expected_binding=dict(emitted['binding'],contract_sha256=em['binding']['contract_sha256']);assert expected_binding==em['binding'];input_identity=H(json.dumps(expected_binding,sort_keys=True,separators=(',',':')).encode());assert em['input_binding']==input_identity and input_data.splitlines()[1].decode()==input_identity
 cases=json.loads(z.read('inputs/CASES.json'));assert cases==json.loads((output/'independently-read-water-inputs/CASES.json').read_bytes())
 b=dict(input_binding=em['input_binding'],input_sha256=em['input_sha256'],build_sha256=H(z.read('build/BUILD.json')),exe_sha256=bm['executable_sha256'],actual_build_source=SCI,compiler_sha256=pin);identity=H(json.dumps(b,sort_keys=True,separators=(',',':')).encode());assert execution['binding']==result['binding']==b and execution['model_binding']==result['model_binding']==identity
 fresh={}
 assert len(execution['runs'])==3
 for run,(mode,first,count) in zip(execution['runs'],[('full',1,81),('cold',53,29),('refusal',29,2)]):
  assert run['mode']==mode and run['returncode']==0 and run['argv'][1:3]==[mode,identity] and H(z.read('trial/'+mode+'/STDOUT.txt'))==run['stdout_sha256'] and H(z.read('trial/'+mode+'/STDERR.txt'))==run['stderr_sha256'] and z.read('trial/'+mode+'/INPUT.dat')==input_data
  report=reference.inspect(root/'trial'/mode,cases,first);assert report==result['independent'][mode]==json.loads(z.read('trial/'+mode+'/INDEPENDENT.json')) and report['frames']==count;fresh[mode]=report
  for p in (root/'trial'/mode).glob('STATE-*.bin'):
   if mode!='full':assert p.read_bytes()==(root/'trial/full'/p.name).read_bytes()
 for n,record in result['files'].items():assert len(z.read('trial/'+n))==record['bytes'] and H(z.read('trial/'+n))==record['sha256']
 assert z.read('trial/full/FINAL_STATE.bin')==z.read('trial/cold/FINAL_STATE.bin') and z.read('trial/refusal/FINAL_STATE.bin')==z.read('trial/full/STATE-000030.bin') and z.read('trial/refusal/REFUSAL_BEFORE.bin')==z.read('trial/refusal/REFUSAL_AFTER.bin')
 wrong=json.loads(z.read('trial/wrong-binding/RETURN.json'));assert wrong['returncode']!=0 and wrong['wrong_model_binding']!=identity and b'CHECKPOINT_MODEL_OR_CONTEXT_REFUSAL' in z.read('trial/wrong-binding/STDERR.txt') and b'FRAME46' not in z.read('trial/wrong-binding/STDOUT.txt')
 assert result['cold_all_29_owned_states_exact'] and result['refusal_owned_state_all_bytes_exact'] and result['valid_retry_without_owned_restore_exact'] and result['wrong_model_binding_refused_before_frame'] and not result['whole_SWAP_energy_qualified'] and result['old_original_periods_executed']==result['excluded_pair_actual_selections']==0
 answer=dict(status='ORIGINAL_NATIVE_HTTP_SIX_ACTUAL_RETAINED_NUMERIC_PRODUCTS_FRESH_100_DIGIT_THERMAL34_FULL_ENERGY_COLD_REFUSAL_PASS',actual_reader_source=git('rev-parse','HEAD').decode().strip(),original_scientific_source=SCI,original_scientific_run=RUN,original_HTTP_id=entry['id'],original_HTTP_sha256=sha,compiler_sha256=pin,optimization=opt,actual_fresh_independent=fresh,actual_original_E45_HTTP_id=int(aid),actual_original_E45_HTTP_sha256=old_sha,retained_actual_numeric_products=6,new_compile_link_invocations=2,new_thermal_owned_cold_and_refusal_bytes_exact=True,no_downloaded_binary_executed=True,compiler_executions=0,model_periods_executed=0,whole_new_public_runtime_qualified=False,whole_application_empty_warm_ice_transition_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(answer,indent=2)+'\n');print({k:v for k,v in answer.items() if k!='actual_fresh_independent'});return answer
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--path',type=pathlib.Path,required=True);p.add_argument('--sha',required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.path,a.sha,a.output)
