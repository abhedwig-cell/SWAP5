"""Independent actual E36 original HTTP, retained original objects and every energy join."""
import argparse,contextlib,functools,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy35.read_http import extract
from tests.nomacro_energy35.retained import PINS as E34_PINS
from tests.nomacro_energy36 import retained
from tests.nomacro_energy36.read_application import read as energy,native
from tests.nomacro_energy36.qualify import files
from app.soil_energy08.protocol import frames
H=lambda b:hashlib.sha256(b).hexdigest();archive=functools.lru_cache(maxsize=3)(retained.archive)
SCI='569198dc71c07daae25fe627fd07f645fc695365';BASE='90f4c5f90ffd7e18be2faf69a9e2d0616254d2c9'
@functools.lru_cache(maxsize=256)
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def read(path,sha,output):
 body=path.read_bytes();assert H(body)==sha;output.mkdir(exist_ok=False,parents=True);root=output/'native';z=extract(body,root)
 api=json.loads((ROOT/'integration/nomacro-energy36/ORIGINAL_NATIVE_ARTIFACTS.json').read_bytes());entry=next(p for p in api['artifacts'] if p['digest']=='sha256:'+sha)
 assert len(body)==entry['size_in_bytes'] and entry['workflow_run']['head_sha']==SCI and api['source']==SCI and api['run']==48231759405
 assert len(api['jobs'])==4 and all(j['conclusion']=='success' for j in api['jobs'])
 build=json.loads((root/'build/BUILD.json').read_bytes());scope=json.loads((root/'SOURCE.json').read_bytes());reused=json.loads((root/'retained/REUSED.json').read_bytes());report=json.loads((root/'RESULT.json').read_bytes())
 assert scope['actual_head']==build['actual_source']==report['actual_scientific_source']==report['actual_reader_source']==report['actual_build_source']==SCI
 assert scope['baseline']==BASE and not scope['old_owner_HEAD_projected']
 pin,opt=build['compiler_sha256'],build['optimization'];aid,pcid=retained.PINS[(pin,opt)]
 assert len(build['objects'])==91 and len(build['reused_objects'])==83 and build['compiler_executions']==9
 assert build['changed_owner_optimization']==build['retained_E30_optimization']==opt
 assert build['original_provider_recompiled'] and build['recompiled_provider_units']==['integral.f90'] and not build['original_B1_numerical_bodies_recompiled']
 assert not build['original_kernel_recompiled'] and not build['old_numerical_phase_units_recompiled']
 for name,p in {**build['sources'],**build['runtime_sources']}.items():
  b=git('cat-file','blob',SCI+':'+name);assert p in (H(b),H(b.replace(b'\n',b'\r\n')))
  if name.endswith('.f90'):assert b==git('cat-file','blob','HEAD:'+name)
 for name,p in build['objects'].items():assert H((root/'build'/name).read_bytes())==p
 for name,p in build['generated'].items():assert H((root/'build'/name).read_bytes())==p
 emitted=json.loads((root/'emitted/EMITTED36.json').read_bytes());assert emitted['generated_closure']==build['generated_normalized_closure'] and emitted['input_inventory']==build['input_inventory']
 commands=json.loads((root/'build/COMMANDS.json').read_bytes());assert commands==build['commands'] and len(commands)==9
 assert all('-'+opt in commands[i] for i in range(8))
 for index,label in enumerate(['observer','runtime','hybrid_age_output_state','integral','macropore','swap','swap_main','original_temperature36']):
  c=commands[index];assert '-c' in c
  assert (root/'build'/(label+'.stdout')).read_bytes()==(root/'build'/(label+'.stderr')).read_bytes()==b''
 assert commands[-1][1]=='-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature'
 old=archive(retained.E35,'integration/nomacro-energy35/RAW/ENERGY35_CURRENT_RAW_V1.zip','dbe9eb3a8cd0674a7430275bfa0a13b239c07abb06e37e164c32e4a18a6b1b72')
 oldbody=old.read('native-main/'+aid+'.zip');oz=zipfile.ZipFile(io.BytesIO(oldbody));assert oz.testzip() is None;ob=json.loads(oz.read('build/BUILD.json'))
 assert ob['actual_source']==retained.SCI35 and ob['compiler_sha256']==pin and ob['optimization']==opt
 assert H(oz.read('build/BUILD.json'))==build['original_E35_BUILD_sha256']==reused['original_actors']['previous']['actual_original_BUILD_sha256']
 ancestor=archive('9e75b04eb5dc7dbec03b2077ffe04108169cbbf6','integration/nomacro-energy34/RAW/ENERGY34_CURRENT_RAW_V1.zip','fb2445b89230aa24c29ab637b5193ab6620be86dc9e6469361d497b021578c92')
 ab=zipfile.ZipFile(io.BytesIO(ancestor.read('native-main/'+E34_PINS[(pin,opt)]+'.zip')));assert ab.testzip() is None;origin=json.loads(ab.read('build/BUILD.json'))
 assert H(ab.read('build/BUILD.json'))==ob['original_E34_BUILD_sha256']==build['resolved_E34_numerical_origin_BUILD_sha256']
 contact=archive(retained.E32,'integration/nomacro-energy32/RAW/ENERGY32_CURRENT_RAW_V1.zip','517ce57dc70db313a7d51a5e5b1de02abd416e3f31da5f6620a27393cf8bffbb')
 pcb=contact.read('native/'+pcid+'.zip');pcz=zipfile.ZipFile(io.BytesIO(pcb));assert pcz.testzip() is None;pm=json.loads(pcz.read('energy32/primitive/BUILD.json'))
 assert pm['actual_source']==retained.SCI32 and pm['compiler_sha256']==pin and pm['optimization']==opt
 assert H(pcz.read('energy32/primitive/BUILD.json'))==build['original_E32_BUILD_sha256']==reused['original_actors']['contact']['actual_original_BUILD_sha256']
 actors=set()
 for name,p in build['reused_objects'].items():
  if name=='phase_soil32.o':
   actual=pcz.read('energy32/primitive/6.o');assert p['original_actual_compiled_source']==pm['actual_source'] and p['original_flags']==pm['flags']
  else:
   actual=oz.read('build/'+name);assert actual==ab.read('build/'+name) and H(actual)==ob['objects'][name]==origin['objects'][name]
   orig=origin['reused_objects'][name];assert p['original_actual_compiled_source']==orig['original_actual_compiled_source'] and p['borrowed_E35_source']==ob['actual_source']
   actors.add(p['original_actual_compiled_source'])
  assert actual==(root/'build'/name).read_bytes() and H(actual)==p['sha256']
 for name in ['mod_soil_energy08.mod','mod_pure_water_phase31.mod']:
  assert pcz.read('energy32/primitive/'+name)==oz.read('build/'+name)==(root/'build'/name).read_bytes()
 assert pcz.read('energy32/primitive/mod_phase_soil_contact32.mod')==(root/'build/mod_phase_soil_contact32.mod').read_bytes()
 unit='src/process/mod_phase_soil_contact32.f90';assert git('cat-file','blob',pm['actual_source']+':'+unit)==git('cat-file','blob','HEAD:'+unit)
 kernel='day_kernel.exe' if pin==retained.WIN else 'day_kernel';publisher='restart_publish.dll' if pin==retained.WIN else 'restart_publish.so';exe='energy36-donor.exe' if pin==retained.WIN else 'energy36-donor'
 assert H((root/'build'/exe).read_bytes())==build['donor_sha256']
 assert (root/'build'/kernel).read_bytes()==oz.read('build/'+kernel) and H((root/'build'/kernel).read_bytes())==build['kernel_sha256']
 assert (root/'build'/publisher).read_bytes()==oz.read('build/'+publisher)
 # The old broad summary flag is retained; actual nine commands and BUILD
 # explicitly account for generated calendar and dependent integral consumers.
 assert report['old_provider_or_kernel_compiled'] is False
 note=json.loads((ROOT/'integration/nomacro-energy36/METHOD_METADATA_DELTA.json').read_bytes());original=git('cat-file','blob',SCI+':'+note['path']).decode();current=(ROOT/note['path']).read_text();assert current.replace(note['current_fragment'],note['original_fragment'],1)==original
 primary=root/'full';suite=root/'suite';forcing=root/'scenario/energy36.dat';independent=output/'independent';independent.mkdir();reports={}
 with contextlib.redirect_stdout(io.StringIO()):reports['full']=energy(primary,forcing,independent/'full.json')
 assert reports['full']==json.loads((suite/'FULL_INDEPENDENT.json').read_bytes())
 full=list(frames(primary/'original/energy08-trace.txt'));clock=native(primary/'accepted-column-1-day-1.zip')['clock'];suffix=[r for r in full if r[0]>=clock]
 for label,published in [('cold-1','COLD_1_INDEPENDENT.json'),('retry-2','RETRY_2_INDEPENDENT.json')]:
  p=suite/label;assert list(frames(p/'original/energy08-trace.txt'))==suffix
  assert files(p/'accepted-column-1-day-2.zip')==files(primary/'accepted-column-1-day-2.zip')
  for name in ['energy36-phase-2.bin','energy36-phase-input-2.txt','energy36-original-demand-2.txt']:assert (p/'original'/name).read_bytes()==(primary/'original'/name).read_bytes()
  with contextlib.redirect_stdout(io.StringIO()):reports[label]=energy(p,forcing,independent/(label+'.json'))
  assert reports[label]==json.loads((suite/published).read_bytes())
 late=suite/'late-2';assert list(frames(late/'original/energy08-trace.txt'))==suffix and suffix
 before=(late/'original/energy36-accepted-before.bin').read_bytes();after=(late/'original/energy36-accepted-after.bin').read_bytes();assert before==after and H(before)==report['actual_post_soil_refusals']['2']['accepted_bytes_sha256']
 assert b'E36 late full daily/period energy refusal after actual thermal work' in (late/'original/donor.stderr').read_bytes()
 for p in [late,suite/'pending-native']:
  assert not list(p.glob('accepted-column-*.zip')) and not (p/'original/macro.bin').exists()
 assert not (suite/'pending-native/original/energy08-trace.txt').exists()
 assert b'E36 native requires closed accepted day before opening writer' in (suite/'pending-native/original/donor.stderr').read_bytes()
 assert len(full)==report['primary_steps'] and report['actual_post_soil_refusals']['2']['actual_completed_thermal_steps']==len(suffix)
 result=dict(status='ORIGINAL_NATIVE_HTTP_RESOLVED_PHASE_SOIL_CONTACT_SUBLIMATION_BOTTOM_FULL_ENERGY_COLD_REFUSAL_AND_ACTUAL_OBJECT_PROVENANCE_PASS',actual_reader_source=git('rev-parse','HEAD').decode().strip(),original_scientific_source=SCI,original_scientific_run=48231759405,original_HTTP_id=entry['id'],original_HTTP_sha256=sha,compiler_sha256=pin,optimization=opt,actual_thermal_steps=len(full),maximum_cell_J_cm2=reports['full']['maximum_cell_J_cm2'],maximum_full_origin_prefix_J_cm2=reports['full']['maximum_full_origin_prefix_J_cm2'],actual_original_numerical_compilation_actors=sorted(actors),original_E32_contact_compilation_actor=pm['actual_source'],retained_objects=83,new_compile_link_invocations=9,actual_generated_calendar_and_integral_recompiled=True,original_broad_compile_summary_flag_preserved_with_exact_command_correction=True,complete_native_cold_and_clean_worker_retry_exact=True,owned_accepted_bytes_unchanged_after_actual_soil=True,old_primary_periods_repeated=0,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['path','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--sha',required=True);a=p.parse_args();read(a.path,a.sha,a.output)
