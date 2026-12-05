"""Independent original envelopes, console observations and public disk endpoint read."""
from pathlib import Path
import hashlib,io,json,zipfile
import argparse
p=argparse.ArgumentParser();p.add_argument('--evidence',type=Path,required=True);a=p.parse_args();E=a.evidence;W=E.parent;H=lambda b:hashlib.sha256(b).hexdigest()
selected=[('gwcde','reactive-cde-ordinary-groundwater1','v1','v2'),('gwage','age-log81-groundwater1','v4','v4'),('uwater','water-log81-undrained6','v1','v1'),('ucde','reactive-cde-ordinary-undrained6','v1','v1'),('uage','age-ordinary-undrained6','v1','v1'),('flux','water-ordinary-flux2','v1','v1')]
def envelope(raw):
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None;manifest=json.loads(z.read('checkpoint.json'));files={n:z.read(n) for n in ('macro.bin','result.end')}
 assert manifest['files']=={n:H(b) for n,b in files.items()};return manifest,files
q=dict(status='RUNNING_INDEPENDENT_SIX_PUBLIC_AND_FOOTER_RAW_READ',contexts=[],model_executions_this_read=0,compiler_executions_this_read=0,canonical_admission=False)
for tag,name,bv,pv in selected:
 build=W/('m64-'+tag+'-O0-'+bv)/'bundle';br=(build/'BUILD.json').read_bytes();meta=json.loads(br);assert H((build/'day_donor.exe').read_bytes())==meta['executable_sha256']['donor']
 profile=E/('mean64-'+tag+'-O0-prototype-'+pv);original=(profile/'trajectory/accepted-column-1-day-2.zip').read_bytes();manifest,files=envelope(original)
 root=E/('mean64-'+tag+'-native-controls-v1');raw=(root/'RESULT.json').read_bytes();n=json.loads(raw);assert n['status']=='TWENTY_NINE_COMPILED_BOUNDARY64_FOOTER_KIND_REFUSALS_PUBLIC_EARLY_REFUSALS_AND_TWO_GENUINE_INITIALIZATIONS_PASS' and n['actual_BUILD_sha256']==H(br)
 assert n['actual_original_checkpoint_sha256']==H(original) and n['Fortran_compiler_executions']==n['physical_model_days']==0
 assert len(n['controls'])==31 and len({c['role'] for c in n['controls']})==31
 for item in n['controls']:
  role=item['role'];genuine=role.startswith('genuine');out=(root/role/'donor.stdout').read_bytes();err=(root/role/'donor.stderr').read_bytes();assert (b'HYBRID_READY' in out)==genuine==item['ready'] and b'HYBRID_DAY_RETURN' not in out
  assert item['returncode']==100 if genuine else item['returncode']!=0
  actual=(root/role/'original/restart.mac').read_bytes() if (root/role/'original/restart.mac').exists() else (root/role/'origin/macro.bin').read_bytes();assert H(actual)==item['native_sha256']
  if genuine:assert actual==files['macro.bin'] and item['python_structural_refusal'] is None
  else:
   attack=(root/role/'coherent-manifest-forgery.zip').read_bytes();m,f=envelope(attack);assert H(attack)==item['forged_zip_sha256'] and f['macro.bin']==actual and f['result.end']==files['result.end'] and m['binding']==manifest['binding'] and m['receipt']==manifest['receipt']
   assert item['python_structural_refusal'] and item['public_constructor_refusal'] and item['public_model_process_attempts']==[] and err
 public=E/('mean64-'+tag+'-public-transactions-v1');pr=(public/'RESULT.json').read_bytes();p=json.loads(pr);assert p['status']=='PUBLIC_BOUNDARY64_MEAN7_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS'
 assert p['actual_BUILD_sha256']==H(br) and p['actual_origin_sha256']==H(original) and p['physical_Fortran_compiler_executions']==0 and p['public_endpoints']==8 and p['one_day_physical_trials']==4
 for key in ('discard_no_state_advance','replay_exact','disk_recovery_following_day_exact','complete_native_endpoint_exact'):assert p[key] is True
 _,actual=envelope(Path(p['actual_public_checkpoint']).read_bytes());_,expected=envelope((profile/'trajectory/accepted-column-1-day-4.zip').read_bytes());assert actual==expected
 q['contexts'].append(dict(name=name,actual_model_producer=n['actual_model_producer'],actual_BUILD_sha256=H(br),footer_result_sha256=H(raw),public_result_sha256=H(pr),actual_coherent_compiled_and_public_refusals=29,actual_genuine_zero_day_controls=2,public_complete_native_endpoint_bits_exact=True,public_one_day_trials_separate=4,public_endpoints=8))
q['status']='INDEPENDENT_SIX_PUBLIC_DISK_NATIVE_IDENTITIES_174_COHERENT_REFUSALS_AND12_GENUINE_CONTROLS_PASS';print(json.dumps(q,indent=2))
