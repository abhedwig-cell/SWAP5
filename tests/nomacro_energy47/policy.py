"""Compile tiny current optional-ABI validation; no numerical model calls."""
import hashlib,json,pathlib,shutil,subprocess,sys
from tests.nomacro_energy47.source import check,git
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def run(owner,output,opt):
 scope=check();bm=json.loads((owner/'BUILD.json').read_bytes());pin=H(pathlib.Path(shutil.which('gfortran')).read_bytes());assert pin==bm['compiler_sha256'] and bm['owner_optimization']==opt
 assert git('cat-file','blob',bm['actual_source']+':src/process/mod_bare_atmosphere_soil45.f90')==git('cat-file','blob','HEAD:src/process/mod_bare_atmosphere_soil45.f90');output.mkdir(exist_ok=False);objects=[]
 for n in [str(i)+'.o' for i in range(6)]:
  assert H((owner/n).read_bytes())==bm['objects'][n];objects.append(owner/n)
 flags=bm['flags'];compiler=shutil.which('gfortran');exe=output/('policy47.exe' if sys.platform=='win32' else 'policy47');calls=[]
 for label,cmd in [('compile',[compiler,*flags,'-I'+str(owner),'-J'+str(output),'-c',ROOT/'tests/nomacro_energy47/policy.f90','-o',output/'policy47.o']),('link',[compiler,*flags,*objects,output/'policy47.o','-o',exe])]:
  q=subprocess.run(list(map(str,cmd)),capture_output=True,timeout=60);(output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);calls.append(dict(argv=list(map(str,cmd)),returncode=q.returncode));(output/'INVOCATIONS.json').write_text(json.dumps(calls,indent=2)+'\n');assert q.returncode==0,q.stderr
 q=subprocess.run([str(exe)],cwd=output,capture_output=True,timeout=30);(output/'STDOUT.txt').write_bytes(q.stdout);(output/'STDERR.txt').write_bytes(q.stderr);assert q.returncode==0 and q.stdout.split()==[b'POLICY47_ZERO_PARENT_TYPED_REFUSALS',b'4'] and not q.stderr
 result=dict(status='FOUR_INVALID_OPTICAL_POLICY_VALUES_TYPED_INPUT_REFUSAL_NO_PARTIAL_OUTPUT_ZERO_NUMERICAL_PARENTS',actual_source=scope['actual_source'],actual_E45_compilation_source=bm['actual_source'],compiler_sha256=pin,optimization=opt,actual_driver_sha256=H((ROOT/'tests/nomacro_energy47/policy.f90').read_bytes()),actual_executable_sha256=H(exe.read_bytes()),stdout_sha256=H(q.stdout),compiler_executions=2,model_executions=0,numerical_parents=0,invalid_policy_values=['zero','negative','looser-than-existing-default','quiet-NaN'],invocations=calls);(output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(result);return result
