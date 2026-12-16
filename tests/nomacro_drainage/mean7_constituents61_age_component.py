"""Fresh real provider/default/compensated AGE A with an independent real128 observer."""
from pathlib import Path
import argparse,hashlib,json,math,shutil,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water')]
import mean7_constituents61_age_numeric as owner
H=lambda b:hashlib.sha256(b).hexdigest()
ORIGINAL_DRIVER='a15255fa2b'


def observations(raw):
 result=[]
 for line in raw.decode().splitlines():
  f=line.split()
  if f and f[0]=='ACTUAL_REAL_AGE_ACCUMULATION':
   assert len(f)==9;v=list(map(float,f[3:]));assert all(map(math.isfinite,v))
   result.append(dict(mode=int(f[1]),microsteps=int(f[2]),actual_stock=v[0],binary64_production=v[1],stock_minus_production=v[2],unchanged_scaled_tolerance=v[3],stock_minus_real128_receipt_sum=v[4],real128_receipt_minus_independent_source=v[5],within_existing_policy=abs(v[2])<=v[3]))
 return result


def main():
 p=argparse.ArgumentParser()
 for key in ('build','output'):p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--optimization',choices=('O0','O2'),required=True);a=p.parse_args()
 g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 assert a.build.is_dir() and not list(a.build.iterdir());a.output.mkdir()
 compiler=Path(shutil.which('gfortran'));flags=['-'+a.optimization,'-fcheck=all','-ffree-line-length-none','-ffp-contract=off','-march=x86-64','-mtune=generic']
 original=(R/'src/process/mod_b111_age_tracer_substep.f90').read_bytes().replace(b'\r\n',b'\n');assert H(original)==owner.PARENT
 corrected=owner.source(original);assert owner.parent(corrected)==original.decode()
 olddriver=g('cat-file','blob',ORIGINAL_DRIVER+':tests/nomacro_drainage/mean7_constituents61_age_accumulation_driver.f90')
 newdriver=(R/'tests/nomacro_drainage/mean7_constituents61_age_accumulation_driver.f90').read_bytes()
 q=dict(status='RUNNING_FRESH_REAL_AGE_COMPONENT_A',actual_source=head,optimization=a.optimization,compiler_sha256=H(compiler.read_bytes()),flags=flags,original_provider_LF_sha256=H(original),actual_compensated_provider_LF_sha256=H(corrected.encode()),whole_original_provider_inverse_exact=True,actual_original_driver_ref=g('rev-parse',ORIGINAL_DRIVER).decode().strip(),actual_original_driver_sha256=H(olddriver),actual_current_driver_sha256=H(newdriver),commands=[],contexts=[],physical_model_days=0,historical_field_calibration=False,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_bytes(json.dumps(q,indent=2).encode()+b'\n');save()
 def run(cmd,cwd,role):
  started=time.perf_counter();v=subprocess.run(list(map(str,cmd)),cwd=cwd,capture_output=True,timeout=120)
  (a.output/(role+'.stdout')).write_bytes(v.stdout);(a.output/(role+'.stderr')).write_bytes(v.stderr)
  q['commands'].append(dict(role=role,command=list(map(str,cmd)),cwd=str(cwd),returncode=v.returncode,seconds=time.perf_counter()-started,stdout_sha256=H(v.stdout),stderr_sha256=H(v.stderr)));save();v.check_returncode();return v
 try:
  results={}
  for name,provider,driver in [('original',original,olddriver),('compensated',corrected.encode(),newdriver)]:
   root=a.build/name;root.mkdir();files={'mod_solute_compartment_state.f90':(R/'src/process/mod_solute_compartment_state.f90').read_bytes(),'mod_b111_age_tracer_substep.f90':provider,'driver.f90':driver}
   for filename,raw in files.items():(root/filename).write_bytes(raw);run([compiler,*flags,'-c',filename],root,name+'-'+Path(filename).stem+'-compile')
   exe=root/('age-component.exe' if sys.platform=='win32' else 'age-component')
   run([compiler,*flags,'-o',exe,*[root/(Path(n).stem+'.o') for n in files]],root,name+'-link')
   v=run([exe],root,name+'-execute');assert b'REAL_AGE_ACCUMULATION_OBSERVER_COMPLETED_NO_DYNAMIC_SWAP_MODEL_PERIOD' in v.stdout
   values=observations(v.stdout);assert len(values)==(8 if name=='original' else 12)
   if name=='compensated':assert b'THREE_REAL_OPTIONAL_CARRY_REFUSALS_WITHOUT_ACCEPTED_STATE_ADVANCE_PASS' in v.stdout
   results[name]=values;q['contexts'].append(dict(name=name,sources={n:H(b) for n,b in files.items()},actual_executable_sha256=H(exe.read_bytes()),observations=values));save()
  assert results['compensated'][:8]==results['original']
  assert any(not v['within_existing_policy'] for v in results['original'])
  assert all(v['within_existing_policy'] for v in results['compensated'][8:])
  root=a.build/'compensated';control=(R/'tests/nomacro_drainage/mean7_constituents61_age_carry_refusal_driver.f90').read_bytes();(root/'carry-controls.f90').write_bytes(control)
  run([compiler,*flags,'-c','carry-controls.f90'],root,'carry-controls-compile');exe=root/('carry-controls.exe' if sys.platform=='win32' else 'carry-controls')
  run([compiler,*flags,'-o',exe,root/'carry-controls.o',root/'mod_solute_compartment_state.o',root/'mod_b111_age_tracer_substep.o'],root,'carry-controls-link')
  v=run([exe],root,'carry-controls-execute')
  for marker in ('REAL_CARRY_SHAPE_REFUSAL_PASS','REAL_NONFINITE_CARRY_REFUSAL_PASS','REAL_NEGATIVE_TRIAL_STATE_AND_CARRY_UNCHANGED_PASS','REAL_GENUINE_CARRY_CONTROL_PASS_NO_DYNAMIC_MODEL_PERIOD'):assert marker.encode() in v.stdout
  q.update(status='REAL_MEAN7_AGE_COMPENSATED_PROVIDER_DEFAULT_SOURCE_EXACT_AND_FAILURE_CONTROLS_PASS',original_default_outputs_bit_exact=True,compensated_accumulation_within_unchanged_policy=True,carry_control_driver_sha256=H(control),compiled_carry_refusals=3,genuine_after_refusal_controls=1)
 except Exception as error:q.update(status='FAILED_REAL_AGE_COMPONENT_A_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 assert g('rev-parse','HEAD').decode().strip()==head and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 print(q['status'],a.optimization,flush=True)


if __name__=='__main__':main()
