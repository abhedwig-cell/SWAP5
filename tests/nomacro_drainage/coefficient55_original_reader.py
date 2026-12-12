"""Original mixed-SDK initialization controls and derived software-only table input.

No production activation, dynamic model task, historical table or calibration claim.
"""
from pathlib import Path
import argparse,hashlib,json,os,re,shutil,subprocess,time
R=Path(__file__).resolve().parents[2]
H=lambda raw:hashlib.sha256(raw).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('--provider',type=Path,required=True);p.add_argument('--build-O0',type=Path,required=True);p.add_argument('--build-O2',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 prepraw=(a.provider/'PREPARED.json').read_bytes();assert H(prepraw)=='a2f529bc5d69c9e15bdda4c7aeb643a48685b50e10c2c1fce9eb639faf8a2da5';prep=json.loads(prepraw)
 for name,digest in prep['provider_files'].items():assert H((a.provider/name).read_bytes())==digest
 compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())==prep['toolchain']['gfortran']['sha256']
 a.output.mkdir();q=dict(status='RUNNING_ORIGINAL_INITIALIZATION_ONLY',actual_source=head,provider_prepared_sha256=H(prepraw),driver_optimizations=['O0','O2'],provider_role='ORIGINAL_ACCEPTED_MIXED_SDK_NOT_ALL_O0_OR_ALL_O2',historical_external_fixture=False,controlled_software_input=True,original_dynamic_model_calls=0,model_days=0,commands=[],contexts=[])
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
 def run(cmd,cwd,role):
  start=time.perf_counter();v=subprocess.run(list(map(str,cmd)),cwd=cwd,capture_output=True,timeout=90)
  base='command-'+str(len(q['commands']));(a.output/(base+'.stdout')).write_bytes(v.stdout);(a.output/(base+'.stderr')).write_bytes(v.stderr)
  q['commands'].append(dict(command=list(map(str,cmd)),cwd=str(cwd),role=role,returncode=v.returncode,seconds=time.perf_counter()-start,stdout=base+'.stdout',stderr=base+'.stderr',stdout_sha256=H(v.stdout),stderr_sha256=H(v.stderr)));save();return v
 source=R/'tests/nomacro_drainage/coefficient55_original_sampler.f90'
 inputs={name:(a.provider/'distribution/SWAP_4.3.1/cases/2.grassgrowth'/name).read_bytes() for name in prep['inputs']['HYBRID_GRASSGROWTH_WATER']}
 assert all(H(raw)==prep['inputs']['HYBRID_GRASSGROWTH_WATER'][name] for name,raw in inputs.items())
 for name,raw in inputs.items():assert raw.replace(b'\r\n',b'\n')==(R/'reference/swap-4.3.1/projects/2.grassgrowth'/name).read_bytes().replace(b'\r\n',b'\n')
 save()
 for opt in ['O0','O2']:
  build=getattr(a,'build_'+opt);assert build.is_dir() and not list(build.iterdir())
  (build/'driver.f90').write_bytes(source.read_bytes());flags=['-'+opt,'-fcheck=all','-ffree-line-length-none','-ffp-contract=off','-march=x86-64','-mtune=generic','-I'+str(a.provider/'build/swap-obj'),'-I'+str(a.provider/'build/ttutil-obj')]
  run([compiler,*flags,'-c','driver.f90','-o','driver.o'],build,'compile_original_interface_driver').check_returncode()
  objects=[v for v in sorted((a.provider/'build/swap-obj').glob('*.o')) if v.name!='swap_main.o'];exe=build/'coefficient55.exe'
  run([compiler,'-fcheck=all','-fopenmp','-o',exe,build/'driver.o',*objects,a.provider/'build/ttutil-obj/libttutil.a'],build,'link_original_mixed_SDK').check_returncode()
  meta=dict(actual_source=head,driver_optimization=opt,original_provider_prepared_sha256=H(prepraw),provider_role=q['provider_role'],compiler_sha256=H(compiler.read_bytes()),driver_source_sha256=H(source.read_bytes()),executable_sha256=H(exe.read_bytes()),linked_objects={str(v):H(v.read_bytes()) for v in objects},library_sha256=H((a.provider/'build/ttutil-obj/libttutil.a').read_bytes()))
  (build/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf8')
  for role in ['retained_scalar_control','derived_external_coefficients']:
   work=a.output/(opt+'-'+role);work.mkdir()
   for name,raw in inputs.items():dest=work/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
   if role=='derived_external_coefficients':
    prior=a.output/(opt+'-retained_scalar_control')/'original.stdout';rows=[v.split() for v in prior.read_text().splitlines()]
    scalars={int(v[1]):list(map(float,v[2:])) for v in rows if v and v[0]=='COEFFICIENT55_SCALARS'}
    samples={}
    for v in rows:
     if v and v[0]=='COEFFICIENT55_SAMPLE':samples.setdefault(int(v[1]),{})[int(v[2])]=list(map(float,v[3:]))
    assert len(samples)==len(scalars)==5
    tables=[]
    for lay,values in scalars.items():
     name='controlled-coefficients-'+str(lay)+'.tbl';tables.append(name)
     labels=['ores','osat','ksatfit','alfa','lexp','npar','mpar','alfaw','h_enpr']
     lines=['* Derived original-scalar software fixture; not historical external data.']
     lines += [key+' = '+format(value,'.17e') for key,value in zip(labels,values) if key not in ['mpar','alfaw']]
     lines+=['I WC_INTERCEPT WC_SLOPE CAP_INTERCEPT CAP_SLOPE CON_INTERCEPT CON_SLOPE']
     for j in range(1000):
      left,right=samples[lay][j],samples[lay][j+1];x,y=-left[0],-right[0];ws=(right[1]-left[1])/(y-x);ks=(right[3]-left[3])/(y-x)
      coefficients=[left[1]-ws*x,ws,-ws,0.,left[3]-ks*x,ks]
      assert ws<=0 and ks<=0
      lines.append(str(j+1)+' '+' '.join(format(v,'.17e') for v in coefficients))
     lines+=['* End of table'];(work/name).write_bytes(('\n'.join(lines)+'\n').encode('ascii'))
    text=(work/'swap.swp').read_text(encoding='cp1252');text,n=re.subn(r'(?mi)^(\s*SWSOPHY\s*=\s*)0\b',r'\g<1>-1',text);assert n==1
    text+='\n* Explicit derived software fixture, no historical external-table claim\nTABNAMES = '+', '.join(repr(v) for v in tables)+'\n'
    (work/'swap.swp').write_bytes(text.encode('cp1252'))
   inventory={p.relative_to(work).as_posix():H(p.read_bytes()) for p in work.rglob('*') if p.is_file()}
   v=run([exe],work,role);(work/'original.stdout').write_bytes(v.stdout);(work/'original.stderr').write_bytes(v.stderr)
   accepted=v.returncode==0 and b'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED' in v.stdout
   context=dict(driver_optimization=opt,role=role,actual_executable_sha256=meta['executable_sha256'],actual_BUILD_sha256=H((build/'BUILD.json').read_bytes()),input_inventory=inventory,returncode=v.returncode,original_initialization_accepted=accepted,stdout_sha256=H(v.stdout),stderr_sha256=H(v.stderr),model_days=0)
   q['contexts'].append(context);save();print('ORIGINAL_COEFFICIENT55_INITIALIZATION_OBSERVED',opt,role,v.returncode,accepted,flush=True)
   if role=='retained_scalar_control':assert accepted
 q['status']='FOUR_ORIGINAL_INITIALIZATION_OUTCOMES_RETAINED_NO_RUNTIME_ADMISSION';save()
 assert g('rev-parse','HEAD').decode().strip()==head and not g('status','--porcelain=v1','--untracked-files=all','--ignored')

if __name__=='__main__':main()
