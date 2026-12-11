"""One Linux O2 memory diagnostic for the original unexplained Windows N4 fault.

Instrumentation changes the diagnostic binary, never the physical source or
the original failed job's role. A clean run cannot establish a Windows fix.
"""
import argparse,json,os,platform,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'app/hybrid_water')]
from fortran_build import closure
from tests.nomacro_science71.current_scope import check
from tests.nomacro_science71.git_bytes import H,blobs,git
from tests.nomacro_science71.joint_fixture import decode

def main(output,preflight_only=False):
    scope=check();actual=scope['actual_head']
    selection=json.loads((Path(__file__).parent/'SELECT_SANITIZE_N4_V1.json').read_bytes())
    units,_=closure('tests/nomacro_science71/joint_driver71.f90')
    paths=[p.relative_to(ROOT).as_posix() for p in units]
    assert len(paths)==38 and paths==selection['actual_compile_closure']
    models={p:H(b) for p,b in blobs(actual,paths).items()}
    assert models==selection['original_compilation_source_sha256']
    output.mkdir(parents=True,exist_ok=False)
    report=dict(status='PREFLIGHT_ONLY',actual_source=actual,original_failed_actor='d005c07054d30cfbd0e611b1441ca50769e965d4',
                original_failed_run=48815393844,original_failed_job=150089592270,
                original_failure_still_failure=True,original_failure_cause='UNRESOLVED_NOT_REPRODUCED',
                model_source_sha256=models,scope=scope,diagnostic_only=True,
                runtime_robustness_qualified=False,whole_SWAP_energy_qualified=False,
                original_B1_heat_defect_established=False,excluded_pair_actual_selections=0,events=[])
    def save():(output/'SANITIZE71.json').write_text(json.dumps(report,indent=2)+'\n')
    save()
    if preflight_only:print(report['status']);return
    assert sys.platform=='linux' and platform.machine()=='x86_64'
    compiler=Path(shutil.which('gfortran')).resolve()
    flags=['-O2','-g','-std=f2008','-ffree-line-length-none','-fopenmp','-fcheck=all','-fbacktrace',
           '-ffpe-trap=invalid,zero,overflow','-fsanitize=address,undefined','-fno-omit-frame-pointer',
           '-I'+str(output),'-J'+str(output)]
    env={**os.environ,'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false',
         'ASAN_OPTIONS':'detect_leaks=0:halt_on_error=1:abort_on_error=1',
         'UBSAN_OPTIONS':'halt_on_error=1:print_stacktrace=1'}
    report.update(status='BUILDING_DIAGNOSTIC',compiler=str(compiler),compiler_sha256=H(compiler.read_bytes()),flags=flags,
                  runtime_options={k:env[k] for k in ['ASAN_OPTIONS','UBSAN_OPTIONS','OMP_NUM_THREADS','OMP_DYNAMIC']},
                  leak_detection_selected=False,leak_detection_reason='Specific question is invalid memory access/undefined behavior, not retained process-lifetime allocations.')
    def run(argv,label,stdin=None,limit=60):
        save();start=time.monotonic()
        try:
            result=subprocess.run(list(map(str,argv)),cwd=output,env=env,input=stdin,capture_output=True,timeout=limit)
            stdout,stderr=result.stdout,result.stderr
            event=dict(kind=label,command=list(map(str,argv)),returncode=result.returncode,seconds=time.monotonic()-start)
        except subprocess.TimeoutExpired as e:
            stdout,stderr=e.stdout or b'',e.stderr or b''
            event=dict(kind=label,command=list(map(str,argv)),returncode=None,censored_timeout_seconds=limit,seconds=time.monotonic()-start)
        (output/(label+'.stdout')).write_bytes(stdout);(output/(label+'.stderr')).write_bytes(stderr)
        report['events'].append(event)
        if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
        save();assert event['returncode']==0,event
        return stdout
    objects=[]
    for index,(path,source) in enumerate(zip(paths,units)):
        body=source.read_bytes().replace(b'\r\n',b'\n');assert H(body)==models[path]
        (output/('source-'+str(index)+'.f90')).write_bytes(body)
        obj=output/(str(index)+'.o');run([compiler,*flags,'-c',source,'-o',obj],'compile'+str(index));objects.append(obj)
    exe=output/'sanitized_joint71';run([compiler,*flags,*objects,'-o',exe],'link')
    report['executable_sha256']=H(exe.read_bytes())
    fixture,custody=decode(output);report['fixture_custody']=custody
    stdout=run([exe,'4'],'model_N4',fixture)
    assert [line for line in stdout.decode().splitlines() if line.startswith('CASE ')]==['CASE 4 '+str(i) for i in range(1,7)]
    assert stdout.decode().splitlines()[-1]=='COMPLETE 6 6 6 6'
    assert not (output/'model_N4.stderr').read_bytes()
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    report.update(status='ONE_INSTRUMENTED_LINUX_O2_N4_PROCESS_COMPLETED_WITHOUT_REPORTED_MEMORY_ERROR',
                  actual_compiles=38,actual_links=1,actual_model_processes=1,actual_completed_cases=6,
                  original_binary_reexecuted=False,original_Windows_failure_resolved=False)
    save();print(report['status'])

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);parser.add_argument('--preflight-only',action='store_true')
    args=parser.parse_args();main(args.output.resolve(),args.preflight_only)
