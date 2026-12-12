"""Compile actual committed active RIA source and unchanged original component oracle."""
from pathlib import Path
import argparse,hashlib,json,os,re,shutil,subprocess,time
R=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser();p.add_argument('--optimization',choices=['O0','O2'],required=True)
for name in ['reference-work','build-root','input','output']:p.add_argument('--'+name,type=Path,required=True)
a=p.parse_args();J=a.reference_work;build=a.build_root;proof=a.output;proof.mkdir()
assert build.is_dir() and not any(build.iterdir())
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
raw=(J/'build/swap-selected/MOD_RIA.f90').read_bytes();assert SHA(raw)=='a8695bbcb45ae4967686ae4dfbb7e365e91658a190165e86487ee9e5f1ffa9b3'
import importlib.util
patch=R/'reference/swap-4.3.1/patches/NOMACRO-RIA12-ACTIVE-CONSTITUTIVE-01/source.py'
spec=importlib.util.spec_from_file_location('actual_ria12_active_constitutive',patch);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
modified=module.source(raw,'MOD_RIA.f90');driver=(R/'tests/nomacro_drainage/ria12_active_component_probe.F90').read_bytes()
manifest=json.loads(patch.with_name('manifest.json').read_bytes());entry=manifest['files']['MOD_RIA.f90'];variant=next(v for v in entry['variants'] if v['original_sha256']==SHA(raw));inverse=modified
for edit in reversed(entry['ordered_literal_edits']):
 before=edit['before'].encode('cp1252');after=edit['after'].encode('cp1252')
 if variant['ending']=='CRLF':before=before.replace(b'\n',b'\r\n');after=after.replace(b'\n',b'\r\n')
 assert inverse.count(after)==1;inverse=inverse.replace(after,before,1)
assert inverse==raw
original=J/'build/swap-selected';objects=J/'build/swap-obj';tt=J/'build/ttutil-obj'
input_path=a.input/'swap.swp'
files={'MOD_RIA.f90':modified,'original_MOD_RIA.f90':raw,'active_component.F90':driver,'swap_base.f90':(original/'swap_base.f90').read_bytes(),'actual_input.swp':input_path.read_bytes(),'MOD_MvG_functions.f90':module.source((original/'MOD_MvG_functions.f90').read_bytes(),'MOD_MvG_functions.f90'),'ria12_active_native.f90':(R/'app/hybrid_water/ria12_active_native.f90').read_bytes()}
output=(original/'swapoutput.f90').read_bytes();fragment=re.search(rb'(?mi)^    subroutine swap_error \([^\r\n]*\r?\n.*?^    end[ \t]*\r?\n',output,re.S);assert fragment
files['swap_error.f90']=fragment[0];files['original_swapoutput.f90']=output
for name,value in files.items():(build/name).write_bytes(value);(proof/name).write_bytes(value)
for path in [patch,patch.with_name('manifest.json'),Path(__file__)]:shutil.copyfile(path,proof/path.name)
providers=[objects/'variables.o',objects/'description.o',tt/'libttutil.a']
sdk_modules={folder.name+'/'+f.name:dict(bytes=f.stat().st_size,sha256=SHA(f.read_bytes())) for folder in [objects,tt] for f in folder.glob('*.mod')}
flags=['-'+a.optimization,'-ffree-line-length-none','-fallow-argument-mismatch','-finit-local-zero','-ffp-contract=off','-march=x86-64','-mtune=generic','-ffunction-sections','-fdata-sections','-fcheck=all']
includes=['-J.','-I.','-I'+str(objects),'-I'+str(tt)]
compiler=shutil.which('gfortran');assert compiler
q=dict(status='RUNNING_ACTUAL_COMMITTED_ACTIVE_RIA_COMPONENT_NOT_RUNTIME_ADMITTED',actual_observer=head.decode().strip(),optimization=a.optimization,actual_current_committed_source=True,source_or_HEAD_projected=False,component_flag_interventions_explicit=True,original_RIA_sha256=SHA(raw),draft_module_sha256=SHA(modified),source_patch_sha256=SHA(patch.read_bytes()),source_manifest_sha256=SHA(patch.with_name('manifest.json').read_bytes()),driver_sha256=SHA(driver),whole_original_module_inverse=True,actual_original_input_sha256=SHA(input_path.read_bytes()),flags=flags,actual_compiler=dict(path=compiler,sha256=SHA(Path(compiler).read_bytes())),original_PREPARED_sha256=SHA((J/'PREPARED.json').read_bytes()),actual_original_providers={str(f):dict(bytes=f.stat().st_size,sha256=SHA(f.read_bytes())) for f in providers},compiler=[],component=[],model_executions=0,model_days=0,runtime_admission=False,canonical_admission=False)
def save():(proof/'RESULT.json').write_bytes((json.dumps(q,indent=2)+'\n').encode())
def run(command,label):
 start=time.perf_counter();child=subprocess.run(command,cwd=build,capture_output=True,timeout=120)
 for suffix,value in [('stdout',child.stdout),('stderr',child.stderr)]:(proof/(label+'.'+suffix)).write_bytes(value)
 item=dict(command=command,returncode=child.returncode,seconds=time.perf_counter()-start,stdout_sha256=SHA(child.stdout),stderr_sha256=SHA(child.stderr));q['compiler' if command[0]==compiler else 'component'].append(item);save();child.check_returncode();return child.stdout
