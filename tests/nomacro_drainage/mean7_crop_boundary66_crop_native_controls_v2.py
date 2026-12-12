"""Probe actual crop63 consumer with coherent genuine/nonfinite crop restart envelopes.

Zero new model days, no instrumented physical object, no original byte rewriting.
An observed missing refusal is recorded as a GAP, never a successful qualification.
"""
from pathlib import Path
import argparse,hashlib,io,json,math,re,struct,subprocess,sys,traceback,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
H=lambda b:hashlib.sha256(b).hexdigest()


def actual_wofost_slots(end,build,identity,wrt,lai):
 from coefficient55_checkpoint_science import native_records
 source=(build/'swapoutput.f90').read_bytes();assert H(source)==identity['donor_generated']['swapoutput.f90'];text=source.decode('cp1252')
 calls=re.findall(r'call\s+my_rw(?:s(?:dou|int)|adou)\s*\(unit_ini,\s*rw,\s*s_(pot|act)%(\w+)',text,re.I)
 expected=['wrt','wst','wlv','wso','dwrt','dwst','dwlv','laiexp','lai','ilv','sla','lvage','lv']
 assert [field.lower() for owner,field in calls if owner.lower()=='pot']==expected
 assert [field.lower() for owner,field in calls if owner.lower()=='act']==expected
 assert [owner.lower() for owner,field in calls]==['pot']*13+['act']*13
 records=native_records(end)
 def shape(i):
  if i<0 or i+13>=len(records) or [len(v) for v in records[i:i+10]]!=[8]*9+[4]:return False
  count=struct.unpack('<i',records[i+9])[0]
  return 0<count<=10000 and all(len(v)==8*count for v in records[i+10:i+13])
 candidates=[i for i in range(len(records)-13) if shape(i) and shape(i-13) and len(records[i+13])==4 and records[i]==struct.pack('<d',wrt) and records[i+8]==struct.pack('<d',lai)]
 assert len(candidates)==1,('No unique source-ordered actual WOFOST block',candidates)
 base=candidates[0];slots={name:sum(8+len(v) for v in records[:base+delta])+4 for name,delta in [('WRT',0),('LAI',8)]}
 assert end[slots['WRT']:slots['WRT']+8]==struct.pack('<d',wrt) and end[slots['LAI']:slots['LAI']+8]==struct.pack('<d',lai)
 return slots,dict(actual_swapoutput_source_sha256=H(source),potential_state_first_record=base-13,actual_state_first_record=base,actual_state_fields=expected,field_payload_offsets=slots,original_scalar_occurrences=dict(WRT=end.count(struct.pack('<d',wrt)),LAI=end.count(struct.pack('<d',lai))),source_order_and_typed_record_shape_verified=True)


