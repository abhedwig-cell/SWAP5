"""Independent coherent crop63 native refusal observations; zero executions."""
import hashlib,io,json,math,struct,zipfile
H=lambda b:hashlib.sha256(b).hexdigest()

def native_controls(store,prefix):
 raw=store.get(prefix+'/RESULT.json');q=json.loads(raw)
 assert q['status']=='ACTUAL_CROP63_NONFINITE_CROP_NATIVE_REFUSALS_PASS_ZERO_MODEL_DAYS'
 assert q['physical_model_days']==q['compiler_executions']==0 and len(q['controls'])==3
 saved={};observations=[]
 for row in q['controls']:
  role=row['role'];envelope=store.get(prefix+'/'+role+'/actual-consumer-envelope.zip')
  assert H(envelope)==row['actual_envelope_sha256']
  with zipfile.ZipFile(io.BytesIO(envelope)) as z:
   manifest=json.loads(z.read('checkpoint.json'));files={n:z.read(n) for n in ('macro.bin','result.end')}
  assert manifest['files']=={n:H(b) for n,b in files.items()}
  stdout=store.get(prefix+'/'+role+'/consumer.stdout');stderr=store.get(prefix+'/'+role+'/consumer.stderr')
  assert H(stdout)==row['stdout_sha256'] and H(stderr)==row['stderr_sha256'] and b'HYBRID_DAY_RETURN' not in stdout
  if role=='genuine':
   assert row['READY'] and row['returncode']==100 and b'HYBRID_READY' in stdout
   saved=dict(files=files,manifest=manifest)
  else:
   assert role in ('NaN-WOFOST-WRT','NaN-WOFOST-LAI') and not row['READY'] and row['returncode']!=100 and b'HYBRID_READY' not in stdout
   assert any(message in stderr for message in (b'Nonfinite mean7 crop63 WOFOST state before readiness',b'Nonfinite mean7 crop63 root state before readiness'))
   assert files['macro.bin']==saved['files']['macro.bin'] and manifest['binding']==saved['manifest']['binding'] and manifest['receipt']==saved['manifest']['receipt']
   before,after=saved['files']['result.end'],files['result.end'];assert len(before)==len(after)
   changed=[i for i,(x,y) in enumerate(zip(before,after)) if x!=y];assert changed and max(changed)-min(changed)<8
   # Locate a record-sized binary64 scalar, not an arbitrary matching NaN
   # elsewhere in the byte stream. Record markers and all other bytes stay exact.
   from coefficient55_checkpoint_science import native_records
   left,right=native_records(before),native_records(after);indices=[i for i,(x,y) in enumerate(zip(left,right)) if x!=y]
   assert len(left)==len(right) and len(indices)==1
   index=indices[0];assert len(left[index])==len(right[index])==8
   assert math.isfinite(struct.unpack('<d',left[index])[0]) and math.isnan(struct.unpack('<d',right[index])[0])
  observations.append(dict(role=role,actual_envelope_sha256=H(envelope),original_binding_and_receipt_unchanged=True,READY=row['READY'],returncode=row['returncode']))
 return dict(status='INDEPENDENT_COHERENT_NATIVE_GENUINE_AND_TWO_SPECIFIC_CROP63_NONFINITE_GUARD_REFUSALS_PASS',
             actual_result_sha256=H(raw),actual_consumer_BUILD_sha256=q['actual_BUILD_sha256'],original_model_producer=q['actual_model_producer'],
             observations=observations,genuine_controls=1,nonfinite_refusals=2,
             producer_original_end_sha256_label_on_negative_rows_interpreted_as_counterfactual_end_hash=True,
             compiler_executions=0,model_executions=0)