q['actual_mixed_original_SDK_module_inventory']=sdk_modules
q['original_SDK_central_archive_sha256']='0fb81e6854395c858153dd9efd33e34b5c48b79a7c9f1d964ecf909ab967271e'
q['all_original_SDK_modules_claimed_O0']=False
save()
try:
 for name in ['swap_base','MOD_RIA','MOD_MvG_functions','ria12_active_native','swap_error']:run([compiler,*flags,*includes,'-c',name+'.f90','-o',name+'.o'],'compile-'+name)
 run([compiler,*flags,*includes,'-cpp','-DACTIVE_DERIVATIVE','-c','active_component.F90','-o','active_component.o'],'compile-active-driver')
 run([compiler,*flags,'-Wl,--gc-sections','swap_base.o','MOD_RIA.o','swap_error.o','active_component.o',*map(str,providers),'-o','active_component.exe'],'link-active-component')
 active=run([str(build/'active_component.exe'),str(build/'actual_input.swp')],'actual-active-component')
 assert b'ACTIVE_RIA_DERIVATIVE_COMPONENT_PASS_NOT_RUNTIME_ADMITTED' in active
 interfaces=proof/'actual-active-compiled-module-interfaces';interfaces.mkdir()
 for path in build.glob('*.mod'):shutil.copyfile(path,interfaces/path.name)
 q['actual_active_compilation_module_interfaces']={path.name:dict(bytes=path.stat().st_size,sha256=SHA(path.read_bytes())) for path in interfaces.iterdir()}
 save()
 run([compiler,*flags,*includes,'-c','original_MOD_RIA.f90','-o','original_MOD_RIA.o'],'compile-original-module')
 run([compiler,*flags,*includes,'-cpp','-c','active_component.F90','-o','reference_component.o'],'compile-reference-driver')
 run([compiler,*flags,'-Wl,--gc-sections','swap_base.o','original_MOD_RIA.o','swap_error.o','reference_component.o',*map(str,providers),'-o','original_component.exe'],'link-original-reference')
 reference=run([str(build/'original_component.exe'),str(build/'actual_input.swp')],'actual-unchanged-original-reference')
 prefix=b'UNCHANGED_ORIGINAL_RIA_VALUE ';current=[line for line in active.splitlines() if line.startswith(prefix)];old=[line for line in reference.splitlines() if line.startswith(prefix)]
 assert len(current)==len(old)>5000
 unchanged=0;corrected=0
 from decimal import Decimal
 for actual,previous in zip(current,old):
  left=actual.decode().split();right=previous.decode().split();assert left[:7]==right[:7]
  if Decimal(left[6])<=0 or int(left[2])==0 or Decimal(right[9])==0:
   assert actual==previous;unchanged+=1
  else:
   assert Decimal(left[7])==Decimal(left[8])==Decimal(right[8]) and Decimal(left[9])==0
   assert left[10:]==right[10:];corrected+=1
 assert corrected==48 and unchanged==6960
 q.update(unchanged_original_physical_branch_rows=unchanged,declared_positive_pressure_reference_correction_rows=corrected,all_other_original_rows_exact=True,actual_input_or_model_pressure_heads_normalized=False)

 final=[line.decode() for line in active.splitlines() if line.startswith(b'ACTIVE_RIA_DERIVATIVE_COMPONENT_PASS_NOT_RUNTIME_ADMITTED')];assert len(final)==1
 q.update(actual_native_provider_compilation=True,native_provider_execution_claimed=False,status='ACTUAL_COMMITTED_SIGNED_PRESSURE_RIA_COMPONENT_AND_NATIVE_PROVIDER_COMPILATION_PASS_NOT_RUNTIME_ADMITTED',actual_original_value_rows=len(old),original_functions_equal_where_physically_consistent=True,all_four_HeatOn_VaporCond_combinations=True,actual_temperatures_C=[-15,0,20,45],actual_native_cache_unchanged_by_derivative=True,component_receipt=final[0],executables={name:dict(bytes=(build/name).stat().st_size,sha256=SHA((build/name).read_bytes())) for name in ['active_component.exe','original_component.exe']})
except Exception as error:q.update(status='FAILED_ACTUAL_ACTIVE_RIA_COMPONENT_NOT_QUALIFIED',error=repr(error));raise
finally:
 save()
 for path in build.iterdir():
  if path.is_file() and path.suffix.lower() in ['.o','.mod','.exe']:shutil.copyfile(path,proof/path.name)
assert git('rev-parse','HEAD')==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
print(q['status'],a.optimization,q.get('component_receipt'),flush=True)
