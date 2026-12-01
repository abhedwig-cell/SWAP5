"""Compile actual active mean provider/caller; retain original controls and refusals."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,json,re,shutil,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
import ria12_active_mean_limits as limits
import user_prepare
from daily_host import NO_MACRO_FP_FLAGS
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for name in ['reference-work','build-root','output']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args()
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 assert a.build_root.is_dir() and not any(a.build_root.iterdir());a.output.mkdir()
 provider=user_prepare.validate(a.reference_work);original=a.reference_work/'build/swap-selected';objects=a.reference_work/'build/swap-obj';tt=a.reference_work/'build/ttutil-obj'
 q=dict(status='RUNNING_ACTUAL_COMMITTED_ACTIVE_RIA_MEAN_LIMIT_COMPONENT',actual_source=head,optimization=a.optimization,actual_production_helper_sha256=sha(Path(limits.__file__)),actual_controller_sha256=sha(Path(__file__)),actual_original_PREPARED_sha256=sha(a.reference_work/'PREPARED.json'),actual_toolchain=user_prepare.toolchain(),compiler=[],native=[],model_executions=0,model_days=0,runtime_admission=False,canonical_admission=False)
 def save():(a.output/'RESULT.json').write_bytes((json.dumps(q,indent=2)+'\n').encode())
 def run(cmd,label,native=False):
  started=time.perf_counter();v=subprocess.run(list(map(str,cmd)),cwd=a.build_root,capture_output=True,timeout=60)
  for suffix,raw in [('stdout',v.stdout),('stderr',v.stderr)]:(a.output/(label+'.'+suffix)).write_bytes(raw)
  q['native' if native else 'compiler'].append(dict(command=list(map(str,cmd)),returncode=v.returncode,seconds=time.perf_counter()-started,stdout_sha256=hashlib.sha256(v.stdout).hexdigest(),stderr_sha256=hashlib.sha256(v.stderr).hexdigest()));save()
  if not native:v.check_returncode()
  return v
 def symbols(paths,flag):
  raw=subprocess.check_output(['nm','-g',flag,'--format=posix',*map(str,paths)],cwd=a.build_root,timeout=60).decode();result={};current=None
  for line in raw.splitlines():
   if line.endswith(':'):current=Path(line[:-1]);result[current]=set()
   elif current is not None and line.strip():result[current].add(line.split()[0])
  assert set(result)==set(paths);return result
 save()
 try:
  with ExitStack() as stack:
   control=Archive(GitArchiveSource(R,head),'HYDRAULIC24_ORIGINAL_ZERO_K_MEAN_RAW_V1',stack);assert control.record['sha256']=='ad1e0fe90953b11e87c83e08586a33d8590067a681a429ea21f8645e8612e8bd'
   data=control.get('controllers-and-observations/hydraulic24-actual-active-K-values-v1.txt');(a.build_root/'actual-K-values.txt').write_bytes(data);(a.output/'actual-K-values.txt').write_bytes(data)
   retained_windows=control.get('actual-components/'+a.optimization+'/model1.stdout');(a.output/'retained-Windows-original-positive-controls.stdout').write_bytes(retained_windows)
   raw=(original/'headcalc.f90').read_bytes();match=re.search(rb'(?mi)^      function dkmean\([^\r\n]*\r?\n.*?^      end function dkmean[^\r\n]*\r?\n',raw,re.S)
   body=control.get('controllers-and-observations/hydraulic24-original-dkmean-exact-body-v1.f90');assert match and match[0]==body
  functions=(original/'functions.f90').read_bytes();actual=limits.render_functions(functions)
  ending=b'\r\n' if b'\r\n' in functions else b'\n';assert actual.replace(limits.VALUE_GUARD.encode().replace(b'\n',ending),b'',1)==functions
  template=Path(__file__).with_name('ria12_active_mean_limits_probe.f90');raw=template.read_bytes().replace(b'\r\n',b'\n');marker=b'! INSERT_EXACT_PRODUCTION_MEAN_PROCEDURES\n';assert raw.count(marker)==1
  driver=raw.replace(marker,limits.CHAIN.encode()+body,1)
  original_driver=raw.replace(marker,body,1)
  original_driver=original_driver.replace(b'ria12_mean_chain(1d0,method,k1,k2,z1,z2)',b'dkmean(method,k1,k2,z1,z2)')
  for prefactor in [b'0d0',b'1d0']:
   original_driver=original_driver.replace(b'ria12_mean_chain('+prefactor+b',method,k1,k2,1d0,2d0)',b'dkmean(method,k1,k2,1d0,2d0)')
  assert b'ria12_mean_chain' not in original_driver
  (a.build_root/'mean_limits_probe.f90').write_bytes(driver);(a.build_root/'original_mean_probe.f90').write_bytes(original_driver);(a.build_root/'functions.f90').write_bytes(actual)
  for name,value in [('original_functions.f90',functions),('original_internal_dkmean.f90',body),('functions.f90',actual),('mean_limits_probe.f90',driver),('ria12_active_mean_limits.py',Path(limits.__file__).read_bytes()),('ria12_active_mean_limits_component.py',Path(__file__).read_bytes()),('ria12_active_mean_limits_probe.f90',template.read_bytes())]:(a.output/name).write_bytes(value)
  (a.output/'original_mean_probe.f90').write_bytes(original_driver)
  q.update(actual_template_sha256=sha(template),original_internal_dkmean_body_sha256=hashlib.sha256(body).hexdigest(),original_internal_dkmean_body_byte_exact=True,original_functions_sha256=hashlib.sha256(functions).hexdigest(),actual_functions_sha256=hashlib.sha256(actual).hexdigest(),actual_generated_driver_sha256=hashlib.sha256(driver).hexdigest(),actual_original_driver_sha256=hashlib.sha256(original_driver).hexdigest(),complete_function_value_inverse=True,actual_mixed_original_provider=True,original_oracle_is_current_platform_SDK_not_Windows_ABI=True)
  flags=['gfortran','-'+a.optimization,'-ffree-line-length-none','-fcheck=all','-fimplicit-none','-finit-local-zero','-ffpe-trap=invalid,zero,overflow',*NO_MACRO_FP_FLAGS,'-I'+str(a.build_root),'-I'+str(objects),'-I'+str(tt),'-J'+str(a.build_root)]
  fobj=a.build_root/'functions.o';dobj=a.build_root/'driver.o';original_obj=a.build_root/'original_driver.o';run([*flags,'-c','functions.f90','-o',fobj],'compile-actual-functions');run([*flags,'-c','mean_limits_probe.f90','-o',dobj],'compile-actual-caller');run([*flags,'-c','original_mean_probe.f90','-o',original_obj],'compile-original-caller')
  files=sorted(v for v in objects.glob('*.o') if v.name!='swap_main.o');defined=symbols(files,'--defined-only');undefined=symbols(files,'--undefined-only');lookup={}
  for f,values in defined.items():
   for value in values:lookup.setdefault(value,f)
  selected={lookup[s] for values in symbols([dobj,fobj],'--undefined-only').values() for s in values if s in lookup}
  while True:
   before=set(selected)
   for f in before:selected.update(lookup[s] for s in undefined[f] if s in lookup)
   if before==selected:break
  q['original_object_closure']=[dict(name=f.name,sha256=sha(f)) for f in sorted(selected)]
  linked=[fobj if f.name=='functions.o' else f for f in sorted(selected)]
  if fobj not in linked:linked.append(fobj)
  exe=a.build_root/('active_mean_limits'+('.exe' if sys.platform=='win32' else ''));run([*flags,dobj,*linked,tt/'libttutil.a','-o',exe],'link-actual-caller')
  original_exe=a.build_root/('original_mean_interfaces'+('.exe' if sys.platform=='win32' else ''));run([*flags,original_obj,*sorted(selected),tt/'libttutil.a','-o',original_exe],'link-original-platform-caller')
  original_positive=run([original_exe,1,a.build_root/'actual-K-values.txt'],'actual-original-platform-positive-values',True);assert original_positive.returncode==0 and not original_positive.stderr
  baseline=original_positive.stdout
  if sys.platform=='win32':assert baseline==retained_windows
  for scenario in range(2,7):
   v=run([original_exe,scenario,a.build_root/'actual-K-values.txt'],'actual-original-platform-zero-K-'+str(scenario),True);assert v.returncode!=0 and v.stderr
  positive=run([exe,1,a.build_root/'actual-K-values.txt'],'actual-positive-original-values',True);assert positive.returncode==0 and not positive.stderr and positive.stdout==baseline
  for scenario in range(2,7):
   v=run([exe,scenario,a.build_root/'actual-K-values.txt'],'actual-zero-K-'+str(scenario),True);assert v.returncode==0 and not v.stderr
   values=[float(line.split()[-1]) for line in v.stdout.decode().splitlines() if line.startswith(('ACTIVE_RIA_ZERO_K_MEAN_VALUE','ACTIVE_RIA_ZERO_K_DERIVATIVE_VALUE'))];assert values==[0.0,0.0]
  refusal=run([exe,7,a.build_root/'actual-K-values.txt'],'actual-undefined-geometric-bare-tangent',True);assert refusal.returncode!=0 and refusal.stderr and b'ACTIVE_RIA_ZERO_K_MEAN_QUERY' in refusal.stdout
  (a.output/exe.name).write_bytes(exe.read_bytes());(a.output/original_exe.name).write_bytes(original_exe.read_bytes());q.update(status='ACTUAL_COMMITTED_ACTIVE_RIA_ZERO_MEAN_LIMITS_COMPONENT_PASS_NOT_RUNTIME_ADMITTED',original_positive_operator_rows_exact=48,original_platform_zero_K_interface_refusals=5,actual_dry_mean_value_and_composite_head_derivative_cases=5,undefined_bare_geometric_tangent_refusals=1,actual_executable_sha256=sha(exe),actual_original_oracle_executable_sha256=sha(original_exe),new_physical_state=False,native_codec_changed=False,original_K_or_pressure_floored=False)
 except Exception as error:q.update(status='FAILED_ACTUAL_ACTIVE_RIA_MEAN_LIMIT_COMPONENT_NOT_QUALIFIED',error=repr(error));raise
 finally:save()
 assert git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 print(q['status'],a.optimization,len(selected),flush=True)
if __name__=='__main__':main()
