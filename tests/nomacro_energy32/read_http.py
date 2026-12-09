"""Independent original HTTP custody and all real parent/prefix balances; no exe."""
import argparse,hashlib,io,json,pathlib,stat,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy32.run import SOURCES,scenarios
from tests.nomacro_energy32.reference import observe
from tests.nomacro_energy32.prefix import qualify,render
from tests.nomacro_energy32.source import BASE,tree
H=lambda b:hashlib.sha256(b).hexdigest()
PINS={'863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'}
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def source_pin(producer,path,pin):
 b=git('cat-file','blob',producer+':'+path);assert H(b)==pin or H(b.replace(b'\n',b'\r\n'))==pin,path
 assert b==git('cat-file','blob','HEAD:'+path),path
def read(path,sha,producer,artifact,output):
 body=path.read_bytes();assert H(body)==sha;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
 assert len(z.namelist())==len(set(z.namelist()))
 source=json.loads(z.read('SOURCE.json'));assert source['actual_head']==producer and source['baseline']==BASE and source['old_entries_preserved']==22088
 assert not source['old_owner_executed'] and not source['old_owner_HEAD_projected'] and source['excluded_pair_actual_selections']==0
 old,produced=tree(BASE),tree(producer)
 for name,row in old.items():assert produced.get(name)==row,name
 output.mkdir(exist_ok=False,parents=True);output=output.resolve()
 for item in z.infolist():
  name=item.filename;assert '\\' not in name and ':' not in name and not name.startswith('/') and '..' not in pathlib.PurePosixPath(name).parts
  assert not stat.S_ISLNK(item.external_attr>>16)
  if name=='SOURCE.json' or item.is_dir():continue
  assert name.startswith('energy32/');target=output/pathlib.PurePosixPath(name);assert target.resolve().is_relative_to(output)
  target.parent.mkdir(exist_ok=True,parents=True);assert not target.exists();target.write_bytes(z.read(name))
 primary=output/'energy32/primitive';prefix=output/'energy32/prefix';build=json.loads((primary/'BUILD.json').read_bytes());pbuild=json.loads((prefix/'BUILD.json').read_bytes())
 original=json.loads((primary/'RESULT.json').read_bytes());poriginal=json.loads((prefix/'RESULT.json').read_bytes())
 assert build['actual_source']==original['actual_source']==producer and build['optimization']==original['optimization']
 pin=build['compiler_sha256'];opt=build['optimization'];assert pin in PINS and opt in ['O0','O2'] and '15.2.0' in build['compiler_version']
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fcheck=all','-fno-fast-math','-ffpe-trap=zero,overflow'];assert build['flags']==flags
 assert list(build['sources'])==SOURCES and len(build['invocations'])==9 and set(build['objects'])=={str(i)+'.o' for i in range(8)}
 for name,p in {**build['sources'],**build['methods']}.items():source_pin(producer,name,p)
 for name in SOURCES[:6]:assert git('cat-file','blob',BASE+':'+name)==git('cat-file','blob',producer+':'+name)
 for i,(name,record) in enumerate(zip(SOURCES,build['invocations'][:8])):
  args=record['argv'];assert record['returncode']==0 and args[1:1+len(flags)]==flags
  at=args.index('-c');assert args[at+1].replace('\\','/').endswith('/'+name) and args[-2]=='-o' and args[-1].replace('\\','/').endswith('/'+str(i)+'.o')
  assert H((primary/(str(i)+'.o')).read_bytes())==build['objects'][str(i)+'.o']
  assert H((primary/(str(i)+'.stdout')).read_bytes())==record['stdout_sha256'] and H((primary/(str(i)+'.stderr')).read_bytes())==record['stderr_sha256']
 link=build['invocations'][8];assert link['returncode']==0 and link['argv'][1:1+len(flags)]==flags
 assert [x.replace('\\','/').rsplit('/',1)[-1] for x in link['argv'][1+len(flags):-2]]==[str(i)+'.o' for i in range(8)] and link['argv'][-2]=='-o'
 assert H((primary/'link.stdout').read_bytes())==link['stdout_sha256'] and H((primary/'link.stderr').read_bytes())==link['stderr_sha256']
 executable='contact32.exe' if pin.startswith('8635') else 'contact32';assert H((primary/executable).read_bytes())==build['executable_sha256']
 execution=json.loads((primary/'EXECUTION.json').read_bytes());assert execution['returncode']==0 and execution['actual_source']==producer and execution['executable_sha256']==build['executable_sha256'] and execution['scalar_probe_ordinals_are_not_model_days']
 cases=scenarios();assert json.loads((primary/'SCENARIOS.json').read_bytes())==cases
 order=['mode','cp','tmin','tmax','known','owner','liquid','ice','t','q','hknown','k'];request=str(len(cases))+'\n'+'\n'.join(' '.join(str(c['input'][k]) for k in order) for c in cases)+'\n'
 assert (primary/'REQUEST.txt').read_bytes().replace(b'\r\n',b'\n')==request.encode()
 assert pbuild['actual_new_caller_source']==pbuild['parent_original_actual_source']==producer
 assert pbuild['parent_BUILD']==build and pbuild['parent_BUILD_sha256']==H((primary/'BUILD.json').read_bytes())
 assert pbuild['compiler_sha256']==pin and pbuild['optimization']==opt and pbuild['flags']==flags
 assert set(pbuild['actual_imported_objects'])=={str(i)+'.o' for i in range(7)}
 for name,p in pbuild['actual_imported_objects'].items():assert p==build['objects'][name]==H((primary/name).read_bytes())
 assert pbuild['actual_imported_modules']
 for name,p in pbuild['actual_imported_modules'].items():assert H((primary/name).read_bytes())==p
 for name,p in pbuild['method_sources'].items():source_pin(producer,name,p)
 caller,identity=render();assert caller==(prefix/'caller.f90').read_bytes() and H(caller)==pbuild['generated_caller_sha256']
 assert pbuild['render_identity']['literal_helper_body_sha256']==identity['literal_helper_body_sha256'] and not pbuild['render_identity']['physical_kernel_copied']
 assert pbuild['render_identity']['original_neutral_driver_sha256']==build['sources']['tests/nomacro_energy32/driver.f90']
 assert H((prefix/'caller.o').read_bytes())==pbuild['new_caller_object_sha256'] and len(pbuild['invocations'])==2
 first,last=pbuild['invocations'];assert first['returncode']==last['returncode']==0
 assert first['argv'][1:1+len(flags)]==last['argv'][1:1+len(flags)]==flags
 assert first['argv'][first['argv'].index('-c')+1].replace('\\','/').endswith('/caller.f90')
 assert [x.replace('\\','/').rsplit('/',1)[-1] for x in last['argv'][1+len(flags):-2]]==[str(i)+'.o' for i in range(7)]+['caller.o']
 pexe='prefix32.exe' if pin.startswith('8635') else 'prefix32';assert H((prefix/pexe).read_bytes())==pbuild['executable_sha256']
 for route in ['hot','cold','retry']:
  q=json.loads((prefix/route/'EXECUTION.json').read_bytes());assert q['returncode']==0 and q['executable_sha256']==pbuild['executable_sha256'] and q['argv'][1]==route and q['role']=='TEST_EXPLICIT_CALLER_STATE_NOT_APPLICATION_NATIVE'
  assert q['argv'][0].replace('\\','/').endswith('/'+pexe)
  if route!='hot':assert (prefix/route/'IMPORTED_TEST_STATE.bin').read_bytes()==(prefix/'hot/accepted-step-2.bin').read_bytes()
 fresh=observe(primary,cases)
 for name,value in fresh.items():assert original[name]==value,name
 pfresh=qualify(prefix,write_reports=False)
 for name,value in pfresh.items():assert poriginal[name]==value,name
 assert original['actual_objects']==8 and original['actual_compile_link_invocations']==9 and original['actual_input_preservation_observer_neutrality_and_complete_retry_exact']
 assert poriginal['actual_new_caller_source']==producer and poriginal['parent_original_actual_source']==producer
 assert poriginal['new_driver_compile_link_invocations']==2 and poriginal['unchanged_actual_numerical_objects_reused']==7
 for obj in [build,pbuild,original,poriginal]:assert obj['original_B1_units_compiled']==0 if 'original_B1_units_compiled' in obj else True
 assert original['old_model_periods_repeated']==poriginal['old_model_periods_repeated']==0
 result=dict(status='ORIGINAL_NATIVE_HTTP_ACTUAL_JOINT_SOIL_PHASE_PARENT_AND_WHOLE_PREFIX_FRESH_PROCESS_RESTORE_RETRY_CUSTODY_PASS',artifact_id=str(artifact),original_HTTP_bytes=len(body),original_HTTP_sha256=sha,actual_scientific_source=producer,actual_reader_source=git('rev-parse','HEAD').decode().strip(),compiler_sha256=pin,optimization=opt,actual_primary_objects_checked=8,actual_new_prefix_caller_objects_checked=1,actual_prefix_numerical_objects_reused_exact=7,actual_parent_module_interfaces_checked=len(pbuild['actual_imported_modules']),positive_component_cases=fresh['positive_cases'],negative_component_cases=fresh['negative_cases'],actual_component_soil_parent_frames=fresh['actual_soil_parent_frames'],actual_component_phase_parent_frames=fresh['actual_phase_parent_frames'],maximum_soil_cell_J_cm2=fresh['maximum_soil_cell_J_cm2'],maximum_component_phase_energy_J_m2=fresh['maximum_phase_energy_J_m2'],maximum_whole_component_energy_J_m2=fresh['maximum_whole_external_energy_J_m2'],maximum_whole_origin_prefix_energy_J_m2=pfresh['maximum_prefix_residual_J_m2'],complete_hot_cold_and_retry_result_and_physical_state_bytes_exact=True,actual_post_soil_refusal_input_bytes_exact=True,restored_liquid_kg_m2=pfresh['restored_liquid_kg_m2'],restored_ice_kg_m2=pfresh['restored_ice_kg_m2'],compiler_executions=0,production_model_executions=0,application_native_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--zip',type=pathlib.Path,required=True);p.add_argument('--sha256',required=True);p.add_argument('--producer',required=True);p.add_argument('--artifact-id',required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.zip,a.sha256,a.producer,a.artifact_id,a.output)
