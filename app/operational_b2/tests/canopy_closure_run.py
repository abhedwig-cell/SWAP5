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


def run(out,opt):
    out.mkdir(parents=True,exist_ok=False)
    spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py')
    deps=importlib.util.module_from_spec(spec);spec.loader.exec_module(deps)
    extra=['app/operational_b2/mod_operational_b2_canopy_closure.f90',
           'app/operational_b2/tests/canopy_closure_driver.f90']
    sources,_=deps.strict_closure(ROOT,[extra[1]],extra_sources=extra)
    frozen=out/'source';frozen.mkdir()
    selected=[];hashes={}
    for source in sources:
        target=frozen/source.name;shutil.copyfile(source,target);selected.append(str(target))
        hashes[source.relative_to(ROOT).as_posix()]=hashlib.sha256(target.read_bytes()).hexdigest()
    compiler='C:/msys64/ucrt64/bin/gfortran.exe'
    exe=out/'canopy_closure.exe'
    command=[compiler,'-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off',
        '-fcheck=all','-ffpe-trap=invalid,zero,overflow',*selected,'-o',str(exe)]
    env=os.environ.copy();env['PATH']=str(Path(compiler).parent)+os.pathsep+env['PATH']
    env['PYTHONDONTWRITEBYTECODE']='1'
    report={'scope':'OPERATIONAL_CANOPY_COMPONENT_ONLY','opt':opt,'source_sha256':hashes,
        'command':command,'status':'BUILDING'}
    def save(): (out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    save();start=time.monotonic()
    build=subprocess.run(command,cwd=out,env=env,capture_output=True,text=True,timeout=120)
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
    args=p.parse_args();run(args.out.resolve(),args.opt)
