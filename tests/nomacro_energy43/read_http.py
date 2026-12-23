"""Independent original native HTTP, real retained compiler products and full actual energy."""
import argparse,contextlib,copy,functools,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy35.read_http import extract
from tests.nomacro_energy43 import retained
from tests.nomacro_energy43.read_application import read as energy,native
from tests.nomacro_energy43.qualify import files
from app.soil_energy08.protocol import frames
H=lambda b:hashlib.sha256(b).hexdigest();N=lambda b:b.replace(b'\r\n',b'\n');archive=functools.lru_cache(maxsize=3)(retained.archive)
SCI='6e9a5b4451a2799309b4a2f3b764a9bc53962b65';BASE='c30811377e6c95f6e66d2f31257eb2197297a46c';RUN=48275757015
@functools.lru_cache(maxsize=256)
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def norm(r):r=copy.deepcopy(r);r.pop('actual_reader_source');return r

def read(path,sha,output):
 assert not git('status','--porcelain=v1','--untracked-files=all')
 b=path.read_bytes();assert H(b)==sha;output.mkdir(exist_ok=False,parents=True);root=output/'native';z=extract(b,root)
 api=json.loads((ROOT/'integration/nomacro-energy43/ORIGINAL_NATIVE_ARTIFACTS.json').read_bytes());entry=next(p for p in api['artifacts'] if p['digest']=='sha256:'+sha)
 assert len(b)==entry['size_in_bytes'] and entry['workflow_run']['head_sha']==api['source']==SCI and api['run']==RUN and len(api['jobs'])==4 and all(j['conclusion']=='success' for j in api['jobs'])
 build=json.loads((root/'build/BUILD.json').read_bytes());scope=json.loads((root/'SOURCE.json').read_bytes());reused=json.loads((root/'retained/REUSED.json').read_bytes());report=json.loads((root/'RESULT.json').read_bytes())
 assert scope['actual_head']==build['actual_source']==report['actual_scientific_source']==report['actual_reader_source']==report['actual_build_source']==SCI
 assert scope['baseline']==BASE and not scope['old_owner_HEAD_projected']
 pin,opt=build['compiler_sha256'],build['optimization'];aid40,aid42=retained.PINS[(pin,opt)]
 assert len(build['objects'])==93 and len(build['reused_objects'])==87 and build['compiler_executions']==7
 assert build['changed_owner_optimization']==build['retained_baseline_optimization']==opt and not build['retained_baseline_has_different_optimization']
 assert not build['original_provider_recompiled'] and not build['original_B1_numerical_bodies_recompiled'] and not build['old_numerical_phase_units_recompiled']
 for name,p in {**build['sources'],**build['runtime_sources']}.items():
  body=git('cat-file','blob',SCI+':'+name);assert p in (H(body),H(body.replace(b'\n',b'\r\n')))
  if name.endswith('.f90'):assert body==git('cat-file','blob','HEAD:'+name)
 for name,p in build['objects'].items():assert H((root/'build'/name).read_bytes())==p
 for name,p in build['generated'].items():assert H((root/'build'/name).read_bytes())==p
 emitted=json.loads((root/'emitted/EMITTED43.json').read_bytes());assert emitted['generated_closure']==build['generated_normalized_closure'] and emitted['input_inventory']==build['input_inventory']
 commands=json.loads((root/'build/COMMANDS.json').read_bytes());assert commands==build['commands'] and len(commands)==7
 assert all('-c' in commands[i] and '-'+opt in commands[i] for i in range(6))
 for label in ['observer','runtime','macropore','swap','swap_main','original_temperature43']:
  assert (root/'build'/(label+'.stdout')).read_bytes()==(root/'build'/(label+'.stderr')).read_bytes()==b''
 assert commands[-1][1]=='-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature'
 old=archive(retained.E40,'integration/nomacro-energy40/RAW/ENERGY40_CURRENT_RAW_V1.zip','0a7e098ad4e89a159531585685f53c84983254a45ce2898d6bd6959449f38a00');oldbody=old.read('native-main/'+aid40+'.zip');oz=zipfile.ZipFile(io.BytesIO(oldbody));assert oz.testzip() is None;ob=json.loads(oz.read('build/BUILD.json'))
 assert ob['actual_source']==retained.SCI40 and ob['compiler_sha256']==pin and ob['optimization']==opt
 assert H(oz.read('build/BUILD.json'))==build['original_E40_BUILD_sha256']==reused['original_actors']['previous']['actual_original_BUILD_sha256']
 at=archive(retained.E42,'integration/nomacro-energy42/RAW/ENERGY42_CURRENT_RAW_V1.zip','864fe72908bfb173880731aeaae8a935137d988e0a57d49786c574ae19862323');atbody=at.read('native-main/'+aid42+'.zip');az=zipfile.ZipFile(io.BytesIO(atbody));assert az.testzip() is None;ab=json.loads(az.read('build/BUILD.json'))
 assert ab['actual_source']==retained.SCI42 and ab['compiler_sha256']==pin and ab['optimization']==opt
 assert H(az.read('build/BUILD.json'))==build['original_E42_BUILD_sha256']==reused['original_actors']['contact']['actual_original_BUILD_sha256']
 expected=(set(ob['objects'])-{'runtime.o','observer.o','swap.o','swap_main.o','macropore.o','original_temperature40.o'})|{'open_atmosphere42.o'};assert set(build['reused_objects'])==expected
 for name,p in build['reused_objects'].items():
  actual=(root/'build'/name).read_bytes();assert H(actual)==p['sha256']
  if name=='open_atmosphere42.o':
   assert actual==az.read('build/9.o') and H(actual)==ab['objects']['9.o'] and p['actual_compiled_source']==ab['actual_source'] and p['actual_flags']==ab['flags'] and p['actual_BUILD_sha256']==H(az.read('build/BUILD.json'))
   assert '-c' in ab['commands'][0] and any(str(x).replace('\\','/').endswith('src/process/mod_open_atmosphere_phase_soil42.f90') for x in ab['commands'][0])
  else:
   assert actual==oz.read('build/'+name) and H(actual)==ob['objects'][name] and p['actual_original_metadata']==ob['reused_objects'].get(name) and p['actual_B40_source']==ob['actual_source'] and p['actual_B40_BUILD_sha256']==H(oz.read('build/BUILD.json'))
 for name in ['mod_soil_energy08.mod','mod_pure_water_phase31.mod','mod_phase_energy13.mod','mod_open_water_phase33.mod','mod_atmosphere_phase_soil39.mod']:assert oz.read('build/'+name)==az.read('build/'+name)==(root/'build'/name).read_bytes()
 assert az.read('build/mod_open_atmosphere_phase_soil42.mod')==(root/'build/mod_open_atmosphere_phase_soil42.mod').read_bytes()
 unit='src/process/mod_open_atmosphere_phase_soil42.f90';assert git('cat-file','blob',ab['actual_source']+':'+unit)==git('cat-file','blob',SCI+':'+unit)==git('cat-file','blob','HEAD:'+unit)
 # Both calendar and dependent integral remain literally the old compiler units.
 pairs=[(b'mod_open_snow_energy43',b'mod_open_snow_energy40'),(b'S5EW4301',b'S5EW4001'),(b'ENERGY43_',b'ENERGY40_')]
 pairs += [((f+'43').encode(),(f+'40').encode()) for f in ['snow','route','finish','pending_native_probe','seed','native','precheck_native','step','contact','top_donor','solve']];pairs.sort(key=lambda p:len(p[0]),reverse=True)
 for name in build['generated']:
  actual=N((root/'build'/name).read_bytes());oldname=name.replace('original_temperature43','original_temperature40')
  if name in ['swap.f90','swap_main.f90','macropore.f90','original_temperature43.f90']:
   for new,old in pairs:actual=actual.replace(new,old)
  assert actual==N(oz.read('build/'+oldname)),name
 kernel='day_kernel.exe' if pin==retained.WIN else 'day_kernel';publisher='restart_publish.dll' if pin==retained.WIN else 'restart_publish.so';exe='energy43-donor.exe' if pin==retained.WIN else 'energy43-donor'
 assert H((root/'build'/exe).read_bytes())==build['donor_sha256'] and (root/'build'/kernel).read_bytes()==oz.read('build/'+kernel) and H((root/'build'/kernel).read_bytes())==build['kernel_sha256'] and (root/'build'/publisher).read_bytes()==oz.read('build/'+publisher)
 assert not report['old_physical_numerical_units_compiled'] and not report['original_day_kernel_compiled'] and not report['generated_calendar_and_dependent_integral_compiled'] and not report['old_phase_numeric_units_compiled']
 primary=root/'full';suite=root/'suite';forcing=root/'scenario/energy43.dat';independent=output/'independent';independent.mkdir();reports={}
 with contextlib.redirect_stdout(io.StringIO()):reports['full']=energy(primary,forcing,independent/'full.json')
 assert norm(reports['full'])==norm(json.loads((suite/'FULL_INDEPENDENT.json').read_bytes()))
 full=list(frames(primary/'original/energy08-trace.txt'))
 for label,published,cut in [('cold-1','COLD_1_INDEPENDENT.json',1),('cold-2','COLD_2_INDEPENDENT.json',2),('retry-2','RETRY_2_INDEPENDENT.json',1),('retry-3','RETRY_3_INDEPENDENT.json',2)]:
  p=suite/label;clock=native(primary/f'accepted-column-1-day-{cut}.zip')['clock'];suffix=[r for r in full if r[0]>=clock]
  assert list(frames(p/'original/energy08-trace.txt'))==suffix
  for day in range(cut+1,4):
   assert files(p/f'accepted-column-1-day-{day}.zip')==files(primary/f'accepted-column-1-day-{day}.zip')
   for name in [f'energy43-phase-{day}.bin',f'energy43-phase-input-{day}.txt',f'energy43-original-demand-{day}.txt']:assert (p/'original'/name).read_bytes()==(primary/'original'/name).read_bytes()
  with contextlib.redirect_stdout(io.StringIO()):reports[label]=energy(p,forcing,independent/(label+'.json'))
  assert norm(reports[label])==norm(json.loads((suite/published).read_bytes()))
 for day in [2,3]:
  p=suite/f'late-{day}';assert (p/'original/energy43-accepted-before.bin').read_bytes()==(p/'original/energy43-accepted-after.bin').read_bytes() and not list(p.glob('accepted-column-*.zip')) and not (p/'original/macro.bin').exists()
  assert b'E43 late full daily/period energy refusal after actual thermal work' in (p/'original/donor.stderr').read_bytes()
  start=native(primary/f'accepted-column-1-day-{day-1}.zip')['clock'];observed=list(frames(p/'original/energy08-trace.txt'));assert observed==[r for r in full if start<=r[0]<start+1] and observed
 p=suite/'pending-native';assert not (p/'original/macro.bin').exists() and not list(p.glob('accepted-column-*.zip')) and not (p/'original/energy08-trace.txt').exists() and b'E43 native requires closed accepted day before opening writer' in (p/'original/donor.stderr').read_bytes()
 result=dict(status='ORIGINAL_NATIVE_HTTP_NONZERO_ORIGINAL_VAPOR_RADIATIVE_FULL_MASS_ENERGY_ALL_REAL_PARENTS_COLD_REFUSAL_AND_ACTUAL_PRODUCTS_PASS',actual_reader_source=git('rev-parse','HEAD').decode().strip(),original_scientific_source=SCI,original_scientific_run=RUN,original_HTTP_id=entry['id'],original_HTTP_sha256=sha,compiler_sha256=pin,optimization=opt,actual_thermal_steps=len(full),maximum_cell_J_cm2=reports['full']['maximum_cell_J_cm2'],maximum_full_origin_prefix_J_cm2=reports['full']['maximum_full_origin_prefix_J_cm2'],actual_all_parent_report=reports['full']['actual_all_parent_report'],retained_objects=87,new_compile_link_invocations=7,actual_generated_calendar_and_integral_retained=True,actual_original_demand_and_vapor_mass_energy_full_native_prefix_independently_read=True,complete_native_cold_and_clean_worker_retry_exact=True,owned_accepted_bytes_unchanged_after_actual_soil=True,old_primary_periods_repeated=0,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['path','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--sha',required=True);a=p.parse_args();read(a.path,a.sha,a.output)
