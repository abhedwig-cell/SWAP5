"""Independent actual65 public envelopes and coherent native counterfactual bytes."""
from pathlib import Path
import argparse,hashlib,io,json,math,struct,zipfile
from coefficient55_checkpoint_science import native_records
H=lambda b:hashlib.sha256(b).hexdigest()
def envelope(raw):
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None;manifest=json.loads(z.read('checkpoint.json'));files={n:z.read(n) for n in ('macro.bin','result.end')}
 assert manifest['files']=={n:H(b) for n,b in files.items()};return manifest,files

def observe(E):
 W=E.parent;root=E/'mean65-targeted-B-public-native-controls-v1';campaign=json.loads((E/'mean65-targeted-B-Windows-O0-v2/CAMPAIGN.json').read_bytes());controls=json.loads((root/'RESULT.json').read_bytes());assert len(controls['contexts'])==len(campaign['contexts'])==10 and controls['status'].startswith('TEN_TARGETED_B65_')
 q=dict(status='RUNNING_INDEPENDENT65_PUBLIC_NATIVE_RAW_READ',contexts=[],model_executions_this_read=0,compiler_executions_this_read=0,canonical_admission=False);totals=dict(public_endpoints=0,public_one_day_trials=0,footer_refusals=0,public_early_refusals=0,hydraulic_refusals=0,numerical_temperature_refusals=0,analytical_derived_cache_controls=0,genuine_controls=0)
 for i,item in enumerate(campaign['contexts']):
  name=item['name'];build=W/'m65-targeted-B-O0-v1'/name/'bundle';br=(build/'BUILD.json').read_bytes();meta=json.loads(br);assert H(br)==item['actual_BUILD_sha256'];assert H((build/'day_donor.exe').read_bytes())==meta['executable_sha256']['donor'];profile=Path(item['profile']);original=(profile/'trajectory/accepted-column-1-day-2.zip').read_bytes();manifest,files=envelope(original);row=dict(name=name,actual_model_producer=item['actual_model_producer'],actual_BUILD_sha256=H(br))
  public=root/(str(i)+'-public');raw=(public/'RESULT.json').read_bytes();p=json.loads(raw);assert p['actual_BUILD_sha256']==H(br) and p['actual_origin_sha256']==H(original) and p['physical_Fortran_compiler_executions']==0 and p['public_endpoints']==8 and p['one_day_physical_trials']==4
  assert p['status']=='PUBLIC_THERMAL_BOUNDARY65_MEAN7_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS'
  for key in ('discard_no_state_advance','replay_exact','disk_recovery_following_day_exact','complete_native_endpoint_exact'):assert p[key] is True
  _,actual=envelope(Path(p['actual_public_checkpoint']).read_bytes());_,expected=envelope((profile/'trajectory/accepted-column-1-day-4.zip').read_bytes());assert actual==expected;row['public_result_sha256']=H(raw);totals['public_endpoints']+=8;totals['public_one_day_trials']+=4
  footer=root/(str(i)+'-footer')
  if footer.exists():
   raw=(footer/'RESULT.json').read_bytes();n=json.loads(raw);assert n['actual_BUILD_sha256']==H(br) and n['actual_original_checkpoint_sha256']==H(original) and n['Fortran_compiler_executions']==n['physical_model_days']==0 and len(n['controls'])==31
   for c in n['controls']:
    role=c['role'];genuine=role.startswith('genuine');out=(footer/role/'donor.stdout').read_bytes();err=(footer/role/'donor.stderr').read_bytes();assert (b'HYBRID_READY' in out)==genuine==c['ready'] and b'HYBRID_DAY_RETURN' not in out
    value=(footer/role/'origin/macro.bin').read_bytes();assert H(value)==c['native_sha256']
    if genuine:assert value==files['macro.bin'] and c['returncode']==100;totals['genuine_controls']+=1
    else:
     attack=(footer/role/'coherent-manifest-forgery.zip').read_bytes();m,f=envelope(attack);assert H(attack)==c['forged_zip_sha256'] and f['macro.bin']==value and f['result.end']==files['result.end'] and m['binding']==manifest['binding'] and m['receipt']==manifest['receipt'];assert c['python_structural_refusal'] and c['public_constructor_refusal'] and c['public_model_process_attempts']==[] and err and c['returncode']!=0;totals['footer_refusals']+=1;totals['public_early_refusals']+=1
   row['footer_result_sha256']=H(raw)
  hyd=root/(str(i)+'-hydraulic')
  if hyd.exists():
   raw=(hyd/'RESULT.json').read_bytes();n=json.loads(raw);assert n['actual_BUILD_sha256']==H(br) and len(n['controls'])==7
   for c in n['controls']:
    target=hyd/c['role'];attack=(target/'coherent-envelope.zip').read_bytes();m,f=envelope(attack);assert H(attack)==c['coherent_envelope_sha256'] and f['result.end']==files['result.end'] and m['binding']==manifest['binding'] and m['receipt']==manifest['receipt']
    out=(target/'native.stdout').read_bytes();err=(target/'native.stderr').read_bytes();assert H(out)==c['stdout_sha256'] and H(err)==c['stderr_sha256'] and b'HYBRID_DAY_RETURN' not in out;genuine=c['role'].startswith('genuine');assert (b'HYBRID_READY' in out)==genuine==c['READY']
    if genuine:assert c['returncode']==100 and f==files;totals['genuine_controls']+=1
    else:assert c['returncode']!=0 and f['macro.bin']!=files['macro.bin'] and b'groundwater' in err.lower();totals['hydraulic_refusals']+=1
   row['hydraulic_result_sha256']=H(raw)
  temp=root/(str(i)+'-temperature');raw=(temp/'RESULT.json').read_bytes();n=json.loads(raw);assert n['actual_BUILD_sha256']==H(br) and len(n['controls'])==2 and n['physical_model_days']==n['compiler_executions']==0
  genuine=(temp/'genuine/original/restart.end').read_bytes();bad=(temp/'NaN-first-TSOIL/original/restart.end').read_bytes();records=native_records(genuine);at=6;evap=struct.unpack('<i',records[at])[0];at+=1+(1 if evap==1 else 2 if evap==2 else 0);assert struct.unpack('<i',records[at])[0]==0 and struct.unpack('<i',records[at+1])[0]==1;at+=2;offset=sum(8+len(v) for v in records[:at])+4;assert bad[:offset]==genuine[:offset] and bad[offset+8:]==genuine[offset+8:] and math.isnan(struct.unpack_from('<d',bad,offset)[0]);expected=(Path(item['witness'])/'day-2/original/native-theta-dz-temperature-witness.bin').read_bytes()
  for c in n['controls']:
   target=temp/c['role'];out=(target/'native.stdout').read_bytes();err=(target/'native.stderr').read_bytes();assert H(out)==c['stdout_sha256'] and H(err)==c['stderr_sha256'] and b'HYBRID_DAY_RETURN' not in out
   numeric_bad=n['temperature_route']=='numerical' and c['role']!='genuine'
   if numeric_bad:assert not c['READY'] and c['returncode']!=100 and b'Nonfinite original mean7 thermal state before readiness' in err;totals['numerical_temperature_refusals']+=1
   else:
    assert c['READY'] and c['returncode']==100 and (target/'original/native-theta-dz-temperature-witness.bin').read_bytes()==expected
    if c['role']=='genuine':totals['genuine_controls']+=1
    else:totals['analytical_derived_cache_controls']+=1
  row['temperature_result_sha256']=H(raw);q['contexts'].append(row)
 assert totals==dict(public_endpoints=80,public_one_day_trials=40,footer_refusals=87,public_early_refusals=87,hydraulic_refusals=20,numerical_temperature_refusals=5,analytical_derived_cache_controls=5,genuine_controls=24),totals
 q.update(status='INDEPENDENT65_TEN_PUBLIC_NATIVE_IDENTITIES_COHERENT_REFUSALS_AND_OWNING_TEMPERATURE_CONTROLS_PASS',totals=totals);return q
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--evidence',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=observe(a.evidence);assert not a.output.exists();a.output.write_text(json.dumps(q,indent=2)+'\n');print(q['status'])
