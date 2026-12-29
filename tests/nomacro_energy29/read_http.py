"""Independent actual native HTTP/object/input/energy/rollback custody reader."""
import argparse,contextlib,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy29 import control
from tests.nomacro_energy29.read_application import read,native,read_native
from tests.nomacro_energy26.retained import native as provider_archive
from app.soil_energy08.protocol import frames
H=lambda b:hashlib.sha256(b).hexdigest()
def blob(ref,path):return subprocess.check_output(['git','cat-file','blob',ref+':'+path],cwd=ROOT)
def checkpoint(path):
 with zipfile.ZipFile(path) as z:return {n:z.read(n) for n in ('result.end','macro.bin')}
def read_http(path,artifact,expected,producer,output):
 body=path.read_bytes();assert H(body)==expected;output.mkdir(exist_ok=False)
 z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
 for item in z.infolist():
  p=pathlib.PurePosixPath(item.filename);assert not p.is_absolute() and '..' not in p.parts
  assert item.external_attr>>16&0o170000!=0o120000
 r=json.loads(z.read('RESULT.json'));build=json.loads(z.read('build/BUILD.json'))
 assert r['status']=='BOUNDED_APPLICATION_ENERGY_NATIVE_AND_REAL_REFUSAL_CLEAN_RETRY_PASS'
 assert r['actual_scientific_source']==build['actual_source']==producer
 pin,opt=r['compiler_sha256'],r['optimization'];assert (pin,opt)==(build['compiler_sha256'],build['optimization'])
 old,provenance=control.retained(pin,opt);assert r['original_E28']==provenance
 prior=json.loads(old.read('build/BUILD.json'));assert H(old.read('build/BUILD.json'))==build['original_E28_BUILD_sha256']
 assert build['original_E28_actual_compiled_source']==prior['actual_source']
 imported=json.loads(z.read('recovered/REUSED.json'));original,original_identity=provider_archive(opt,pin)
 assert imported['provenance']==original_identity
 for n,q in imported['files'].items():
  b=original.read(q['original_member']);assert len(b)==q['bytes'] and H(b)==q['sha256']
 old_recovery=json.loads(old.read('recovered/REUSED.json'))
 assert build['actual_donor_flags']==old_recovery['original_parent_BUILD']['identity']['donor_flags']
 assert build['actual_donor_flags'][0]=='-'+opt
 for p,sha in {**build['sources'],**build['runtime_sources']}.items():
  b=blob(producer,p);assert sha in (H(b),H(b.replace(b'\n',b'\r\n'))),p
  assert (ROOT/p).read_bytes().replace(b'\r\n',b'\n')==b,p
 for p,sha in build['generated'].items():assert H(z.read('build/'+p))==sha,p
 assert H(z.read('build/energy29-donor'+('.exe' if pin.startswith('863582') else '')))==build['donor_sha256']
 assert build['kernel_sha256']==prior['kernel_sha256'] and not build['kernel_recompiled'] and not build['original_provider_recompiled']
 assert H(z.read('build/day_kernel'+('.exe' if pin.startswith('863582') else '')))==build['kernel_sha256']
 checked=0
 for name,sha in build['objects'].items():
  if name in build['reused_objects']:
   q=build['reused_objects'][name];assert sha==q['sha256']==prior['objects'][name]
   previous=old.read('build/'+name) if 'build/'+name in old.namelist() else original.read('native/provider/build/swap-obj/'+name)
   assert H(previous)==sha
  else:assert H(z.read('build/'+name))==sha
  checked+=1
 assert checked==87 and len(build['commands'])==6
 # Extract only current evidence, never imported old provider/compiler bodies.
 inventory={}
 for item in z.infolist():
  n=item.filename
  if item.is_dir() or not n.startswith(('full/','suite/','scenario/','control/')):continue
  p=output/n;p.parent.mkdir(parents=True,exist_ok=True);b=z.read(n);p.write_bytes(b);inventory[n]=H(b)
 forcing=output/'scenario/energy29.dat';full=output/'full';suite=output/'suite'
 reference=json.loads((output/'control/CONTROL.json').read_bytes())
 assert reference['actual_reference_source']==producer and reference['actual_reference_method_sha256'] in (H(blob(producer,'tests/nomacro_energy29/control.py')),H(blob(producer,'tests/nomacro_energy29/control.py').replace(b'\n',b'\r\n')))
 assert (output/'control/ORIGINAL_E28_WATER_PACKETS.txt').read_bytes()==old.read('suite/full/original/energy08-trace.txt')
 with contextlib.redirect_stdout(io.StringIO()):
  fresh=control.prepare(output/'fresh-prospective-reference',pin,opt)
  reports={label:read(folder,forcing,output/(label+'-INDEPENDENT.json')) for label,folder in [('full',full),('cold',suite/'cold'),('retry',suite/'clean-retry'),('active-retry',suite/'active-contact-clean-retry')]}
 assert fresh['uniform_initial_temperature_C']==reference['uniform_initial_temperature_C']
 actual=list(frames(full/'original/energy08-trace.txt'));water=list(frames(output/'control/ORIGINAL_E28_WATER_PACKETS.txt'))
 assert len(actual)==len(water)==r['unchanged_actual_water_event_packets']
 for a,b in zip(water,actual):
  assert a[:2]==b[:2] and a[2]['contact'][1]==b[2]['contact'][1]==0
  assert a[2]['contact_t'][0]==b[2]['contact_t'][0]==0
  assert {k:v for k,v in a[2].items() if k not in ('temperature0','contact','contact_t')}=={k:v for k,v in b[2].items() if k not in ('temperature0','contact','contact_t')}
 for day in (2,3):assert checkpoint(full/f'accepted-column-1-day-{day}.zip')==checkpoint(suite/f'cold/accepted-column-1-day-{day}.zip')
 first=full/'accepted-column-1-day-1.zip';cut=native(first)['clock']
 assert checkpoint(first)==checkpoint(suite/'active-contact-clean-retry/accepted-column-1-day-1.zip')
 assert checkpoint(full/'accepted-column-1-day-2.zip')==checkpoint(suite/'clean-retry/accepted-column-1-day-2.zip')
 assert list(frames(suite/'cold/original/energy08-trace.txt'))==[q for q in actual if q[0]>=cut]
 owner=checkpoint(first)['macro.bin'];owner=owner[owner.index(b'S5SE2901'):]
 for label,q in r['negative_controls'].items():
  folder=suite/label;assert not list(folder.glob('accepted-column-*.zip'))
  stderr=(folder/'original/donor.stderr').read_bytes()
  if label=='pending-native':
   assert b'E29 native requires accepted closed day before opening writer' in stderr
   assert not (folder/'original/macro.bin').exists() and not (folder/'original/energy08-trace.txt').exists()
  else:
   assert H(stderr)==q['stderr_sha256'] and b'E29 late Snow caloric refusal after actual thermal work' in stderr
   observed=list(frames(folder/'original/energy08-trace.txt'));assert len(observed)==q['actual_completed_thermal_steps']>0
  if label in ('late-caloric-refusal','active-contact-late-refusal'):
   before=(folder/'original/energy29-accepted-before.bin').read_bytes();after=(folder/'original/energy29-accepted-after.bin').read_bytes();assert before==after
   if label=='late-caloric-refusal':assert before==owner
   else:
    assert observed==[q for q in actual if q[0]<cut]
    seed=read_native(b'S5EW2901'+before)
    assert seed['days']==0 and seed['water']==actual[0][2]['water0'] and seed['temperature']==actual[0][2]['temperature0']
 for label,q in r['actual_native_decoder_controls'].items():
  folder=suite/('native-'+label);assert H((folder/'macro-origin.bin').read_bytes())==q['raw_native_sha256']
  assert q['expected_refusal'].encode() in (folder/'donor.stderr').read_bytes()
  assert q['returncode']!=0 and q['actual_thermal_steps']==0
 assert not r['failed_worker_original_private_water_crop_bytes_restored'] and not r['whole_SWAP_energy_qualified'] and r['excluded_pair_actual_selections']==0
 result=dict(status='ORIGINAL_NATIVE_HTTP_CONTACT_FULL_ENERGY_AND_REAL_REFUSAL_CUSTODY_PASS',artifact_id=artifact,original_HTTP_sha256=H(body),original_HTTP_bytes=len(body),actual_scientific_source=producer,actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),compiler_sha256=pin,optimization=opt,actual_objects_checked=checked,actual_imported_original_files_checked=len(imported['files']),actual_primary_water_event_packets_checked=len(actual),actual_active_contact=True,full_native_hot_cold_and_retry_exact=True,accepted_owner_late_refusal_bytes_exact=True,maximum_cell_J_cm2=reports['full']['maximum_cell_J_cm2'],maximum_full_period_J_cm2=reports['full']['maximum_full_period_J_cm2'],compiler_executions=0,production_model_executions=0,independent_reference_operator_solves=fresh['reference_operator_solves'],whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--zip',type=pathlib.Path,required=True);p.add_argument('--artifact-id',required=True);p.add_argument('--sha256',required=True);p.add_argument('--producer',required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read_http(a.zip,a.artifact_id,a.sha256,a.producer,a.output)