def main():
 p=argparse.ArgumentParser()
 for key in ('inputs','reference-work','build','profile','probe','output'):p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--origin-build',type=Path)
 a=p.parse_args();assert not a.output.exists();a.output.mkdir()
 project=m.e.load(a.inputs,original_output=True);meta,case=m.validate_bundle(a.build,a.reference_work,project)
 br=(a.build/'BUILD.json').read_bytes();prior=json.loads((a.profile/'RESULT.json').read_bytes())
 origin_build=a.origin_build or a.build
 origin_raw=(origin_build/'BUILD.json').read_bytes();origin_meta=json.loads(origin_raw)
 assert prior['actual_BUILD_sha256']==H(origin_raw)
 if a.origin_build:
  from mean7_crop63_native_guard import parent
  assert meta['inputs']==origin_meta['inputs']
  before=(origin_build/'swap.f90').read_text(encoding='cp1252')
  after=(a.build/'swap.f90').read_text(encoding='cp1252')
  assert parent(after)==before
  for name,pin in origin_meta['identity']['donor_generated'].items():
   if name!='swap.f90':assert meta['identity']['donor_generated'][name]==pin,name
 exe=a.build/('day_donor.exe' if sys.platform=='win32' else 'day_donor')
 assert H(exe.read_bytes())==meta['executable_sha256']['donor']
 witness=(a.probe/'day-2/original/native-crop-root-temperature-witness.bin').read_bytes()
 wrt,lai=struct.unpack('<2d',witness[-16:]);assert wrt>0 and lai>0
 checkpoint=a.profile/'trajectory/accepted-column-1-day-2.zip';original=checkpoint.read_bytes()
 with zipfile.ZipFile(io.BytesIO(original)) as z:initial_end=z.read('result.end')
 slots,slot_identity=actual_wofost_slots(initial_end,a.build,meta['identity'],wrt,lai)
 q=dict(status='RUNNING_ACTUAL_CROP_BOUNDARY66_COHERENT_NATIVE_CONTROLS',actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),
        actual_model_producer=prior['actual_source'],actual_BUILD_sha256=H(br),actual_consumer_executable_sha256=H(exe.read_bytes()),
        original_primary_BUILD_sha256=H(origin_raw),explicit_old_native_readonly_guard_adoption=bool(a.origin_build),
        physical_model_days=0,compiler_executions=0,controls=[],actual_native_field_identity=slot_identity,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
 save()
 try:
  for role,value in [('genuine-before',None),('NaN-WOFOST-WRT',wrt),('NaN-WOFOST-LAI',lai),('genuine-after',None)]:
   root=a.output/role;root.mkdir()
   with zipfile.ZipFile(io.BytesIO(original)) as z:files={n:z.read(n) for n in z.namelist()}
   manifest=json.loads(files['checkpoint.json']);end=files['result.end']
   if value is not None:
    needle=struct.pack('<d',value);at=slots['WRT' if role=='NaN-WOFOST-WRT' else 'LAI'];assert end[at:at+8]==needle
    end=end[:at]+struct.pack('<d',math.nan)+end[at+8:];files['result.end']=end
    manifest['files']['result.end']=H(end);files['checkpoint.json']=json.dumps(manifest,indent=2).encode()+b'\n'
   attack=root/'actual-consumer-envelope.zip'
   with zipfile.ZipFile(attack,'x',zipfile.ZIP_DEFLATED) as z:
    for name,raw in files.items():z.writestr(name,raw)
   origin=root/'origin';receipt=m.h.verify_checkpoint(attack,2,origin_meta['binding'],origin)
   worker=root/'original';m.h.prepare_column(case,worker,m.h.ColumnStart('original',2,origin,receipt),True,True,project)
   proc=subprocess.run([exe,'./swap.swp'],cwd=worker,input=b'0 0\n',capture_output=True,timeout=60)
   (root/'consumer.stdout').write_bytes(proc.stdout);(root/'consumer.stderr').write_bytes(proc.stderr)
   ready=b'HYBRID_READY' in proc.stdout;assert b'HYBRID_DAY_RETURN' not in proc.stdout
   if role.startswith('genuine'):assert ready and proc.returncode==100
   else:assert not ready and proc.returncode!=0 and b'Nonfinite mean7 crop63 WOFOST state' in proc.stderr
   q['controls'].append(dict(role=role,READY=ready,returncode=proc.returncode,
                            observed_role='GENUINE_READY_ZERO_DAY' if role.startswith('genuine') else 'GAP_NONFINITE_CROP_STATE_REACHED_READY' if ready else 'NONFINITE_CROP_STATE_REFUSED_BEFORE_READY',
                            actual_envelope_sha256=H(attack.read_bytes()),original_end_sha256=H(files['result.end']) if role.startswith('genuine') else manifest['files']['result.end'],
                            coherent_file_hashes_verified=True,original_binding_and_receipt_unchanged=True,
                            stdout_sha256=H(proc.stdout),stderr_sha256=H(proc.stderr)))
   assert checkpoint.read_bytes()==original and (a.build/'BUILD.json').read_bytes()==br;save()
  q['status']='ACTUAL_CROP_BOUNDARY66_NONFINITE_CROP_NATIVE_REFUSALS_PASS_ZERO_MODEL_DAYS' if all(not v['READY'] for v in q['controls'] if not v['role'].startswith('genuine')) else 'CONCRETE_GAP_CROP_BOUNDARY66_NONFINITE_RESTORED_CROP_STATE_CAN_REACH_READY_NOT_QUALIFIED'
 except Exception as error:q.update(status='FAILED_CROP_BOUNDARY66_NATIVE_CONTROL_OBSERVER',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'])


if __name__=='__main__':main()
