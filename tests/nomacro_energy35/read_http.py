"""Independent original E35 HTTP bytes, recovered compilation actors and full energy."""
import argparse,contextlib,functools,hashlib,io,json,pathlib,stat,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy35 import retained
from tests.nomacro_energy35.read_application import read as energy,native
from tests.nomacro_energy35.qualify import files
from app.soil_energy08.protocol import frames
H=lambda b:hashlib.sha256(b).hexdigest();archive=functools.lru_cache(maxsize=1)(retained.archive)
SCI='5e8e4d6ce488de1770712460b89170eee9526761';CONT='7a3b81cb383d28a2ad0e873c6febaa3fe5a9c82f'
@functools.lru_cache(maxsize=256)
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def extract(body,root):
 z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()));root.mkdir(exist_ok=False,parents=True)
 for i in z.infolist():
  if i.is_dir():continue
  rel=pathlib.PurePosixPath(i.filename);assert not rel.is_absolute() and '..' not in rel.parts and '\\' not in i.filename and ':' not in i.filename and not stat.S_ISLNK(i.external_attr>>16)
  p=root/rel;assert p.resolve().is_relative_to(root.resolve());p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(i.filename))
 return z
def read(path,sha,output,continuation=None,continuation_sha=None):
 body=path.read_bytes();assert H(body)==sha;output.mkdir(exist_ok=False,parents=True);root=output/'native';z=extract(body,root)
 pins=json.loads((ROOT/'integration/nomacro-energy35/ORIGINAL_NATIVE_INPUTS.json').read_bytes());entry=next(p for p in pins['artifacts'].values() if p['sha256']==sha)
 assert {n:dict(bytes=len(z.read(n)),sha256=H(z.read(n))) for n in z.namelist() if not n.endswith('/')}==entry['files']
 build=json.loads((root/'build/BUILD.json').read_bytes());scope=json.loads((root/'SOURCE.json').read_bytes());reused=json.loads((root/'retained/REUSED.json').read_bytes())
 assert build['actual_source']==scope['actual_head']==SCI and scope['baseline']=='1dfc498feb1d53f171d4fecb83381ccd391c6995'
 pin,opt=build['compiler_sha256'],build['optimization'];aid=retained.PINS[(pin,opt)]
 assert len(build['objects'])==90 and len(build['reused_objects'])==84 and build['compiler_executions']==7
 assert build['changed_owner_optimization']==build['retained_E30_optimization']==opt
 assert not build['original_provider_recompiled'] and not build['original_kernel_recompiled'] and not build['old_numerical_phase_units_recompiled']
 for name,p in {**build['sources'],**build['runtime_sources']}.items():
  b=git('cat-file','blob',SCI+':'+name);assert p in (H(b),H(b.replace(b'\n',b'\r\n')))
  if name.endswith('.f90'):assert b==git('cat-file','blob','HEAD:'+name)
 for name,p in build['objects'].items():assert H((root/'build'/name).read_bytes())==p
 for name,p in build['generated'].items():assert H((root/'build'/name).read_bytes())==p
 emitted=json.loads((root/'emitted/EMITTED35.json').read_bytes());assert emitted['generated_closure']==build['generated_normalized_closure'] and emitted['input_inventory']==build['input_inventory']
 commands=json.loads((root/'build/COMMANDS.json').read_bytes());assert commands==build['commands'] and len(commands)==7
 assert all('-'+opt in commands[i] for i in range(6))
 assert commands[-1][1]=='-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature'
 old=archive(retained.DATA,'integration/nomacro-energy34/RAW/ENERGY34_CURRENT_RAW_V1.zip',retained.SHA)
 oldbody=old.read('native-main/'+aid+'.zip');oz=zipfile.ZipFile(io.BytesIO(oldbody));assert oz.testzip() is None;ob=json.loads(oz.read('build/BUILD.json'))
 assert ob['actual_source']==retained.SOURCE and ob['compiler_sha256']==pin and ob['optimization']==opt
 assert H(oz.read('build/BUILD.json'))==build['original_E34_BUILD_sha256']==reused['actual_original_BUILD_sha256']
 assert reused['original_HTTP_sha256']==H(oldbody) and reused['original_scientific_source']==ob['actual_source']
 correction=json.loads((ROOT/'integration/nomacro-energy35/BORROWED_OBJECT_PROVENANCE_CORRECTION.json').read_bytes());actors=set()
 for name,p in build['reused_objects'].items():
  actual=oz.read('build/'+name);assert actual==(root/'build'/name).read_bytes() and H(actual)==p['sha256']==ob['objects'][name]
  # Retain original E35 metadata mislabel unchanged, resolve the actual old
  # compilation actor independently from accepted E34 objects and its chain.
  assert p['original_actual_compiled_source']==ob['actual_source']
  provenance=ob['reused_objects'][name];assert provenance==correction['actual_original_chain_read_from_Git'][aid]['actual_original_compilation_provenance'][name];actors.add(provenance['original_actual_compiled_source'])
 assert actors=={'d17d3748246e3c41144975e61a41214ef8ec38d4','ca720699c778f8b61f40f5a5fd3e14c94419cd2d'}
 kernel='day_kernel.exe' if pin==retained.WIN else 'day_kernel';publisher='restart_publish.dll' if pin==retained.WIN else 'restart_publish.so';exe='energy35-donor.exe' if pin==retained.WIN else 'energy35-donor'
 assert H((root/'build'/exe).read_bytes())==build['donor_sha256']
 assert (root/'build'/kernel).read_bytes()==oz.read('build/'+kernel) and H((root/'build'/kernel).read_bytes())==build['kernel_sha256']
 assert (root/'build'/publisher).read_bytes()==oz.read('build/'+publisher)
 primary=root/'full';suite=root/'suite';report_path=root/'RESULT.json';consumer=None
 if continuation:
  cb=continuation.read_bytes();assert H(cb)==continuation_sha;cr=output/'consumer';cz=extract(cb,cr)
  consumer=json.loads((cr/'RESULT.json').read_bytes());assert consumer['actual_continuation_source']==CONT and consumer['original_scientific_source']==SCI
  assert consumer['original_HTTP_sha256']==sha and consumer['original_HTTP_id']==entry['id'] and consumer['compiler_executions']==consumer['original_accepted_primary_days_repeated']==0
  assert consumer['original_raw_bytes_unchanged'] and consumer['original_endpoint_reader_failure_preserved']
  for n,p in entry['files'].items():assert (cr/'original'/n).read_bytes()==z.read(n)
  suite=cr/'continued-suite';report_path=cr/'RESULT.json'
 report=json.loads(report_path.read_bytes());forcing=root/'scenario/energy35.dat';independent=output/'independent';independent.mkdir();reports={}
 with contextlib.redirect_stdout(io.StringIO()):reports['full']=energy(primary,forcing,independent/'full.json')
 assert reports['full']==json.loads((suite/'FULL_INDEPENDENT.json').read_bytes())
 full=list(frames(primary/'original/energy08-trace.txt'));clock=native(primary/'accepted-column-1-day-1.zip')['clock'];suffix=[r for r in full if r[0]>=clock]
 for label,published in [('cold-1','COLD_1_INDEPENDENT.json'),('retry-2','RETRY_2_INDEPENDENT.json')]:
  p=suite/label;assert list(frames(p/'original/energy08-trace.txt'))==suffix
  assert files(p/'accepted-column-1-day-2.zip')==files(primary/'accepted-column-1-day-2.zip')
  for name in ['energy35-phase-2.bin','energy35-phase-input-2.txt','energy35-original-demand-2.txt']:assert (p/'original'/name).read_bytes()==(primary/'original'/name).read_bytes()
  with contextlib.redirect_stdout(io.StringIO()):reports[label]=energy(p,forcing,independent/(label+'.json'))
  assert reports[label]==json.loads((suite/published).read_bytes())
 late=suite/'late-2';assert list(frames(late/'original/energy08-trace.txt'))==suffix and suffix
 before=(late/'original/energy35-accepted-before.bin').read_bytes();after=(late/'original/energy35-accepted-after.bin').read_bytes();assert before==after
 assert H(before)==report['actual_post_soil_refusals']['2']['accepted_bytes_sha256']
 assert b'E35 late full daily/period energy refusal after actual thermal work' in (late/'original/donor.stderr').read_bytes()
 for p in [late,suite/'pending-native']:
  assert not list(p.glob('accepted-column-*.zip')) and not (p/'original/macro.bin').exists()
 assert not (suite/'pending-native/original/energy08-trace.txt').exists()
 assert b'E35 native requires closed accepted day before opening writer' in (suite/'pending-native/original/donor.stderr').read_bytes()
 assert len(full)==report['primary_steps'] and report['actual_post_soil_refusals']['2']['actual_completed_thermal_steps']==len(suffix)
 result=dict(status='ORIGINAL_NATIVE_HTTP_ACTIVE_SUBLIMATION_BOTTOM_FULL_ENERGY_COLD_POST_SOIL_REFUSAL_AND_ACTUAL_OBJECT_PROVENANCE_PASS',actual_reader_source=git('rev-parse','HEAD').decode().strip(),original_scientific_source=SCI,original_scientific_run=48226193390,original_HTTP_id=entry['id'],original_HTTP_sha256=sha,compiler_sha256=pin,optimization=opt,actual_thermal_steps=len(full),maximum_cell_J_cm2=reports['full']['maximum_cell_J_cm2'],maximum_full_origin_prefix_J_cm2=reports['full']['maximum_full_origin_prefix_J_cm2'],actual_original_numerical_compilation_actors=sorted(actors),original_borrowed_actor_metadata_mislabel_retained_and_explicitly_corrected=True,continuation_source=CONT if continuation else None,continuation_HTTP_sha256=continuation_sha,complete_native_cold_and_clean_worker_retry_exact=True,owned_accepted_bytes_unchanged_after_actual_soil=True,old_primary_periods_repeated=0,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['path','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 p.add_argument('--sha',required=True);p.add_argument('--continuation',type=pathlib.Path);p.add_argument('--continuation-sha');a=p.parse_args();read(a.path,a.sha,a.output,a.continuation,a.continuation_sha)
