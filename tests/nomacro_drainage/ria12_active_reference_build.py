"""Reuse proven original component objects to build one independent reader oracle."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,shutil,subprocess,time
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource

R=Path(__file__).resolve().parents[2]
SHA=lambda b:hashlib.sha256(b).hexdigest()


def build(reference,original_objects,build_root,output,optimization):
    git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
    head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
    output.mkdir();assert build_root.is_dir() and not any(build_root.iterdir())
    input_source=R/'tests/nomacro_drainage/ria12_active_input_reference.f90'
    (build_root/input_source.name).write_bytes(input_source.read_bytes())
    for path in original_objects.glob('*.mod'):shutil.copyfile(path,build_root/path.name)
    assert SHA((original_objects/'original_MOD_RIA.f90').read_bytes())=='a8695bbcb45ae4967686ae4dfbb7e365e91658a190165e86487ee9e5f1ffa9b3'
    providers=[original_objects/'swap_base.o',original_objects/'original_MOD_RIA.o',original_objects/'swap_error.o',reference/'build/swap-obj/variables.o',reference/'build/swap-obj/description.o',reference/'build/ttutil-obj/libttutil.a']
    with ExitStack() as stack:
        retained=Archive(GitArchiveSource(R,head.decode().strip()),'RIA12_ACTIVE_CONSTITUTIVE23_COMPONENT_RAW_V2',stack)
        assert retained.record['actual_scientific_producer']=='792184fb11ef9be4df10fe10c02d63f756e7b7dc'
        for path in providers[:3]:assert retained.get('actual-component/'+optimization+'/'+path.name)==path.read_bytes()
        for path in original_objects.glob('*.mod'):assert retained.get('actual-component/'+optimization+'/'+path.name)==path.read_bytes()
    flags=['-'+optimization,'-ffree-line-length-none','-fallow-argument-mismatch','-finit-local-zero','-ffp-contract=off','-march=x86-64','-mtune=generic','-ffunction-sections','-fdata-sections','-fcheck=all']
    compiler=shutil.which('gfortran');assert compiler
    q=dict(status='RUNNING_ACTUAL_ORIGINAL_RIA_READER_ORACLE_BUILD',actual_source=head.decode().strip(),optimization=optimization,original_module_component_producer='792184fb11ef9be4df10fe10c02d63f756e7b7dc',original_module_raw_sha256=SHA((original_objects/'original_MOD_RIA.f90').read_bytes()),actual_driver_raw_sha256=SHA(input_source.read_bytes()),flags=flags,actual_original_providers={str(p):dict(bytes=p.stat().st_size,sha256=SHA(p.read_bytes())) for p in providers},actual_original_module_interfaces={p.name:dict(bytes=p.stat().st_size,sha256=SHA(p.read_bytes())) for p in build_root.glob('*.mod')},compiler=[],model_days=0,model_executions=0)
    def save():(output/'RESULT.json').write_bytes((json.dumps(q,indent=2)+'\n').encode())
    save()
    for command,label in [([compiler,*flags,'-J.','-I.','-c',input_source.name,'-o','reader.o'],'compile-driver'),([compiler,*flags,'-Wl,--gc-sections','reader.o',*map(str,providers),'-o','original_reader.exe'],'link-original-reader')]:
        started=time.perf_counter();child=subprocess.run(command,cwd=build_root,capture_output=True,timeout=60)
        for suffix,raw in [('stdout',child.stdout),('stderr',child.stderr)]:(output/(label+'.'+suffix)).write_bytes(raw)
        q['compiler'].append(dict(command=command,returncode=child.returncode,seconds=time.perf_counter()-started,stdout_sha256=SHA(child.stdout),stderr_sha256=SHA(child.stderr)));save();child.check_returncode()
    for path in [input_source,Path(__file__),build_root/'original_reader.exe',build_root/'reader.o']:shutil.copyfile(path,output/path.name)
    q.update(status='ACTUAL_UNCHANGED_ORIGINAL_RIA_READER_ORACLE_BUILT_ZERO_MODEL_DAYS',executable=str(build_root/'original_reader.exe'),executable_sha256=SHA((build_root/'original_reader.exe').read_bytes()),source_or_HEAD_projected=False);save()
    assert git('rev-parse','HEAD')==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
    return q


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ['reference-work','original-objects','build-root','output']:p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args()
    print(build(a.reference_work,a.original_objects,a.build_root,a.output,a.optimization)['status'],flush=True)
