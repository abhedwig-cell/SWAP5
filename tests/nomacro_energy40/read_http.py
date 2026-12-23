"""Independent actual E40 original HTTP, retained original objects and every energy join."""
import argparse,contextlib,functools,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy35.read_http import extract
from tests.nomacro_energy35.retained import PINS as E34_PINS
from tests.nomacro_energy40 import retained
from tests.nomacro_energy40.read_application import read as energy,native
from tests.nomacro_energy40.qualify import files
from app.soil_energy08.protocol import frames
H=lambda b:hashlib.sha256(b).hexdigest();archive=functools.lru_cache(maxsize=3)(retained.archive)
SCI='119435762c9c4a0894c525c11cf61785088d68de';BASE='9e086202d161e1d19e752a9b65b77d03927e6415'
@functools.lru_cache(maxsize=256)
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def read(path,sha,output):
 assert not git('status','--porcelain=v1','--untracked-files=all')
 body=path.read_bytes();assert H(body)==sha;output.mkdir(exist_ok=False,parents=True);root=output/'native';z=extract(body,root)
 api=json.loads((ROOT/'integration/nomacro-energy40/ORIGINAL_NATIVE_ARTIFACTS.json').read_bytes());entry=next(p for p in api['artifacts'] if p['digest']=='sha256:'+sha)
 assert len(body)==entry['size_in_bytes'] and entry['workflow_run']['head_sha']==SCI and api['source']==SCI and api['run']==48255202085
 assert len(api['jobs'])==4 and all(j['conclusion']=='success' for j in api['jobs'])
 build=json.loads((root/'build/BUILD.json').read_bytes());scope=json.loads((root/'SOURCE.json').read_bytes());reused=json.loads((root/'retained/REUSED.json').read_bytes());report=json.loads((root/'RESULT.json').read_bytes())
 assert scope['actual_head']==build['actual_source']==report['actual_scientific_source']==report['actual_reader_source']==report['actual_build_source']==SCI
 assert scope['baseline']==BASE and not scope['old_owner_HEAD_projected']
 pin,opt=build['compiler_sha256'],build['optimization'];aid,pcid=retained.PINS[(pin,opt)]
 assert len(build['objects'])==92 and len(build['reused_objects'])==84 and build['compiler_executions']==9
 assert build['changed_owner_optimization']==build['retained_E30_optimization']==opt
 assert build['original_provider_recompiled'] and build['recompiled_provider_units']==['integral.f90'] and not build['original_B1_numerical_bodies_recompiled']
 assert not build['original_kernel_recompiled'] and not build['old_numerical_phase_units_recompiled']
 for name,p in {**build['sources'],**build['runtime_sources']}.items():
  b=git('cat-file','blob',SCI+':'+name);assert p in (H(b),H(b.replace(b'\n',b'\r\n')))
  if name.endswith('.f90'):assert b==git('cat-file','blob','HEAD:'+name)
 for name,p in build['objects'].items():assert H((root/'build'/name).read_bytes())==p
 for name,p in build['generated'].items():assert H((root/'build'/name).read_bytes())==p
 emitted=json.loads((root/'emitted/EMITTED40.json').read_bytes());assert emitted['generated_closure']==build['generated_normalized_closure'] and emitted['input_inventory']==build['input_inventory']
 commands=json.loads((root/'build/COMMANDS.json').read_bytes());assert commands==build['commands'] and len(commands)==9
 assert all('-'+opt in commands[i] for i in range(8))
 for index,label in enumerate(['observer','runtime','hybrid_age_output_state','integral','macropore','swap','swap_main','original_temperature40']):
  c=commands[index];assert '-c' in c
  assert (root/'build'/(label+'.stdout')).read_bytes()==(root/'build'/(label+'.stderr')).read_bytes()==b''
 assert commands[-1][1]=='-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature'
 old=archive(retained.E37,'integration/nomacro-energy37/RAW/ENERGY37_CURRENT_RAW_V1.zip','7fd100781903acbf542efed961a0b8c93e8240a0abeab4d61f2d0f3bd486af1b')
 oldbody=old.read('native-main/'+aid+'.zip');oz=zipfile.ZipFile(io.BytesIO(oldbody));assert oz.testzip() is None;ob=json.loads(oz.read('build/BUILD.json'))
 assert ob['actual_source']==retained.SCI37 and ob['compiler_sha256']==pin and ob['optimization']==opt
 assert H(oz.read('build/BUILD.json'))==build['original_E36_BUILD_sha256']==reused['original_actors']['previous']['actual_original_BUILD_sha256']
 contact=archive(retained.E39,'integration/nomacro-energy39/RAW/ENERGY39_CURRENT_RAW_V1.zip','a39fc3e92987197aee783ce786993d4d429ccabbd330d9a50e57a76ea449393f')
 pcb=contact.read('native-main/'+pcid+'.zip');pcz=zipfile.ZipFile(io.BytesIO(pcb));assert pcz.testzip() is None;pm=json.loads(pcz.read('build/BUILD.json'))
 assert pm['actual_source']==retained.SCI39 and pm['compiler_sha256']==pin and pm['optimization']==opt
 assert H(pcz.read('build/BUILD.json'))==build['reused_objects']['atmosphere39.o']['original_BUILD_sha256']==reused['original_actors']['contact']['actual_original_BUILD_sha256']
 actors=set()
 for name,p in build['reused_objects'].items():
  actual=(root/'build'/name).read_bytes();assert H(actual)==p['sha256']
  if name=='atmosphere39.o':
   assert actual==pcz.read('build/6.o') and H(actual)==pm['objects']['6.o'] and p['original_actual_compiled_source']==pm['actual_source'] and p['original_flags']==pm['flags']
   actors.add(p['original_actual_compiled_source']);continue
  assert actual==oz.read('build/'+name) and H(actual)==ob['objects'][name]
  orig=ob['reused_objects'][name]
  for key,value in orig.items():
   if key not in ['original_path','borrowed_E36_source']:assert p[key]==value,(name,key)
  assert p['borrowed_E36_source']==ob['actual_source'];actors.add(p['original_actual_compiled_source'])
 for name in ['mod_soil_energy08.mod','mod_pure_water_phase31.mod']:
  assert pcz.read('build/'+name)==oz.read('build/'+name)==(root/'build'/name).read_bytes()
 assert pcz.read('build/mod_atmosphere_phase_soil39.mod')==(root/'build/mod_atmosphere_phase_soil39.mod').read_bytes()
 unit='src/process/mod_atmosphere_phase_soil39.f90';assert git('cat-file','blob',pm['actual_source']+':'+unit)==git('cat-file','blob','HEAD:'+unit)
 kernel='day_kernel.exe' if pin==retained.WIN else 'day_kernel';publisher='restart_publish.dll' if pin==retained.WIN else 'restart_publish.so';exe='energy40-donor.exe' if pin==retained.WIN else 'energy40-donor'
 assert H((root/'build'/exe).read_bytes())==build['donor_sha256']
 assert (root/'build'/kernel).read_bytes()==oz.read('build/'+kernel) and H((root/'build'/kernel).read_bytes())==build['kernel_sha256']
 assert (root/'build'/publisher).read_bytes()==oz.read('build/'+publisher)
 assert not report['old_physical_numerical_units_compiled'] and not report['original_day_kernel_compiled'] and report['generated_calendar_and_dependent_integral_compiled'] and not report['old_phase_numeric_units_compiled']
 primary=root/'full';suite=root/'suite';forcing=root/'scenario/energy40.dat';independent=output/'independent';independent.mkdir();reports={}
 with contextlib.redirect_stdout(io.StringIO()):reports['full']=energy(primary,forcing,independent/'full.json')
 assert reports['full']==json.loads((suite/'FULL_INDEPENDENT.json').read_bytes())
 full=list(frames(primary/'original/energy08-trace.txt'))
 for label,published,cut in [('cold-1','COLD_1_INDEPENDENT.json',1),('cold-2','COLD_2_INDEPENDENT.json',2),('retry-2','RETRY_2_INDEPENDENT.json',1),('retry-3','RETRY_3_INDEPENDENT.json',2)]:
  p=suite/label;clock=native(primary/f'accepted-column-1-day-{cut}.zip')['clock'];suffix=[r for r in full if r[0]>=clock]
  assert list(frames(p/'original/energy08-trace.txt'))==suffix
  for day in range(cut+1,4):
   assert files(p/f'accepted-column-1-day-{day}.zip')==files(primary/f'accepted-column-1-day-{day}.zip')
   for name in [f'energy40-phase-{day}.bin',f'energy40-phase-input-{day}.txt',f'energy40-original-demand-{day}.txt']:assert (p/'original'/name).read_bytes()==(primary/'original'/name).read_bytes()
  with contextlib.redirect_stdout(io.StringIO()):reports[label]=energy(p,forcing,independent/(label.replace('/','-')+'.json'))
  assert reports[label]==json.loads((suite/published).read_bytes())
 for day in (2,3):
  late=suite/f'late-{day}';clock=native(primary/f'accepted-column-1-day-{day-1}.zip')['clock'];suffix=[r for r in full if clock<=r[0]<clock+1]
  assert list(frames(late/'original/energy08-trace.txt'))==suffix and suffix
  before=(late/'original/energy40-accepted-before.bin').read_bytes();after=(late/'original/energy40-accepted-after.bin').read_bytes();assert before==after and H(before)==report['actual_post_soil_refusals'][str(day)]['accepted_bytes_sha256']
  assert b'E40 late full daily/period energy refusal after actual thermal work' in (late/'original/donor.stderr').read_bytes()
  assert report['actual_post_soil_refusals'][str(day)]['actual_completed_thermal_steps']==len(suffix)
 for p in [suite/'late-2',suite/'late-3',suite/'pending-native']:
  assert not list(p.glob('accepted-column-*.zip')) and not (p/'original/macro.bin').exists()
 for name in ['pending-native']:assert not (suite/name/'original/energy08-trace.txt').exists()
 assert b'E40 native requires closed accepted day before opening writer' in (suite/'pending-native/original/donor.stderr').read_bytes()
 assert len(full)==report['primary_steps']
 result=dict(status='ORIGINAL_NATIVE_HTTP_RADIATIVE_OPEN_PHASE_ORIGINAL_WATER_BOTTOM_FULL_ENERGY_COLD_REFUSAL_AND_ACTUAL_OBJECT_PROVENANCE_PASS',actual_reader_source=git('rev-parse','HEAD').decode().strip(),original_scientific_source=SCI,original_scientific_run=48255202085,original_HTTP_id=entry['id'],original_HTTP_sha256=sha,compiler_sha256=pin,optimization=opt,actual_thermal_steps=len(full),maximum_cell_J_cm2=reports['full']['maximum_cell_J_cm2'],maximum_full_origin_prefix_J_cm2=reports['full']['maximum_full_origin_prefix_J_cm2'],actual_original_numerical_compilation_actors=sorted(actors),original_E39_atmosphere_compilation_actor=pm['actual_source'],retained_objects=84,new_compile_link_invocations=9,actual_generated_calendar_and_integral_recompiled=True,actual_nonlinear_atmosphere_phase_original_water_full_origin_independently_read=True,complete_native_cold_and_clean_worker_retry_exact=True,owned_accepted_bytes_unchanged_after_actual_soil=True,old_primary_periods_repeated=0,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['path','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--sha',required=True);a=p.parse_args();read(a.path,a.sha,a.output)
