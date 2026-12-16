"""Independent actual native HTTP, phase energy, object and refusal reader."""
import argparse,contextlib,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy30 import retained,control
from tests.nomacro_energy30.read_application import read,native
from tests.nomacro_energy29.control import retained as e28_archive
from tests.nomacro_energy26.retained import native as provider_archive
from app.soil_energy08.protocol import frames
H=lambda b:hashlib.sha256(b).hexdigest()
def blob(ref,p):return subprocess.check_output(['git','cat-file','blob',ref+':'+p],cwd=ROOT)
def checkpoint(p):
 with zipfile.ZipFile(p) as z:return {n:z.read(n) for n in ('result.end','macro.bin')}
def read_http(path,artifact,expected,producer,output):
 body=path.read_bytes();assert H(body)==expected;output.mkdir(exist_ok=False)
 z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
 for item in z.infolist():
  p=pathlib.PurePosixPath(item.filename);assert not p.is_absolute() and '..' not in p.parts and item.external_attr>>16&0o170000!=0o120000
 r=json.loads(z.read('RESULT.json'));build=json.loads(z.read('build/BUILD.json'))
 assert r['status']=='BOUNDED_ATMOSPHERIC_PHASE_RAIN_CONTACT_NATIVE_AND_REAL_REFUSAL_LOCAL_FEEDBACK_PASS'
 assert r['actual_scientific_source']==build['actual_source']==r['actual_build_source']==producer
 pin,opt=r['compiler_sha256'],r['optimization'];assert (build['compiler_sha256'],build['optimization'])==(pin,opt)
 prior,provenance=retained.archive(pin,opt);older,older_provenance=e28_archive(pin,opt);original,original_identity=provider_archive(opt,pin)
 assert r['original_E29']==provenance and r['original_E28']==older_provenance
 before=json.loads(prior.read('build/BUILD.json'));assert H(prior.read('build/BUILD.json'))==build['original_E29_BUILD_sha256']
 assert before['actual_source']==build['original_E29_actual_compiled_source']
 saved=json.loads(z.read('retained/REUSED.json'));assert saved['original_E29']==provenance and saved['original_E28']==older_provenance
 for n,p in saved['files'].items():
  b=(prior if p['original_archive']=='previous' else older).read(p['original_member']);assert len(b)==p['bytes'] and H(b)==p['sha256']
 imported=json.loads(z.read('recovered/REUSED.json'));assert imported['provenance']==original_identity
 for n,p in imported['files'].items():
  b=original.read(p['original_member']);assert len(b)==p['bytes'] and H(b)==p['sha256']
 assert build['actual_donor_flags']==before['actual_donor_flags'] and build['actual_donor_flags'][0]=='-'+opt
 assert not build['original_provider_recompiled'] and not build['original_kernel_recompiled'] and len(build['commands'])==6
 for p,sha in {**build['sources'],**build['runtime_sources']}.items():
  b=blob(producer,p);assert sha in (H(b),H(b.replace(b'\n',b'\r\n'))),p
  assert (ROOT/p).read_bytes().replace(b'\r\n',b'\n')==b,p
 for n,sha in build['generated'].items():
  b=z.read('build/'+n);assert H(b)==sha and H(b.replace(b'\r\n',b'\n'))==build['generated_normalized_closure'][n]
 checked=0
 for n,sha in build['objects'].items():
  actual=z.read('build/'+n);assert H(actual)==sha
  if n in build['original_E29_reused_objects']:
   q=build['original_E29_reused_objects'][n];assert sha==q['sha256']==before['objects'][n]
   old=(prior.read('build/'+n) if 'build/'+n in prior.namelist() else older.read('build/'+n) if 'build/'+n in older.namelist() else original.read('native/provider/build/swap-obj/'+n));assert actual==old
  checked+=1
 assert checked==87
 suffix='.exe' if pin.startswith('863582') else ''
 assert H(z.read('build/energy30-donor'+suffix))==build['donor_sha256']
 assert H(z.read('build/day_kernel'+suffix))==build['kernel_sha256']==before['kernel_sha256']
 publisher='restart_publish.dll' if suffix else 'restart_publish.so'
 assert z.read('build/'+publisher)==prior.read('build/'+publisher)
 # Only current input/result evidence is extracted. Old source/object providers
 # are read once centrally at their immutable actual compilation identities.
 inventory={}
 for item in z.infolist():
  n=item.filename
  if item.is_dir() or not n.startswith(('pilot-scenario/','joint-scenario/','pilot/','full/','suite/','build/producer-case/')):continue
  target=output/n;target.parent.mkdir(parents=True,exist_ok=True);b=z.read(n);target.write_bytes(b);inventory[n]=H(b)
 def input_inventory(folder):return {p.relative_to(folder).as_posix():H(p.read_bytes()) for p in folder.rglob('*') if p.is_file()}
 assert input_inventory(output/'pilot-scenario/case')==input_inventory(output/'build/producer-case')==build['input_inventory']
 forcing=output/'joint-scenario/energy30.dat';full=output/'full';suite=output/'suite';reports={}
 with contextlib.redirect_stdout(io.StringIO()):
  reports['pilot']=read(output/'pilot',output/'pilot-scenario/energy30.dat',output/'PILOT_INDEPENDENT.json')
  for label,folder in [('full',full),('cold1',suite/'cold-after1'),('cold2',suite/'cold-after2'),('retry2',suite/'clean-retry-day2'),('retry4',suite/'clean-retry-day4')]:reports[label]=read(folder,forcing,output/(label+'-INDEPENDENT.json'))
  fresh=control.prepare(output/'pilot',output/'pilot-scenario/case',output/'pilot-scenario/energy30.dat',output/'PILOT_INDEPENDENT.json',output/'fresh-independent-control')
 design=json.loads((output/'joint-scenario/CONTROL.json').read_bytes())
 assert fresh['uniform_initial_temperature_C']==design['uniform_initial_temperature_C'] and design['actual_method_source']==producer
 assert design['method_sha256'] in (H(blob(producer,'tests/nomacro_energy30/control.py')),H(blob(producer,'tests/nomacro_energy30/control.py').replace(b'\n',b'\r\n')))
 assert input_inventory(output/'fresh-independent-control/case')==input_inventory(output/'joint-scenario/case')
 assert (output/'fresh-independent-control/energy30.dat').read_bytes()==forcing.read_bytes()
 binding=json.loads((full/'BINDING.json').read_bytes());association=binding['explicit_runtime_association']
 assert association['kind']=='EXACT_NUMERICAL_SOURCE_RUNTIME_INITIAL_TEMPERATURE_ASSOCIATION'
 assert association['compiled_inputs']==build['input_inventory'] and association['runtime_inputs']==input_inventory(output/'joint-scenario/case')==binding['inputs']
 assert association['complete_numerical_source_sha256']==build['generated_normalized_closure']
 for n,sha in association['complete_numerical_source_sha256'].items():assert H((full/'association-source-only'/n).read_bytes().replace(b'\r\n',b'\n'))==sha
 actual=list(frames(full/'original/energy08-trace.txt'));water=list(frames(output/'pilot/original/energy08-trace.txt'));assert len(actual)==len(water)==r['actual_pilot_joint_water_event_packets_identical']
 for a,b in zip(water,actual):
  assert a[:2]==b[:2] and a[2]['contact'][1]==b[2]['contact'][1]==0 and a[2]['contact_t'][0]==b[2]['contact_t'][0]==0
  assert {k:v for k,v in a[2].items() if k not in ('temperature0','contact','contact_t')}=={k:v for k,v in b[2].items() if k not in ('temperature0','contact','contact_t')}
 for cut in (1,2):
  folder=suite/('cold-after'+str(cut));cp=full/f'accepted-column-1-day-{cut}.zip';clock=native(cp)['clock']
  assert list(frames(folder/'original/energy08-trace.txt'))==[q for q in actual if q[0]>=clock]
  for day in range(cut+1,5):assert checkpoint(full/f'accepted-column-1-day-{day}.zip')==checkpoint(folder/f'accepted-column-1-day-{day}.zip')
 for day in (2,4):
  folder=suite/f'clean-retry-day{day}';assert checkpoint(full/f'accepted-column-1-day-{day}.zip')==checkpoint(folder/f'accepted-column-1-day-{day}.zip')
  assert json.loads((folder/'BINDING.json').read_bytes())==binding
 for label,q in r['negative_controls'].items():
  folder=suite/label;stderr=(folder/'original/donor.stderr').read_bytes()
  if label=='pending-native':
   assert not (folder/'original/macro.bin').exists() and not (folder/'original/energy08-trace.txt').exists()
   assert b'E30 native requires accepted closed day before opening writer' in stderr
  else:
   assert H(stderr)==q['stderr_sha256'] and b'E30 late Snow caloric refusal after actual thermal work' in stderr
   observed=list(frames(folder/'original/energy08-trace.txt'));assert len(observed)==q['completed_thermal_steps']>0
   if label.startswith('late-day'):
    day=int(label[-1]);cp=full/f'accepted-column-1-day-{day-1}.zip';owner=checkpoint(cp)['macro.bin'];owner=owner[owner.index(b'S5SE3001'):]
    assert (folder/'original/energy30-accepted-before.bin').read_bytes()==(folder/'original/energy30-accepted-after.bin').read_bytes()==owner
    clock=native(cp)['clock'];assert observed==[v for v in actual if clock<=v[0]<clock+1] and not list(folder.glob('accepted-column-*.zip'))
   else:
    day=q['last_accepted_day']+1;clock=native(full/f'accepted-column-1-day-{day}.zip')['clock'];assert observed==[v for v in actual if v[0]<clock]
    assert json.loads((folder/'EXECUTION.json').read_bytes())['accepted_days']==q['last_accepted_day'] and not (folder/f'accepted-column-1-day-{day}.zip').exists()
 for label,q in r['native_decoder_controls'].items():
  folder=suite/('native-'+label);assert H((folder/'macro-origin.bin').read_bytes())==q['raw_native_sha256']
  assert q['returncode']!=0 and q['actual_thermal_steps']==0 and q['expected_refusal'].encode() in (folder/'donor.stderr').read_bytes()
 assert native(full/'accepted-column-1-day-2.zip')['liquid']==.2
 assert not r['universal_private_water_crop_rollback_qualified'] and not r['whole_SWAP_energy_qualified'] and r['excluded_pair_actual_selections']==0
 result=dict(status='ORIGINAL_NATIVE_HTTP_ATMOSPHERIC_PHASE_FULL_ENERGY_NATIVE_AND_REAL_REFUSAL_CUSTODY_PASS',artifact_id=str(artifact),original_HTTP_sha256=H(body),original_HTTP_bytes=len(body),actual_scientific_source=producer,actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),compiler_sha256=pin,optimization=opt,actual_objects_checked=checked,actual_imported_original_files_checked=len(imported['files']),actual_retained_E29_E28_files_checked=len(saved['files']),actual_pilot_joint_water_event_packets_checked=len(actual),actual_numerical_source_association_files_checked=len(association['complete_numerical_source_sha256']),full_native_hot_cold_and_retry_exact=True,actual_nonzero_retained_liquid_restored=True,accepted_owner_rain_contact_and_sublimation_late_refusals_exact=True,maximum_cell_J_cm2=reports['full']['maximum_cell_J_cm2'],maximum_full_period_J_cm2=reports['full']['maximum_full_period_J_cm2'],maximum_pilot_cell_J_cm2=reports['pilot']['maximum_cell_J_cm2'],maximum_pilot_full_period_J_cm2=reports['pilot']['maximum_full_period_J_cm2'],maximum_full_period_over_all_positive_windows_J_cm2=max(float(q['maximum_full_period_J_cm2']) for q in reports.values()),compiler_executions=0,production_model_executions=0,independent_reference_operator_solves=fresh['reference_operator_solves'],whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--zip',type=pathlib.Path,required=True);p.add_argument('--artifact-id',required=True);p.add_argument('--sha256',required=True);p.add_argument('--producer',required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read_http(a.zip,a.artifact_id,a.sha256,a.producer,a.output)
