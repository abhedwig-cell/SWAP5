"""Independent actual-source, physics, thermal, native and public byte audit for one cohort."""
from pathlib import Path
import hashlib,json,math,struct,subprocess
from active_tillage47_control_science import source_identity,checkpoint
from active_tillage49_host_science import observe,crc64
from active_tillage51_temperature_science import observe as thermal
from boundary_unit50_inline_archive_science import same_horizon_mutants
R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
def git_source(ref,path):return subprocess.check_output(['git','show',ref+':'+path],cwd=R)
def audit_cohort(current,root,resolve,expected_source,opt,platform):
 batch=json.loads(current.get(root+'/RESULT.json'));records=[]
 assert batch['actual_source']==expected_source and batch['optimization']==opt
 assert batch['status']=='EIGHT_CURRENT_THERMAL_TILLAGE51_PERIODS_NATIVE_PUBLIC_EARLY_AND_INDEPENDENT_SCIENCE_PASS_NOT_ADMITTED' and len(batch['contexts'])==8
 for c in batch['contexts']:
  profile=resolve(c['actual_profile']);qraw=(profile/'RESULT.json').read_bytes();q=json.loads(qraw);bundle=resolve(c['actual_bundle']);meta_raw=(bundle/'BUILD.json').read_bytes();meta=json.loads(meta_raw)
  assert H(qraw)==c['actual_profile_RESULT_sha256'] and H(meta_raw)==c['actual_BUILD_sha256'];assert q['actual_binary_producer_source']==expected_source;source_identity(meta,expected_source)
  assert platform!='Windows' or meta['identity']['compiler_sha256']=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
  for key in ('donor_flags','kernel_flags'):assert all(v in meta['identity'][key] for v in ('-'+opt,'-ffp-contract=off','-march=x86-64','-mtune=generic'))
  for name,digest in meta['executable_sha256'].items():assert H((bundle/('day_'+name+('.exe' if platform=='Windows' else ''))).read_bytes())==digest
  science=observe(profile,bundle,resolve(q['input_root']),resolve)
  # The original Linux report and Windows readback differ slightly in this
  # recomputed diagnostic, not in native state. Preserve both reports and
  # independently enforce the original per-node 1e-10 water-law bound.
  metric='maximum_water_law_error'
  assert {k:v for k,v in science.items() if k!=metric}=={k:v for k,v in c['science'].items() if k!=metric}
  assert all(math.isfinite(v) and 0<=v<=1e-10 for v in (science[metric],c['science'][metric]))
  diagnostic=dict(original_report=c['science'][metric],independently_recomputed=science[metric],unchanged_per_node_acceptance_bound=1e-10)
  assert science['days']==35 and len(science['cold'])>=8
  temperature=thermal(profile,resolve(q['input_root']),resolve)
  # The temperature-law checker has already enforced 1e-12 at every node
  # and exact restored fields. Compare immutable stream hashes and counts;
  # retain both hosts' recomputed maxima instead of requiring their bits equal.
  strip=lambda value:{k:([{a:b for a,b in v.items() if a not in ('path','maximum_temperature_error')} for v in x] if k=='observations' else x) for k,x in value.items()}
  assert strip(temperature)==strip(c['temperature'])
  thermal_diagnostics=[]
  for actual,original in zip(temperature['observations'],c['temperature']['observations']):
   assert all(math.isfinite(v) and 0<=v<=1e-12 for v in (actual['maximum_temperature_error'],original['maximum_temperature_error']))
   thermal_diagnostics.append(dict(stdout_sha256=actual['stdout_sha256'],original_report=original['maximum_temperature_error'],independently_recomputed=actual['maximum_temperature_error'],unchanged_per_node_acceptance_bound=1e-12))
  original_zip=(profile/'trajectory/accepted-column-1-day-1.zip').read_bytes();genuine,_=checkpoint(original_zip);native=c['compiled'];assert native['actual_original_checkpoint_sha256']==H(original_zip) and native['actual_reader_BUILD_sha256']==H(meta_raw)
  expected=same_horizon_mutants(genuine['macro.bin']);roles=set();refusals=positive=0
  for v in native['controls']:
   target=resolve(v['actual_output']);raw=(target/'origin/macro.bin').read_bytes();stdout=(target/'donor.stdout').read_bytes();stderr=(target/'donor.stderr').read_bytes();yes=v['role'].startswith('genuine')
   assert H(raw)==v['sha256'] and v['ready']==yes and b'HYBRID_DAY_RETURN' not in stdout
   footer=len(raw)-struct.unpack_from('<q',raw,len(raw)-8)[0];payload=footer+160
   assert crc64(raw[footer:-16])==struct.unpack_from('<Q',raw,len(raw)-16)[0] and crc64(raw[payload+136:-40])==struct.unpack_from('<Q',raw,len(raw)-40)[0]
   if yes:assert raw==genuine['macro.bin'] and b'HYBRID_READY' in stdout and not stderr and v['returncode']==100 and v['receipt_refusal'] is None;positive+=1
   else:assert raw!=genuine['macro.bin'] and b'HYBRID_READY' not in stdout and b'ERROR STOP' in stderr and v['returncode'] not in (0,100) and v['receipt_refusal'];refusals+=1
   if v['role'] in expected:assert raw==expected[v['role']];roles.add(v['role'])
  assert roles==set(expected) and positive==2
  label=c['short'];public=c['public'];pubroot=current.view(root+'/'+label+'p');assert json.loads((pubroot/'RESULT.json').read_bytes())==public
  assert all(public[k] for k in ('discard_no_state_advance','replay_exact','accept_exact','recovered_following_day_exact')) and public['public_endpoints']==4 and public['origin_day']==14
  assert public['actual_public_origin_sha256']==public['original_origin_sha256']==H((profile/'trajectory/accepted-column-1-day-14.zip').read_bytes())
  for folder,day in (('external/trial-1',15),('external/trial-2',15),('external',15),('recovered/trial-1',16)):
   filename=f'accepted-column-1-day-{day}.zip';actual,manifest=checkpoint((pubroot/folder/filename).read_bytes());warm,_=checkpoint((profile/'trajectory'/filename).read_bytes())
   assert {k:v for k,v in manifest['binding'].items() if k!='external_daily'}==meta['binding']
   coupling=manifest['binding'].get('external_daily')
   if folder=='external':
    body=git_source(batch['actual_source'],'app/hybrid_water/daily_coupling.py');assert {k:v for k,v in coupling.items() if k!='source_sha256'}==dict(version=1,coupling_id='tillage48-original-output',forcing='original-project') and coupling['source_sha256'] in (H(body),H(body.replace(b'\n',b'\r\n')))
   else:assert coupling is None
   assert all(actual[k]==warm[k] for k in ('macro.bin','result.end'))
   if folder!='external':
    thermal_rows=lambda raw:[tuple(map(float,line.split()[1:])) for line in raw.decode('utf8').splitlines() if line.startswith('HYBRID_TILLAGE_TEMPERATURE ')]
    baseline=thermal_rows((profile/'trajectory/original/donor.stdout').read_bytes());lookup={v[0]:v for v in baseline}
    trial=thermal_rows((pubroot/folder/'original/donor.stdout').read_bytes());assert len(trial)==2
    assert trial==[lookup[baseline[0][0]+day-1],lookup[baseline[0][0]+day]]
  early=c['early'];earlyroot=current.view(root+'/'+label+'e');assert json.loads((earlyroot/'RESULT.json').read_bytes())==early and early['model_process_attempts']==early['model_prepare_attempts']==[] and early['physical_model_days']==0 and early['genuine_initial_reader_accepted']
  assert H(resolve(public['actual_current_reader_checkpoint']).read_bytes())==early['actual_origin_sha256']
  for v in early['controls']:
   data=(earlyroot/(v['role']+'.zip')).read_bytes();files,_=checkpoint(data);assert H(data)==v['forged_zip_sha256'] and H(files['macro.bin'])==v['mutant_native_sha256'] and v['error']
  assert len(early['controls'])==3
  records.append(dict(optimization=opt,case=c['case'],actual_model_producer=q['actual_binary_producer_source'],actual_control_observer=batch['actual_source'],science=science,water_law_diagnostic_reporting=diagnostic,temperature=strip(temperature),temperature_diagnostic_reporting=thermal_diagnostics,compiled_refusals=refusals,genuine_compiled=positive,new_same_horizon_and_compartment_mutants_exact=True,public_endpoints=4,early_refusals=3))
 assert len(records)==8
 return records
