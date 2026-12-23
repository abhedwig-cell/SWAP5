"""Bounded real shared-surface + native PW31/E13 component checks, no water solve."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

ROOT=Path(__file__).resolve().parents[3]


def run(out,opt,one_newton=False,patched_reference=False):
    out.mkdir(parents=True,exist_ok=False)
    spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py')
    deps=importlib.util.module_from_spec(spec);spec.loader.exec_module(deps)
    extra=['app/operational_b2/mod_operational_b2_canopy_closure.f90',
           'app/operational_b2/tests/canopy_closure_driver.f90']
    if one_newton or patched_reference:
        extra.append('app/operational_b2/mod_operational_b2_wet_callback.f90')
    targets=[extra[1]] if not (one_newton or patched_reference) else [extra[-1],extra[1]]
    sources,_=deps.strict_closure(ROOT,targets,extra_sources=extra)
    frozen=out/'source';frozen.mkdir()
    selected=[];hashes={}
    for source in sources:
        target=frozen/source.name;shutil.copyfile(source,target);selected.append(str(target))
        hashes[source.relative_to(ROOT).as_posix()]=hashlib.sha256(target.read_bytes()).hexdigest()
    if one_newton or patched_reference:
        patch_spec=importlib.util.spec_from_file_location('wet_patch',ROOT/'app/operational_b2/phase_callback_patch.py')
        patch=importlib.util.module_from_spec(patch_spec);patch_spec.loader.exec_module(patch)
        root_patch_source=frozen/'operational_root_patch.py'
        shutil.copyfile(ROOT/'app/operational_b2/patch.py',root_patch_source)
        root_spec=importlib.util.spec_from_file_location('operational_root_patch',root_patch_source)
        root_patch=importlib.util.module_from_spec(root_spec);root_spec.loader.exec_module(root_patch)
        root_patch.patch_shared(frozen/'mod_b2_shared_surface_energy.f90')
        patch.patch_shared(frozen/'mod_b2_shared_surface_energy.f90')
        patch.patch_canopy(frozen/'mod_operational_b2_canopy_closure.f90')
        driver=frozen/'canopy_closure_driver.f90'
        if one_newton:
            driver.write_text(driver.read_text().replace('call trial_operational_canopy_closure(',
                'call trial_operational_canopy_one_newton(').replace('single_newton=.false.',
                'single_newton=.true.'),newline='\n')
        else:
            driver.write_text(driver.read_text().replace('do k=1,8','do k=1,5'),newline='\n')
        hashes={source.relative_to(ROOT).as_posix():hashlib.sha256((frozen/source.name).read_bytes()).hexdigest()
            for source in sources}
    compiler='C:/msys64/ucrt64/bin/gfortran.exe' 
    exe=out/'canopy_closure.exe'
    command=[compiler,'-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off',
        '-fcheck=all','-ffpe-trap=invalid,zero,overflow',*selected,'-o',str(exe)]
    env=os.environ.copy();env['PATH']=str(Path(compiler).parent)+os.pathsep+env['PATH']
    env['PYTHONDONTWRITEBYTECODE']='1'
    report={'scope':'OPERATIONAL_CANOPY_COMPONENT_ONLY','one_newton':one_newton,'patched_reference':patched_reference,'opt':opt,'source_sha256':hashes,
        'command':command,'status':'BUILDING'}
    def save(): (out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    save();start=time.monotonic()
    build=subprocess.run(command,cwd=out,env=env,capture_output=True,text=True,timeout=240)
    report.update(compile_s=time.monotonic()-start,compile_returncode=build.returncode,compile_stderr=build.stderr)
    if build.returncode:
        report['status']='COMPILE_FAILED';save();raise RuntimeError(build.stderr)
    start=time.monotonic()
    result=subprocess.run([str(exe)],cwd=out,env=env,capture_output=True,text=True,timeout=60)
    report.update(native_s=time.monotonic()-start,returncode=result.returncode,stdout=result.stdout,stderr=result.stderr,
        binary_sha256=hashlib.sha256(exe.read_bytes()).hexdigest())
    report['status']='PASS' if result.returncode==0 and '=PASS' in result.stdout else 'NATIVE_FAILED'
    save();print(json.dumps({k:v for k,v in report.items() if k not in ['command','source_sha256']},indent=2))
    if report['status']!='PASS':raise RuntimeError(result.stdout+result.stderr)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
    p.add_argument('--one-newton',action='store_true')
    p.add_argument('--patched-reference',action='store_true')
    args=p.parse_args();run(args.out.resolve(),args.opt,args.one_newton,args.patched_reference)
