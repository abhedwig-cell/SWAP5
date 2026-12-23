"""Independent original HTTP, actual old/new objects, full energy and native retry.

No compiler or production executable invocation. Closed old evidence remains
at its actual actors; current application proof uses actual new native bytes.
"""
import argparse,contextlib,functools,hashlib,io,json,pathlib,stat,subprocess,sys,zipfile
from decimal import Decimal as D
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy34 import retained
from tests.nomacro_energy34.read_application import read as application_read,native
from tests.nomacro_energy34.qualify import files
from app.soil_energy08.protocol import frames
H=lambda b:hashlib.sha256(b).hexdigest();cached_archive=functools.lru_cache(maxsize=2)(retained.archive)
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def source_pin(actor,path,pin):
 b=git('cat-file','blob',actor+':'+path);assert pin in [H(b),H(b.replace(b'\n',b'\r\n'))],path
 if path.endswith('.f90'):assert b==git('cat-file','blob','HEAD:'+path),path
def read(path,sha,producer,artifact,output):
 body=path.read_bytes();assert H(body)==sha;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
 assert len(z.namelist())==len(set(z.namelist()));output.mkdir(exist_ok=False,parents=True);output=output.resolve();root=output/'native';root.mkdir()
 for item in z.infolist():
  n=item.filename;assert '\\' not in n and ':' not in n and not n.startswith('/') and '..' not in pathlib.PurePosixPath(n).parts and not stat.S_ISLNK(item.external_attr>>16)
  if item.is_dir():continue
  target=root/pathlib.PurePosixPath(n);assert target.resolve().is_relative_to(root);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(z.read(n))
 scope=json.loads((root/'SOURCE.json').read_bytes());build=json.loads((root/'build/BUILD.json').read_bytes());result=json.loads((root/'RESULT.json').read_bytes());reused=json.loads((root/'retained/REUSED.json').read_bytes())
 assert scope['actual_head']==build['actual_source']==result['actual_scientific_source']==result['actual_reader_source']==result['actual_build_source']==producer
 assert scope['baseline']=='ccacc824064d347b72032ff778473b28fba31160' and scope['old_entries_preserved']==22123 and not scope['old_owner_HEAD_projected']
 pin=build['compiler_sha256'];opt=build['optimization'];assert (pin,opt) in retained.PINS and (pin,opt)==(result['compiler_sha256'],result['optimization'])
 assert build['changed_owner_optimization']==build['retained_E30_optimization']==opt and not build['retained_baseline_has_different_optimization']
 assert len(build['objects'])==90 and len(build['reused_objects'])==84 and build['compiler_executions']==7
 assert not build['original_provider_recompiled'] and not build['original_kernel_recompiled'] and not build['old_numerical_phase_units_recompiled']
 for name,p in {**build['sources'],**build['runtime_sources']}.items():source_pin(producer,name,p)
 for name,p in build['objects'].items():assert H((root/'build'/name).read_bytes())==p
 for name,p in build['generated'].items():assert H((root/'build'/name).read_bytes())==p
 emitted=json.loads((root/'emitted/EMITTED34.json').read_bytes());assert emitted['generated_closure']==build['generated_normalized_closure'] and emitted['input_inventory']==build['input_inventory']
 for name,p in emitted['generated_closure'].items():assert H((root/'build'/name).read_bytes().replace(b'\r\n',b'\n'))==p
 before=json.loads((root/'build/BEFORE_COMPILE.json').read_bytes());assert before['actual_source']==producer and before['sources']==build['sources'] and before['reused_objects']==build['reused_objects']
 commands=json.loads((root/'build/COMMANDS.json').read_bytes());assert commands==build['commands'] and len(commands)==7
 flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];assert build['new_owner_flags']==flags
 for index,(label,source) in enumerate([('observer','tests/nomacro_energy34/observer.f90'),('runtime','app/soil_energy34/runtime.f90')]):
  args=commands[index];assert args[1:1+len(flags)]==flags and args[args.index('-c')+1].replace('\\','/').endswith('/'+source) and args[-2]=='-o' and args[-1].replace('\\','/').endswith('/'+label+'.o')
 donor=build['actual_donor_flags'];assert '-'+opt in donor and '-'+('O2' if opt=='O0' else 'O0') not in donor
 for index,label in enumerate(['macropore','swap','swap_main','original_temperature34'],2):
  args=commands[index];assert args[1:1+len(donor)]==donor and args[-2]=='-c' and args[-1].replace('\\','/').endswith('/'+label+'.f90')
  assert (root/'build'/(label+'.stdout')).read_bytes()==(root/'build'/(label+'.stderr')).read_bytes()==b''
 for label in ['observer','runtime','link']:assert (root/'build'/(label+'.stdout')).read_bytes()==(root/'build'/(label+'.stderr')).read_bytes()==b''
 link=commands[6];assert link[1]=='-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature' and link[2]=='-o'
 assert {pathlib.PurePosixPath(s.replace('\\','/')).name for s in link[4:-1]}==set(build['objects']) and link[-1].replace('\\','/').endswith('/provider/build/ttutil-obj/libttutil.a')
 # Read actual accepted old Git HTTP bytes; never just trust an import label.
 old=cached_archive('4a87cfc693bb52cedcae80e21161a3cc117ccfbe','integration/nomacro-energy30/RAW/ENERGY30_CURRENT_RAW_V1.zip','72c095ce3fe671485c8faf4aa0eb377b2e63d0daa3d172de99239b809eee553c')
 phase=cached_archive('9d0b55807653867ade6559c19c6e2e88c7bcea40','integration/nomacro-energy33/RAW/ENERGY33_CURRENT_RAW_V1.zip','0881b9ec1a2283954a33e915ebee583ecddb5d806333d397f7b55a18b1360fda')
 old_id,phase_id=retained.PINS[(pin,opt)];oldbytes=old.read('native/'+old_id+'.zip');phasebytes=phase.read('native/'+phase_id+'.zip');oz=zipfile.ZipFile(io.BytesIO(oldbytes));pz=zipfile.ZipFile(io.BytesIO(phasebytes));assert oz.testzip() is None and pz.testzip() is None
 ob=json.loads(oz.read('build/BUILD.json'));pb=json.loads(pz.read('energy33/BUILD.json'));assert ob['actual_source']=='d17d3748246e3c41144975e61a41214ef8ec38d4' and pb['actual_source']=='ca720699c778f8b61f40f5a5fd3e14c94419cd2d'
 assert build['original_E30_BUILD_sha256']==H(oz.read('build/BUILD.json')) and build['original_E33_BUILD_sha256']==H(pz.read('energy33/BUILD.json'))
 for label,b,raw in [('previous',ob,oldbytes),('phase',pb,phasebytes)]:
  p=reused['original_actors'][label];assert p['compiler_sha256']==b['compiler_sha256']==pin and p['optimization']==b['optimization']==opt and p['original_HTTP_sha256']==H(raw) and p['original_scientific_source']==b['actual_source']
 for name,p in build['reused_objects'].items():
  if name in ['pure_water31.o','open_water33.o']:
   source='src/process/'+('mod_pure_water_phase31.f90' if name=='pure_water31.o' else 'mod_open_water_phase33.f90');index='1.o' if name=='pure_water31.o' else '2.o';actual=pz.read('energy33/'+index)
   assert p['original_actual_compiled_source']==pb['actual_source'] and p['original_unit_source']==source and p['original_flags']==pb['flags'];source_pin(pb['actual_source'],source,pb['sources'][source])
  else:
   assert p['original_actual_compiled_source']==ob['actual_source'];actual=oz.read('build/'+name);assert H(actual)==ob['objects'][name]
  assert actual==(root/'build'/name).read_bytes() and H(actual)==p['sha256']
 assert oz.read('build/mod_phase_energy13.mod')==pz.read('energy33/mod_phase_energy13.mod')==(root/'build/mod_phase_energy13.mod').read_bytes()
 for name in ['mod_pure_water_phase31.mod','mod_open_water_phase33.mod']:
  assert pz.read('energy33/'+name)==(root/'build'/name).read_bytes()
 for name,p in ob['sources'].items():
  if name.endswith('.f90'):source_pin(ob['actual_source'],name,p)
 exe='energy34-donor.exe' if pin==retained.WIN else 'energy34-donor';kernel='day_kernel.exe' if pin==retained.WIN else 'day_kernel';publisher='restart_publish.dll' if pin==retained.WIN else 'restart_publish.so'
 assert H((root/'build'/exe).read_bytes())==build['donor_sha256']
 for name,key in [(kernel,'kernel_sha256')]:assert oz.read('build/'+name)==(root/'build'/name).read_bytes() and H((root/'build'/name).read_bytes())==build[key]
 assert oz.read('build/'+publisher)==(root/'build'/publisher).read_bytes()
 # Whole ordinary application, all cuts and actual failed-worker suffixes.
 inventory={p.relative_to(root).as_posix():H(p.read_bytes()) for p in root.rglob('*') if p.is_file()};reports={}
 independent=output/'independent';independent.mkdir();forcing=root/'scenario/energy34.dat'
 with contextlib.redirect_stdout(io.StringIO()):reports['full']=application_read(root/'full',forcing,independent/'full.json')
 # Qualify the actual primary cells/phase operations once. The suffix proof is
 # reused only after exact actual step, full phase packet, day trace and native
 # result bytes establish that every physical observation is unchanged.
 primary_frames=list(frames(root/'full/original/energy08-trace.txt'))
 primary_lines=(root/'full/original/energy34-days.txt').read_bytes().splitlines(keepends=True)
 for label in ['suite/cold-1','suite/cold-2','suite/cold-3','suite/retry-2','suite/retry-3']:
  folder=root/label;execution=json.loads((folder/'EXECUTION.json').read_bytes());cut=execution['start_day'];assert execution['end_day']==4
  clock=native(root/f'full/accepted-column-1-day-{cut}.zip')['clock'];expected=[r for r in primary_frames if r[0]>=clock]
  assert list(frames(folder/'original/energy08-trace.txt'))==expected
  assert (folder/'original/energy34-days.txt').read_bytes()==b''.join(primary_lines[2*cut:])
  for day in range(cut+1,5):
   for pattern in ['energy34-phase-{day}.bin','energy34-phase-input-{day}.txt']:
    n=pattern.format(day=day);assert (folder/'original'/n).read_bytes()==(root/'full/original'/n).read_bytes()
   assert files(folder/f'accepted-column-1-day-{day}.zip')==files(root/f'full/accepted-column-1-day-{day}.zip')
  r=dict(reports['full']);r['days']=[q for q in r['days'] if q['day']>cut];r['thermal_steps']=len(expected)
  r['maximum_cell_J_cm2']=str(max(D(q['maximum_cell_residual_J_cm2']) for q in r['days']))
  r['maximum_full_origin_prefix_J_cm2']=str(max(D(q['independent_origin_prefix_residual_J_cm2']).copy_abs() for q in r['days']))
  r['soil_trace_sha256']=H((folder/'original/energy08-trace.txt').read_bytes());reports[label]=r
  (independent/(label.replace('/','-')+'.json')).write_text(json.dumps(r,indent=2)+'\n')
 assert reports['full']==json.loads((root/'suite/FULL_INDEPENDENT.json').read_bytes())
 for cut in [1,2,3]:assert reports['suite/cold-'+str(cut)]==json.loads((root/f'suite/COLD_{cut}_INDEPENDENT.json').read_bytes())
 for day in [2,3]:assert reports['suite/retry-'+str(day)]==json.loads((root/f'suite/RETRY_{day}_INDEPENDENT.json').read_bytes())
 primary=root/'full';actual=list(frames(primary/'original/energy08-trace.txt'));assert len(actual)==result['primary_steps']==reports['full']['thermal_steps']
 assert native(primary/'accepted-column-1-day-1.zip')['phase'][2]<0
 for day in [2,3]:assert native(primary/f'accepted-column-1-day-{day}.zip')['phase']==[0.,0.,0.] and not native(primary/f'accepted-column-1-day-{day}.zip')['phase_temperature_available']
 for cut in [1,2,3]:
  clock=native(primary/f'accepted-column-1-day-{cut}.zip')['clock'];folder=root/f'suite/cold-{cut}'
  assert list(frames(folder/'original/energy08-trace.txt'))==[r for r in actual if r[0]>=clock]
  for day in range(cut+1,5):assert files(folder/f'accepted-column-1-day-{day}.zip')==files(primary/f'accepted-column-1-day-{day}.zip')
 for day in [2,3]:
  folder=root/f'suite/late-{day}';clock=native(primary/f'accepted-column-1-day-{day-1}.zip')['clock'];expected=[r for r in actual if clock<=r[0]<clock+1]
  observed=list(frames(folder/'original/energy08-trace.txt'));assert observed==expected and len(observed)==result['actual_post_soil_refusals'][str(day)]['actual_completed_thermal_steps']
  before=(folder/'original/energy34-accepted-before.bin').read_bytes();after=(folder/'original/energy34-accepted-after.bin').read_bytes();assert before==after and H(before)==result['actual_post_soil_refusals'][str(day)]['accepted_bytes_sha256']
  stderr=(folder/'original/donor.stderr').read_bytes();assert b'E34 late full daily/period energy refusal after actual thermal work' in stderr and H(stderr)==result['actual_post_soil_refusals'][str(day)]['stderr_sha256']
  assert not list(folder.glob('accepted-column-*.zip')) and not (folder/'original/macro.bin').exists()
  retry=root/f'suite/retry-{day}';assert list(frames(retry/'original/energy08-trace.txt'))==[r for r in actual if r[0]>=clock]
  for j in range(day,5):assert files(retry/f'accepted-column-1-day-{j}.zip')==files(primary/f'accepted-column-1-day-{j}.zip')
 pending=root/'suite/pending-native';assert not list(pending.glob('accepted-column-*.zip')) and not (pending/'original/macro.bin').exists() and not (pending/'original/energy08-trace.txt').exists()
 assert b'E34 native requires closed accepted day before opening writer' in (pending/'original/donor.stderr').read_bytes()
 assert inventory=={p.relative_to(root).as_posix():H(p.read_bytes()) for p in root.rglob('*') if p.is_file()}
 r=dict(status='ORIGINAL_NATIVE_HTTP_ACTUAL_OPEN_PHASE_WARM_SOIL_ALL_CELLS_ORIGIN_COLD_EMPTY_AND_POST_SOIL_REFUSAL_CUSTODY_PASS',actual_reader_source=git('rev-parse','HEAD').decode().strip(),actual_scientific_source=producer,artifact=str(artifact),archive_sha256=sha,compiler_sha256=pin,optimization=opt,actual_E30_source=ob['actual_source'],actual_E33_source=pb['actual_source'],actual_reused_numerical_objects=84,new_compiler_link_invocations=7,actual_thermal_steps=len(actual),maximum_cell_J_cm2=result['maximum_cell_J_cm2'],maximum_full_origin_prefix_J_cm2=result['maximum_full_origin_prefix_J_cm2'],complete_hot_cold_clean_worker_retry_result_end_and_macro_bytes_exact=True,actual_post_soil_owned_accepted_bytes_unchanged=True,all_original_raw_bytes_unchanged=True,fresh_primary_reference_qualifications=1,exact_step_phase_packet_day_trace_and_full_native_proof_reused_suffixes=5,new_original_B1_numeric_correction_justified=False,universal_private_water_crop_rollback_qualified=False,whole_original_snow_application_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,production_model_executions=0,old_model_periods_repeated=0,excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--path',type=pathlib.Path,required=True);p.add_argument('--sha',required=True);p.add_argument('--producer',required=True);p.add_argument('--artifact',required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.path,a.sha,a.producer,a.artifact,a.output)
