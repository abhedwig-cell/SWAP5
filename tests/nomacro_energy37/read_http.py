"""Independent actual E37 original HTTP, retained original objects and every energy join."""
import argparse,contextlib,functools,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy35.read_http import extract
from tests.nomacro_energy35.retained import PINS as E34_PINS
from tests.nomacro_energy37 import retained
from tests.nomacro_energy37.read_application import read as energy,native
from tests.nomacro_energy37.qualify import files
from app.soil_energy08.protocol import frames
H=lambda b:hashlib.sha256(b).hexdigest();archive=functools.lru_cache(maxsize=3)(retained.archive)
SCI='cb3851a5969901ea471673826eae3d2ab18cef10';BASE='adfd79d271c8c354de4c9dad85260f65fda8ab49'
@functools.lru_cache(maxsize=256)
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def read(path,sha,output):
 body=path.read_bytes();assert H(body)==sha;output.mkdir(exist_ok=False,parents=True);root=output/'native';z=extract(body,root)
 api=json.loads((ROOT/'integration/nomacro-energy37/ORIGINAL_NATIVE_ARTIFACTS.json').read_bytes());entry=next(p for p in api['artifacts'] if p['digest']=='sha256:'+sha)
 assert len(body)==entry['size_in_bytes'] and entry['workflow_run']['head_sha']==SCI and api['source']==SCI and api['run']==48239677748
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
 emitted=json.loads((root/'emitted/EMITTED37.json').read_bytes());assert emitted['generated_closure']==build['generated_normalized_closure'] and emitted['input_inventory']==build['input_inventory']
 commands=json.loads((root/'build/COMMANDS.json').read_bytes());assert commands==build['commands'] and len(commands)==9
 assert all('-'+opt in commands[i] for i in range(8))
 for index,label in enumerate(['observer','runtime','hybrid_age_output_state','integral','macropore','swap','swap_main','original_temperature37']):
  c=commands[index];assert '-c' in c
  assert (root/'build'/(label+'.stdout')).read_bytes()==(root/'build'/(label+'.stderr')).read_bytes()==b''
 assert commands[-1][1]=='-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature'
 old=archive(retained.E36,'integration/nomacro-energy36/RAW/ENERGY36_CURRENT_RAW_V1.zip','04f12db7949a2f44d06e9854109e3bb8c4f71371670241e12829248c78ace144')
 oldbody=old.read('native-main/'+aid+'.zip');oz=zipfile.ZipFile(io.BytesIO(oldbody));assert oz.testzip() is None;ob=json.loads(oz.read('build/BUILD.json'))
 assert ob['actual_source']==retained.SCI36 and ob['compiler_sha256']==pin and ob['optimization']==opt
 assert H(oz.read('build/BUILD.json'))==build['original_E36_BUILD_sha256']==reused['original_actors']['previous']['actual_original_BUILD_sha256']
 contact=archive(retained.E32,'integration/nomacro-energy32/RAW/ENERGY32_CURRENT_RAW_V1.zip','517ce57dc70db313a7d51a5e5b1de02abd416e3f31da5f6620a27393cf8bffbb')
 pcb=contact.read('native/'+pcid+'.zip');pcz=zipfile.ZipFile(io.BytesIO(pcb));assert pcz.testzip() is None;pm=json.loads(pcz.read('energy32/primitive/BUILD.json'))
 assert pm['actual_source']==retained.SCI32 and pm['compiler_sha256']==pin and pm['optimization']==opt
 assert H(pcz.read('energy32/primitive/BUILD.json'))==build['original_E32_BUILD_sha256']==reused['original_actors']['contact']['actual_original_BUILD_sha256']
 actors=set()
 for name,p in build['reused_objects'].items():
  actual=oz.read('build/'+name);assert H(actual)==ob['objects'][name] and actual==(root/'build'/name).read_bytes() and H(actual)==p['sha256']
  orig=ob['reused_objects'][name]
  for key,value in orig.items():
   if key not in ['original_path','borrowed_E36_source']:assert p[key]==value,(name,key)
  assert p['borrowed_E36_source']==ob['actual_source'];actors.add(p['original_actual_compiled_source'])
  if name=='phase_soil32.o':assert actual==pcz.read('energy32/primitive/6.o') and p['original_actual_compiled_source']==pm['actual_source'] and p['original_flags']==pm['flags']
 for name in ['mod_soil_energy08.mod','mod_pure_water_phase31.mod']:
  assert pcz.read('energy32/primitive/'+name)==oz.read('build/'+name)==(root/'build'/name).read_bytes()
 assert pcz.read('energy32/primitive/mod_phase_soil_contact32.mod')==(root/'build/mod_phase_soil_contact32.mod').read_bytes()
 unit='src/process/mod_phase_soil_contact32.f90';assert git('cat-file','blob',pm['actual_source']+':'+unit)==git('cat-file','blob','HEAD:'+unit)
 kernel='day_kernel.exe' if pin==retained.WIN else 'day_kernel';publisher='restart_publish.dll' if pin==retained.WIN else 'restart_publish.so';exe='energy37-donor.exe' if pin==retained.WIN else 'energy37-donor'
 assert H((root/'build'/exe).read_bytes())==build['donor_sha256']
 assert (root/'build'/kernel).read_bytes()==oz.read('build/'+kernel) and H((root/'build'/kernel).read_bytes())==build['kernel_sha256']
 assert (root/'build'/publisher).read_bytes()==oz.read('build/'+publisher)
 assert not report['old_physical_numerical_units_compiled'] and not report['original_day_kernel_compiled'] and report['generated_calendar_and_dependent_integral_compiled'] and not report['old_phase_numeric_units_compiled']
 primary=root/'full';suite=root/'suite';forcing=root/'scenario/energy37.dat';independent=output/'independent';independent.mkdir();reports={}
 with contextlib.redirect_stdout(io.StringIO()):reports['full']=energy(primary,forcing,independent/'full.json')
 assert reports['full']==json.loads((suite/'FULL_INDEPENDENT.json').read_bytes())
 full=list(frames(primary/'original/energy08-trace.txt'))
 for label,published,cut in [('cold-1','COLD_1_INDEPENDENT.json',1),('cold-2','COLD_2_INDEPENDENT.json',2),('cold-3','COLD_3_INDEPENDENT.json',3),('retry-2','RETRY_2_INDEPENDENT.json',1),('retry-4','RETRY_4_INDEPENDENT.json',3),('empty-heat/retry','empty-heat/RETRY_INDEPENDENT.json',2)]:
  p=suite/label;clock=native(primary/f'accepted-column-1-day-{cut}.zip')['clock'];suffix=[r for r in full if r[0]>=clock]
  assert list(frames(p/'original/energy08-trace.txt'))==suffix
  for day in range(cut+1,5):
   assert files(p/f'accepted-column-1-day-{day}.zip')==files(primary/f'accepted-column-1-day-{day}.zip')
   for name in [f'energy37-phase-{day}.bin',f'energy37-phase-input-{day}.txt',f'energy37-original-demand-{day}.txt']:assert (p/'original'/name).read_bytes()==(primary/'original'/name).read_bytes()
  with contextlib.redirect_stdout(io.StringIO()):reports[label]=energy(p,forcing,independent/(label.replace('/','-')+'.json'))
  assert reports[label]==json.loads((suite/published).read_bytes())
 for day in (2,4):
  late=suite/f'late-{day}';clock=native(primary/f'accepted-column-1-day-{day-1}.zip')['clock'];suffix=[r for r in full if clock<=r[0]<clock+1]
  assert list(frames(late/'original/energy08-trace.txt'))==suffix and suffix
  before=(late/'original/energy37-accepted-before.bin').read_bytes();after=(late/'original/energy37-accepted-after.bin').read_bytes();assert before==after and H(before)==report['actual_post_soil_refusals'][str(day)]['accepted_bytes_sha256']
  assert b'E37 late full daily/period energy refusal after actual thermal work' in (late/'original/donor.stderr').read_bytes()
  assert report['actual_post_soil_refusals'][str(day)]['actual_completed_thermal_steps']==len(suffix)
 for p in [suite/'late-2',suite/'late-4',suite/'pending-native',suite/'empty-heat/refusal']:
  assert not list(p.glob('accepted-column-*.zip')) and not (p/'original/macro.bin').exists()
 for name in ['pending-native','empty-heat/refusal']:assert not (suite/name/'original/energy08-trace.txt').exists()
 assert b'E37 native requires closed accepted day before opening writer' in (suite/'pending-native/original/donor.stderr').read_bytes()
 from tests.nomacro_energy33.reference import Record,qualify as phase_qualify
 er=suite/'empty-heat/refusal/original';before=(er/'energy37-empty-accepted-before.bin').read_bytes();assert before==(er/'energy37-empty-accepted-after.bin').read_bytes() and H(before)==report['actual_empty_heat_refusal']['accepted_bytes_sha256']
 packet=Record((er/'energy37-phase-3.bin').read_bytes()).result();assert packet['status']==3306 and not packet['candidate_available']
 assert list(map(float,(er/'energy37-phase-input-3.txt').read_text().split()))==[2100.,-50.,50.,0.,0.,0.,0.,0.,0.,0.,1.,0.,.1]
 inp=dict(cp=2100.,tmin=-50.,tmax=50.,known=1,owner=1,liquid=0.,ice=0.,t=0.,tk=0,snow=0.,rain=0.,snow_t=0.,rain_t=0.,heat=1.,subl=0.,retention=.1,fk=1,fo=1,sk=1,rk=1)
 er_report=phase_qualify(dict(name='actual-empty-dry-unreceivable-TEST-heat',status=3306,input=inp),packet);assert er_report==report['actual_empty_heat_refusal']['independent_parent']
 assert len(full)==report['primary_steps']
 result=dict(status='ORIGINAL_NATIVE_HTTP_RESOLVED_PHASE_SOIL_CONTACT_SUBLIMATION_BOTTOM_FULL_ENERGY_COLD_REFUSAL_AND_ACTUAL_OBJECT_PROVENANCE_PASS',actual_reader_source=git('rev-parse','HEAD').decode().strip(),original_scientific_source=SCI,original_scientific_run=48239677748,original_HTTP_id=entry['id'],original_HTTP_sha256=sha,compiler_sha256=pin,optimization=opt,actual_thermal_steps=len(full),maximum_cell_J_cm2=reports['full']['maximum_cell_J_cm2'],maximum_full_origin_prefix_J_cm2=reports['full']['maximum_full_origin_prefix_J_cm2'],actual_original_numerical_compilation_actors=sorted(actors),original_E32_contact_compilation_actor=pm['actual_source'],retained_objects=83,new_compile_link_invocations=9,actual_generated_calendar_and_integral_recompiled=True,actual_mixed_empty_refill_and_empty_heat_candidate_refusal_independently_read=True,complete_native_cold_and_clean_worker_retry_exact=True,owned_accepted_bytes_unchanged_after_actual_soil=True,old_primary_periods_repeated=0,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['path','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--sha',required=True);a=p.parse_args();read(a.path,a.sha,a.output)
