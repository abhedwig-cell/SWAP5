"""TEST instrumentation with exact inverse to original admitted E37 source."""
import argparse,hashlib,json,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
def emit(output):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 output.mkdir(exist_ok=False)
 source=ROOT/'app/soil_energy40/runtime.f90';old=source.read_bytes().replace(b'\r\n',b'\n').decode();helpers=(ROOT/'tests/nomacro_energy41/test_helpers.f90').read_text()
 decl=' logical,save::test_armed41=.false.\n integer,save::test_serial41=0,test_parent_unit41=0,test_role_unit41=0\n'
 pub=' public::test_arm41,test_snapshot41\n'
 call='  call trial_atmosphere_phase_soil39(r,properties,working_phase%water,f,contact40(dt),trial)\n'
 branch="  if(test_armed41)then\n   test_armed41=.false.\n   call trial_atmosphere_phase_soil39(r,properties,working_phase%water,f,1000d0,trial,test_observe41)\n   call test_result41(trial)\n  else\n"+call+'  endif\n'
 edits=[('use iso_fortran_env,only:real64,real128','use iso_fortran_env,only:real64,real128,int64'),(' private\n',' private\n'+pub),(' contains\n',decl+' contains\n'),(call,branch),('end module\n',helpers+'end module\n')]
 new=old
 for before,after in edits:
  assert new.count(before)==1,(before,new.count(before));new=new.replace(before,after,1)
 inverse=new
 for before,after in reversed(edits):assert inverse.count(after)==1;inverse=inverse.replace(after,before,1)
 assert inverse==old
 (output/'runtime-test41.f90').write_bytes(new.encode())
 proof=dict(actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),original_path='app/soil_energy40/runtime.f90',original_sha256=H(old.encode()),instrumented_sha256=H(new.encode()),exact_textual_inverse=True,edits=[dict(original=a,instrumented=b) for a,b in edits],production_source_unchanged=True,explicit_TEST_binary_not_original_release=True,compiler_executions=0,model_executions=0)
 (output/'INSTRUMENTATION_INVERSE.json').write_text(json.dumps(proof,indent=2)+'\n');return proof
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();emit(a.output)
