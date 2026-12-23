"""Original native HTTP and original compiler products, fresh complete CV graph."""
import argparse,copy,functools,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy35.read_http import extract
from tests.nomacro_energy45 import retained,reference
from tests.nomacro_energy39 import retained as closed
H=lambda b:hashlib.sha256(b).hexdigest();SCI='bfbc097e450ef717e86bd18707116e056f74c236';RUN=48296400461;archive=functools.lru_cache(maxsize=3)(closed.archive)
def g(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def read(path,sha,output):
 assert not g('status','--porcelain=v1','--untracked-files=all');body=path.read_bytes();assert H(body)==sha;output.mkdir(exist_ok=False,parents=True);root=output/'native';z=extract(body,root)
 api=json.loads((ROOT/'integration/nomacro-energy45/ORIGINAL_NATIVE_ARTIFACTS.json').read_bytes());entry=next(p for p in api['artifacts'] if p['digest']=='sha256:'+sha);assert len(body)==entry['size_in_bytes'] and entry['workflow_run']['head_sha']==api['source']==SCI and api['run']==RUN and len(api['jobs'])==4 and all(j['conclusion']=='success' for j in api['jobs'])
 bm=json.loads(z.read('build/BUILD.json'));scope=json.loads(z.read('SOURCE.json'));report=json.loads(z.read('RESULT.json'));reuse=json.loads(z.read('retained/REUSED.json'));cb=json.loads(z.read('retained/closed/BUILD.json'));interface=json.loads(z.read('retained/interface/TYPE_INTERFACE.json'));pin,opt=bm['compiler_sha256'],bm['optimization']
 assert bm['actual_source']==scope['actual_source']==report['actual_scientific_source']==report['actual_build_source']==report['actual_reader_source']==SCI
 assert scope['baseline']=='808208eabf91008b406570ce5be60fdbf4e2c15c' and scope['baseline_role']=='ACTUAL_CANDIDATE_NOT_FORMAL_ADMISSION' and not scope['old_owner_HEAD_projected']
 assert len(bm['reused_objects'])==4 and len(bm['objects'])==7 and bm['compiler_executions']==4 and len(bm['invocations'])==4 and all(c['returncode']==0 for c in bm['invocations']);assert bm['invocations']==json.loads(z.read('build/INVOCATIONS.json'))
 for n,sha_unit in bm['objects'].items():assert H(z.read('build/'+n))==sha_unit
 for n,sha_source in bm['sources'].items():
  b=g('cat-file','blob',SCI+':'+n);assert sha_source in (H(b),H(b.replace(b'\n',b'\r\n'))) and b==g('cat-file','blob','HEAD:'+n)
 for i,u in enumerate(['src/process/mod_bare_surface_energy15.f90','src/process/mod_bare_atmosphere_soil45.f90','tests/nomacro_energy45/driver.f90']):
  cmd=bm['invocations'][i]['argv'];assert '-c' in cmd and cmd[cmd.index('-c')+1].replace('\\','/').endswith(u) and '-'+opt in cmd and ('-std=gnu' if i==0 else '-std=f2008') in cmd and '-fno-fast-math' in cmd
 old=archive(closed.DATA,'integration/nomacro-energy32/RAW/ENERGY32_CURRENT_RAW_V1.zip','517ce57dc70db313a7d51a5e5b1de02abd416e3f31da5f6620a27393cf8bffbb');aid=closed.PINS[(pin,opt)];old_http=old.read('native/'+aid+'.zip');oz=zipfile.ZipFile(io.BytesIO(old_http));assert oz.testzip() is None;old_build=oz.read('energy32/primitive/BUILD.json');assert json.loads(old_build)==cb and cb['actual_source']==closed.SCI32 and cb['compiler_sha256']==pin and cb['optimization']==opt
 assert len(cb['invocations'])==9 and all(c['returncode']==0 for c in cb['invocations']);assert H(old_build)==reuse['closed']['original_BUILD_sha256']
 for i,u in enumerate(list(cb['sources'])[:4]):
  n=str(i)+'.o';b=oz.read('energy32/primitive/'+n);assert b==z.read('build/'+n)==z.read('retained/closed/'+n) and H(b)==cb['objects'][n]==bm['reused_objects'][n]['sha256'];r=bm['reused_objects'][n];assert r['original_actual_compilation_source']==cb['actual_source'] and r['unit']==u and r['original_actual_invocation']==cb['invocations'][i]
  cmd=cb['invocations'][i]['argv'];assert '-c' in cmd and cmd[cmd.index('-c')+1].replace('\\','/').endswith(u) and '-'+opt in cmd
  assert g('cat-file','blob',cb['actual_source']+':'+u)==g('cat-file','blob','HEAD:'+u)
 raw39=archive(retained.DATA39,'integration/nomacro-energy39/RAW/ENERGY39_CURRENT_RAW_V1.zip','a39fc3e92987197aee783ce786993d4d429ccabbd330d9a50e57a76ea449393f');aid39=retained.PINS[(pin,opt)];h39=raw39.read('native-main/'+aid39+'.zip');z39=zipfile.ZipFile(io.BytesIO(h39));assert z39.testzip() is None;ib=z39.read('build/BUILD.json');im=json.loads(ib);assert im['actual_source']==retained.SCI39 and im['compiler_sha256']==pin and im['optimization']==opt
 assert ib==z.read('retained/interface/BUILD.json') and H(ib)==interface['original_BUILD_sha256'] and H(h39)==interface['original_HTTP_sha256'] and int(aid39)==interface['original_HTTP_id'] and interface['original_actual_compilation_source']==retained.SCI39 and interface['actual_compile_argv']==im['commands'][0]
 module=z39.read('build/mod_atmosphere_phase_soil39.mod');assert module==z.read('retained/interface/mod_atmosphere_phase_soil39.mod')==z.read('build/mod_atmosphere_phase_soil39.mod') and H(module)==interface['module_sha256'];assert interface['type_interface_only'] and not interface['old_atmosphere39_runtime_linked'];assert bm['retained_module_type_interface']==interface
 exe='bare45.exe' if pin==retained.WIN else 'bare45';assert H(z.read('build/'+exe))==bm['executable_sha256'];run=json.loads(z.read('trial/RUN.json'));assert run['actual_execution_source']==SCI and run['executable_sha256']==bm['executable_sha256'] and run['returncode']==0 and run['primary_cases']==list(range(1,33))
 cases=json.loads(g('cat-file','blob',SCI+':tests/nomacro_energy45/CASES_PROSPECTIVE_V1.json'))+json.loads(g('cat-file','blob',SCI+':tests/nomacro_energy45/ADDITIONAL_PROSPECTIVE_LINEAR_CONTROLS_V1.json'));assert cases==json.loads(z.read('trial/CASES.json'))
 fresh=reference.inspect(root/'trial',cases)
 for k,v in fresh.items():assert report[k]==v,k
 assert fresh['positive']==8 and fresh['negative']==24 and fresh['original_prospective_expectation_errors']==[2,7] and not fresh['original_eight_positive_expectation_claim']
 result=dict(status='ORIGINAL_NATIVE_HTTP_ACTUAL_COMPILER_CUSTODY_FRESH_DENSE_TRUE_OPTICAL_FULL_EXTERNAL_ENERGY_ALL_REAL_E15_PARENTS_PASS_WITH_DISCLOSED_INITIAL_EXPECTATION_ERRORS',actual_reader_source=g('rev-parse','HEAD').decode().strip(),original_scientific_source=SCI,original_scientific_run=RUN,original_HTTP_id=entry['id'],original_HTTP_sha256=sha,compiler_sha256=pin,optimization=opt,actual_fresh_independent=fresh,retained_actual_E32_products=4,literal_E15_GNU_and_new45_driver_f2008_compile_link_invocations=4,original_E15_zero_emissivity_entry_exact=report['original_E15_zero_emissivity_entry_exact'],all_input_observer_default_and_direct_retry_exact=report['all_input_bytes_observer_neutrality_refusal_defaults_and_direct_retry_exact'],original_E32_HTTP_id=int(aid),original_E32_HTTP_sha256=H(old_http),original_E39_HTTP_id=int(aid39),original_E39_HTTP_sha256=H(h39),whole_application_empty_warm_ice_transition_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_periods_executed=0,excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k!='actual_fresh_independent'});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--path',type=pathlib.Path,required=True);p.add_argument('--sha',required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.path,a.sha,a.output)
