"""One Linux O2 memory diagnostic for the original unexplained Windows N4 fault.

Instrumentation changes the diagnostic binary, never the physical source or
the original failed job's role. A clean run cannot establish a Windows fix.
"""
import argparse,io,json,os,platform,shutil,signal,subprocess,sys,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'app/hybrid_water')]
from fortran_build import closure,MODULE
from tests.nomacro_science71.current_scope import check
from tests.nomacro_science71.git_bytes import H,blobs,git,RetainedArchive
from tests.nomacro_science71.joint_fixture import decode

def main(output,preflight_only=False,resume=False,mixed=False):
    scope=check();actual=scope['actual_head']
    selection=json.loads((Path(__file__).parent/'SELECT_SANITIZE_N4_V1.json').read_bytes())
    units,_=closure('tests/nomacro_science71/joint_driver71.f90')
    paths=[p.relative_to(ROOT).as_posix() for p in units]
    assert len(paths)==38 and paths==selection['actual_compile_closure']
    models={p:H(b) for p,b in blobs(actual,paths).items()}
    assert models==selection['original_compilation_source_sha256']
    retained=None;completed=34 if mixed else 31
    assert not mixed or resume
    if resume:
        pin=json.loads((ROOT/'integration/nomacro-science71'/('SANITIZE_SECOND_CUSTODY.json' if mixed else 'SANITIZE_FIRST_CUSTODY.json')).read_bytes())
        assert pin['data']==('56a4e7c9ae94882f5903ad08a083f2473eddfb9d' if mixed else '92ff5f6dfc6ee46f36f9d7e649d1a0c310cd9238')
        capsule=RetainedArchive(pin);payload=capsule.read('artifacts/'+('16549140122' if mixed else '16546782659')+'.zip')
        retained=zipfile.ZipFile(io.BytesIO(payload));assert retained.testzip() is None
        original=json.loads(retained.read('SANITIZE71.json'))
        assert original['actual_source']==('cf5c7251902cf2e7d7e54ce7d16281869ec63b74' if mixed else '6bfa8119f35aadc83e6f23310e064a41366083bc')
        assert original['status']=='FAILED_OR_CENSORED_compile'+str(completed)
        assert len(original['events'])==(4 if mixed else 32)
        assert all(e['returncode']==0 for e in original['events'][:-1])
        if mixed:assert len(original['reused_objects'])==31
        assert original['events'][-1]['returncode'] is None
        assert original['model_source_sha256']==models
        for i,path in enumerate(paths[:completed]):
            assert H(retained.read('source-'+str(i)+'.f90'))==models[path]
            assert retained.read(str(i)+'.o')
    output.mkdir(parents=True,exist_ok=False)
    report=dict(status='PREFLIGHT_ONLY',actual_source=actual,original_failed_actor='d005c07054d30cfbd0e611b1441ca50769e965d4',
                original_failed_run=48815393844,original_failed_job=150089592270,
                original_failure_still_failure=True,original_failure_cause='UNRESOLVED_NOT_REPRODUCED',
                model_source_sha256=models,scope=scope,diagnostic_only=True,
                runtime_robustness_qualified=False,whole_SWAP_energy_qualified=False,
                original_B1_heat_defect_established=False,excluded_pair_actual_selections=0,events=[])
    if resume:report.update(retained_compiler_custody=pin,original_compile_timeout_still_censored=True,retained_successful_objects=completed)
    report.update(optimization_scope='MIXED_O2_O0_FULL_ASAN_PARTIAL_UBSAN_MEMORY_DIAGNOSTIC' if mixed else 'O2_INSTRUMENTED_MEMORY_DIAGNOSTIC',original_O2_runtime_qualification=False,
                  address_sanitizer_all_units=True,undefined_behavior_sanitizer_all_units=not mixed)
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
    if resume:
        assert report['compiler_sha256']==original['compiler_sha256']
        plain=lambda opts:[f for f in opts if not f.startswith(('-J','-I'))]
        assert plain(flags)==plain(original['flags'])
        provided={name.lower() for body in blobs(actual,paths[:completed]).values() for name in MODULE.findall(body.decode())}
        for name in retained.namelist():
            if '/' not in name and name.endswith(('.mod','.smod')) and name.split('.')[0].split('@')[0] in provided:
                (output/name).write_bytes(retained.read(name))
        report['reused_objects']={}
    report['per_source_optimization']={p:('O0' if mixed and i>=completed else 'O2') for i,p in enumerate(paths)}
    report['per_source_sanitizers']={p:('address' if mixed and i>=completed else 'address,undefined') for i,p in enumerate(paths)}
    def run(argv,label,stdin=None,limit=60):
        save();start=time.monotonic()
        with subprocess.Popen(list(map(str,argv)),cwd=output,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True) as process:
            try:
                stdout,stderr=process.communicate(input=stdin,timeout=limit)
                event=dict(kind=label,command=list(map(str,argv)),returncode=process.returncode,seconds=time.monotonic()-start)
            except subprocess.TimeoutExpired:
                # gfortran starts f951: terminate the whole owned group before
                # freezing output, not merely its compiler-driver parent.
                os.killpg(process.pid,signal.SIGKILL);stdout,stderr=process.communicate()
                event=dict(kind=label,command=list(map(str,argv)),returncode=None,censored_timeout_seconds=limit,seconds=time.monotonic()-start,entire_owned_process_group_terminated=True)
        (output/(label+'.stdout')).write_bytes(stdout);(output/(label+'.stderr')).write_bytes(stderr)
        report['events'].append(event)
        if event['returncode']!=0:report['status']='FAILED_OR_CENSORED_'+label
        save();assert event['returncode']==0,event
        return stdout
    objects=[]
    for index,(path,source) in enumerate(zip(paths,units)):
        body=source.read_bytes().replace(b'\r\n',b'\n');assert H(body)==models[path]
        (output/('source-'+str(index)+'.f90')).write_bytes(body)
        obj=output/(str(index)+'.o')
        if resume and index<completed:
            obj.write_bytes(retained.read(str(index)+'.o'))
            report['reused_objects'][path]=dict(retained_member=str(index)+'.o',sha256=H(obj.read_bytes()),original_source=original['actual_source'])
            save()
        else:
            unit_flags=[('-O0' if flag=='-O2' else '-fsanitize=address' if flag=='-fsanitize=address,undefined' else flag) if mixed else flag for flag in flags]
            run([compiler,*unit_flags,'-c',source,'-o',obj],'compile'+str(index),limit=180 if resume else 60)
        objects.append(obj)
    exe=output/'sanitized_joint71';run([compiler,*flags,*objects,'-o',exe],'link')
    report['executable_sha256']=H(exe.read_bytes())
    fixture,custody=decode(output);report['fixture_custody']=custody
    stdout=run([exe,'4'],'model_N4',fixture)
    assert [line for line in stdout.decode().splitlines() if line.startswith('CASE ')]==['CASE 4 '+str(i) for i in range(1,7)]
    assert stdout.decode().splitlines()[-1]=='COMPLETE 6 6 6 6'
    assert not (output/'model_N4.stderr').read_bytes()
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    report.update(status='ONE_INSTRUMENTED_LINUX_'+('MIXED_O2_O0_FULL_ASAN' if mixed else 'O2')+'_N4_PROCESS_COMPLETED_WITHOUT_REPORTED_MEMORY_ERROR',
                  actual_compiles=sum(e['kind'].startswith('compile') for e in report['events']),actual_links=1,actual_model_processes=1,actual_completed_cases=6,
                  original_binary_reexecuted=False,original_Windows_failure_resolved=False)
    save();print(report['status'])

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);parser.add_argument('--preflight-only',action='store_true');parser.add_argument('--resume-compiler-capsule',action='store_true');parser.add_argument('--mixed-last-four',action='store_true')
    args=parser.parse_args();main(args.output.resolve(),args.preflight_only,args.resume_compiler_capsule,args.mixed_last_four)
