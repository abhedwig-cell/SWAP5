"""Current same-source private temperature boundary: genuine and owning-state counterfactual."""
from pathlib import Path
import argparse,hashlib,json,math,struct,subprocess,sys,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from explicit_bottom9_runtime import m
from coefficient55_checkpoint_science import native_records
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for n in ('inputs','reference-work','build','profile','probe','probe-build','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not a.output.exists();a.output.mkdir();project=m.e.load(a.inputs,original_output=True);meta,case=m.validate_bundle(a.build,a.reference_work,project);br=(a.build/'BUILD.json').read_bytes();prior=json.loads((a.profile/'RESULT.json').read_bytes());witness=json.loads((a.probe/'RESULT.json').read_bytes());assert prior['actual_BUILD_sha256']==witness['actual_BUILD_sha256']==H(br)
 assert prior['actual_source']==witness['actual_model_producer'];assert not subprocess.check_output(['git','diff','--name-only',prior['actual_source'],head,'--','app','src','tools','reference'],cwd=R);exe=a.probe_build/('readonly-theta.exe' if sys.platform=='win32' else 'readonly-theta');assert H(exe.read_bytes())==witness['probe_executable_sha256'];expected=(a.probe/'day-2/original/native-theta-dz-temperature-witness.bin').read_bytes();switch=m.e.switches((a.inputs/'swap.swp').read_text(encoding='cp1252'));numerical=switch['SWCALT']==2;checkpoint=a.profile/'trajectory/accepted-column-1-day-2.zip';checkpoint_body=checkpoint.read_bytes()
 q=dict(status='RUNNING_CURRENT_THERMAL_NATIVE_GENUINE_AND_TEMPERATURE_CONTROL',actual_observer=head,actual_model_producer=prior['actual_source'],actual_BUILD_sha256=H(br),actual_probe_executable_sha256=H(exe.read_bytes()),temperature_route='numerical' if numerical else 'analytical',physical_model_days=0,compiler_executions=0,controls=[],canonical_admission=False);save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 try:
  for role in ('genuine','NaN-first-TSOIL'):
   root=a.output/role;root.mkdir();origin=root/'origin';receipt=m.h.verify_checkpoint(checkpoint,2,meta['binding'],origin);worker=root/'original';m.h.prepare_column(case,worker,m.h.ColumnStart('original',2,origin,receipt),True,True,project);path=worker/'restart.end';before=path.read_bytes();records=native_records(before);at=6;evap=struct.unpack('<i',records[at])[0];at+=1+(1 if evap==1 else 2 if evap==2 else 0);assert struct.unpack('<i',records[at])[0]==0 and struct.unpack('<i',records[at+1])[0]==1;index=at+2;assert records[index]==expected[4+16*34:];offset=sum(8+len(v) for v in records[:index])+4
   if role!='genuine':path.write_bytes(before[:offset]+struct.pack('<d',math.nan)+before[offset+8:])
   p=subprocess.run([exe,'./swap.swp'],cwd=worker,input=b'0 0\n',capture_output=True,timeout=60);(root/'native.stdout').write_bytes(p.stdout);(root/'native.stderr').write_bytes(p.stderr);ready=b'HYBRID_READY' in p.stdout;assert b'HYBRID_DAY_RETURN' not in p.stdout;binary=worker/'native-theta-dz-temperature-witness.bin'
   if role=='genuine' or not numerical:assert ready and p.returncode==100 and binary.read_bytes()==expected;actual='GENUINE_EXACT_NATIVE_TEMPERATURE' if role=='genuine' else 'ANALYTICAL_DERIVED_CACHE_RECOMPUTED_EXACT_FINITE_STATE'
   else:assert not ready and p.returncode!=100 and not binary.exists() and b'Nonfinite original mean7 thermal state before readiness' in p.stderr;actual='NUMERIC_NONFINITE_PERSISTED_TEMPERATURE_REFUSED_BEFORE_READY'
   q['controls'].append(dict(role=role,observed_role=actual,returncode=p.returncode,READY=ready,original_checkpoint_sha256=H(checkpoint_body),only_one_TSOIL_double_changed=role!='genuine',original_staged_native_sha256=H(before),counterfactual_staged_native_sha256=H(path.read_bytes()),stdout_sha256=H(p.stdout),stderr_sha256=H(p.stderr),physical_model_days=0));assert checkpoint.read_bytes()==checkpoint_body;save()
  q['status']='CURRENT_REAL_NATIVE_GENUINE_AND_OWNING_NUMERIC_REFUSAL_OR_ANALYTIC_DERIVED_CACHE_PASS_ZERO_MODEL_DAYS'
 except Exception as error:q.update(status='FAILED_CURRENT_NATIVE_TEMPERATURE_CONTROL_OR_OBSERVER_ACTUAL_ROLES_RETAINED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],flush=True)
if __name__=='__main__':main()
