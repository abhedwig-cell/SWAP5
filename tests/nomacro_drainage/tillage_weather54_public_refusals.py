"""Whole public recovery rejects same-binding native forgeries before any model process."""
from pathlib import Path
import hashlib,io,json,struct,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_scheduled_subsurface')]
from explicit_bottom9_runtime import m
from daily_coupling import CoupledDailyColumn
from active_tillage43 import SATURATED_POLICY as POLICY
from active_tillage43_host_science import crc64
SHA=lambda b:hashlib.sha256(b).hexdigest()

def controls(inputs,build,reference,origin,out,adopt_native=False,origin_day=1,water_polish_policy='strict-water-always-polish-v1'):
 out.mkdir();project=m.e.load(inputs,original_output=True,time_step_policy='configured-dtmax-physical-growth-v2',tillage_reference=POLICY,water_polish_policy=water_polish_policy);original_zip=origin.read_bytes();observed=[];attempts=[]
 with zipfile.ZipFile(io.BytesIO(original_zip)) as z:files={n:z.read(n) for n in z.namelist()}
 raw=files['macro.bin'];manifest=json.loads(files['checkpoint.json']);footer=len(raw)-struct.unpack_from('<q',raw,len(raw)-8)[0]
 variants=[]
 for name,value in [('forcing-memory',1.0),('stale-clock',1.0)]:
  b=bytearray(raw);pos=144 if name=='forcing-memory' else 136;old=struct.unpack_from('<d',b,footer+pos)[0];struct.pack_into('<d',b,footer+pos,old+value);struct.pack_into('<d',b,len(b)-(24 if name=='forcing-memory' else 32),old+value);struct.pack_into('<Q',b,len(b)-16,crc64(b[footer:-16]));variants.append((name,bytes(b)))
 variants.append(('truncated-native',raw[:-1]))
 root_at=footer-108;assert root_at>=48 and raw[:8]==m.e.auxiliary_magic(project)
 clock=struct.unpack_from('<d',raw,root_at+64)[0]
 edits=[('root-domain-version',[(root_at,'i',52),(root_at+32,'i',52)]),
  ('root-domain-nodes',[(root_at+4,'i',project.nodes+1),(root_at+36,'i',project.nodes+1)]),
  ('root-stale-clock',[(root_at+64,'d',clock+1)]),
  ('root-negative-wet',[(root_at+72,'d',-.25),(root_at+88,'d',-.25)]),
  ('root-above-one-dry',[(root_at+80,'d',1.25),(root_at+96,'d',1.25)]),
  ('root-nonfinite',[(root_at+72,'d',float('nan')),(root_at+88,'d',float('nan'))]),
  ('root-witness-copy',[(root_at+88,'d',0.0 if struct.unpack_from('<d',raw,root_at+72)[0]!=0.0 else 1.0)]),('root-size',[(root_at+104,'i',107)])]
 from tillage_weather54_context_mutants import mutations
 edits.extend(mutations(raw,root_at))
 for name,changes in edits:
  value=bytearray(raw)
  for pos,kind,field in changes:struct.pack_into('<'+kind,value,pos,field)
  variants.append((name,bytes(value)))
 original_popen=subprocess.Popen;original_prepare=CoupledDailyColumn.prepare;prepare_attempts=[]
 def no_trial(*args,**kwargs):
  prepare_attempts.append(True);raise AssertionError('Trial prepare before native receipt refusal')
 def no_model(command,*args,**kwargs):
  if Path(str(command[0])).stem in ('day_donor','day_kernel'):
   attempts.append(list(map(str,command)));raise AssertionError('Model launch before native receipt refusal')
  return original_popen(command,*args,**kwargs)
 subprocess.Popen=no_model;CoupledDailyColumn.prepare=no_trial
 try:
  genuine=CoupledDailyColumn(build,reference,out/'genuine-initial-reader',project,'tillage48-original-output',origin=origin,day=origin_day,adopt_native=adopt_native)
  assert genuine.day==origin_day and genuine.checkpoint.read_bytes()==original_zip
 finally:subprocess.Popen=original_popen;CoupledDailyColumn.prepare=original_prepare
 for name,value in variants:
  target=out/(name+'.zip');parts=dict(files);q=json.loads(files['checkpoint.json']);q['files']['macro.bin']=SHA(value);parts['macro.bin']=value;parts['checkpoint.json']=(json.dumps(q,indent=2)+'\n').encode()
  with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED) as z:
   for key,b in parts.items():z.writestr(key,b)
  subprocess.Popen=no_model;CoupledDailyColumn.prepare=no_trial
  try:
   c=CoupledDailyColumn(build,reference,out/name,project,'tillage48-original-output',origin=target,day=origin_day,adopt_native=adopt_native);c.prepare()
  except ValueError as error:observed.append(dict(role=name,error=str(error),forged_zip_sha256=SHA(target.read_bytes()),mutant_native_sha256=SHA(value)))
  else:raise AssertionError('Forged whole public origin accepted')
  finally:subprocess.Popen=original_popen;CoupledDailyColumn.prepare=original_prepare
 assert not attempts and not prepare_attempts and origin.read_bytes()==original_zip
 result=dict(status='WHOLE_WEATHER_BOUNDARY54_PUBLIC_RECOVERY_REFUSES_TYPED_ROOT_AND_TILLAGE_FORGERIES_BEFORE_MODEL_LAUNCH',controls=observed,genuine_initial_reader_accepted=True,adopt_native=adopt_native,actual_origin_sha256=SHA(original_zip),actual_BUILD_sha256=SHA((build/'BUILD.json').read_bytes()),actual_input_inventory=dict(m.e.inventory(inputs)),actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),model_process_attempts=attempts,model_prepare_attempts=prepare_attempts,native_constructor_refusals_before_prepare=True,water_polish_policy=water_polish_policy,physical_model_days=0,original_accepted_stream_unchanged=True)
 (out/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');return result
