"""Build an independent original reader from this platform's genuine component objects."""
from pathlib import Path
import argparse,hashlib,json,shutil,subprocess,time
R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()


def build(reference,component,objects,output,work,opt):
    git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
    head=git('rev-parse','HEAD').decode().strip()
    assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
    q=json.loads((component/'RESULT.json').read_bytes())
    assert q['status']=='ACTUAL_COMMITTED_SIGNED_PRESSURE_RIA_COMPONENT_AND_NATIVE_PROVIDER_COMPILATION_PASS_NOT_RUNTIME_ADMITTED'
    assert q['actual_observer']==head and q['optimization']==opt
    assert q['whole_original_module_inverse'] and q['all_other_original_rows_exact']
    assert q['unchanged_original_physical_branch_rows']==6960 and q['declared_positive_pressure_reference_correction_rows']==48
    assert (component/'ria12_active_component.py').read_bytes()==(R/'tests/nomacro_drainage/ria12_active_component.py').read_bytes()
    assert H((objects/'original_MOD_RIA.f90').read_bytes())==q['original_RIA_sha256']=='a8695bbcb45ae4967686ae4dfbb7e365e91658a190165e86487ee9e5f1ffa9b3'
    output.mkdir();work.mkdir();driver=R/'tests/nomacro_drainage/ria12_active_input_reference.f90'
    shutil.copyfile(driver,work/driver.name)
    for path in objects.glob('*.mod'):
        assert path.read_bytes()==(component/path.name).read_bytes()
        shutil.copyfile(path,work/path.name)
    providers=[objects/'swap_base.o',objects/'original_MOD_RIA.o',objects/'swap_error.o',reference/'build/swap-obj/variables.o',reference/'build/swap-obj/description.o',reference/'build/ttutil-obj/libttutil.a']
    for path in providers[:3]:assert path.read_bytes()==(component/path.name).read_bytes()
    for path in providers[3:]:assert H(path.read_bytes())==q['actual_original_providers'][str(path)]['sha256']
    flags=q['flags'];assert '-'+opt in flags
    compiler=shutil.which('gfortran');assert compiler and H(Path(compiler).read_bytes())==q['actual_compiler']['sha256']
    result=dict(status='RUNNING_ACTUAL_ORIGINAL_RIA_READER_ORACLE_BUILD',actual_source=head,optimization=opt,actual_driver_raw_sha256=H(driver.read_bytes()),actual_component_report_sha256=H((component/'RESULT.json').read_bytes()),actual_original_providers={str(p):dict(bytes=p.stat().st_size,sha256=H(p.read_bytes())) for p in providers},actual_original_module_interfaces={p.name:dict(bytes=p.stat().st_size,sha256=H(p.read_bytes())) for p in work.glob('*.mod')},flags=flags,compiler=[],model_days=0,model_executions=0)
    def save():(output/'RESULT.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    save()
    for command,label in [([compiler,*flags,'-J.','-I.','-c',driver.name,'-o','reader.o'],'compile-driver'),([compiler,*flags,'-Wl,--gc-sections','reader.o',*map(str,providers),'-o','original_reader.exe'],'link-original-reader')]:
        started=time.perf_counter();child=subprocess.run(command,cwd=work,capture_output=True,timeout=60)
        for suffix,raw in [('stdout',child.stdout),('stderr',child.stderr)]:(output/(label+'.'+suffix)).write_bytes(raw)
        result['compiler'].append(dict(command=command,returncode=child.returncode,seconds=time.perf_counter()-started,stdout_sha256=H(child.stdout),stderr_sha256=H(child.stderr)));save();child.check_returncode()
    for path in [driver,Path(__file__),work/'reader.o',work/'original_reader.exe']:shutil.copyfile(path,output/path.name)
    result.update(status='ACTUAL_UNCHANGED_ORIGINAL_RIA_READER_ORACLE_BUILT_ZERO_MODEL_DAYS',executable=str(work/'original_reader.exe'),executable_sha256=H((work/'original_reader.exe').read_bytes()),source_or_HEAD_projected=False);save()
    assert git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ['reference-work','component-proof','original-objects','output','build-root']:p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args()
    print(build(a.reference_work,a.component_proof,a.original_objects,a.output,a.build_root,a.optimization)['status'],flush=True)
