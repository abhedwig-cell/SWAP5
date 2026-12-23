"""Measured small current Reference closure; no original standalone ABI reuse."""
import argparse,hashlib,json,os,re,shutil,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main(output,opt,joint=False):
    output.mkdir(exist_ok=False)
    fc=shutil.which('gfortran')
    if not fc: raise RuntimeError('No real gfortran')
    fc=str(Path(fc).resolve())
    source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    if subprocess.check_output(['git','status','--porcelain'],cwd=ROOT):
        raise RuntimeError('Persist all source first')
    driver=ROOT/('tests/nomacro_science65/joint_driver65.f90' if joint else 'tests/nomacro_science65/driver65.f90')
    context=ROOT/'app/solute_column/link_context.f90'
    head=ROOT/'src/legacy/b1_10_port/headcalc.f90'
    mapping={}
    for path in [*sorted((ROOT/'src').rglob('*.f90')),context]:
        for name in re.findall(r'^\s*module\s+(\w+)\s*$',path.read_text(),re.M|re.I):
            key=name.lower()
            if key in mapping and path!=context:raise RuntimeError(('duplicate module',key))
            mapping[key]=path
    ordered=[];seen=set();active=set()
    intrinsic={'iso_fortran_env','iso_c_binding','ieee_arithmetic','ieee_exceptions','omp_lib'}
    def visit(path):
        if path in seen:return
        if path in active:raise RuntimeError(('module cycle',path))
        active.add(path)
        for name in re.findall(r'^\s*use\b\s*(?:,\s*(?:non_)?intrinsic\s*::\s*|::\s*)?(\w+)',path.read_text(),re.M|re.I):
            name=name.lower()
            if name in intrinsic:continue
            child=mapping[name]
            if child!=path:visit(child)
        active.remove(path);seen.add(path);ordered.append(path)
    visit(driver);ordered.remove(driver);visit(head);ordered.append(driver)
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fopenmp','-fcheck=all',
           '-fbacktrace','-ffpe-trap=invalid,zero,overflow','-J'+str(output),'-I'+str(output)]
    report=dict(actual_source=source,compiler=fc,compiler_sha256=H(Path(fc)),flags=flags,
                input_sha256={str(p.relative_to(ROOT)):H(p) for p in [*ordered,Path(__file__)]},
                events=[],status='BUILDING',standalone_HeadCalc_objects_reused=0)
    def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
    def run(command,kind,timeout,cwd=None):
        index=len(report['events']);start=time.monotonic()
        try:
            r=subprocess.run(list(map(str,command)),cwd=cwd or output,capture_output=True,timeout=timeout)
        except subprocess.TimeoutExpired as e:
            (output/f'{index}.stdout').write_bytes(e.stdout or b'')
            (output/f'{index}.stderr').write_bytes(e.stderr or b'')
            report['events'].append(dict(command=list(map(str,command)),kind=kind,timeout=timeout,status='CENSORED_TIMEOUT'))
            save();raise
        for stream in ['stdout','stderr']:(output/f'{index}.{stream}').write_bytes(getattr(r,stream))
        report['events'].append(dict(command=list(map(str,command)),kind=kind,returncode=r.returncode,seconds=time.monotonic()-start))
        save();r.check_returncode()
    save();objects=[]
    for i,path in enumerate(ordered):
        obj=output/f'{i:03}.o';run([fc,*flags,'-c',path,'-o',obj],'compile',60);objects.append(obj)
    exe=output/'water65.exe'
    run([fc,*flags,*objects,'-o',exe],'link',60)
    report['executable_sha256']=H(exe);report['provider_count']=len(ordered);save()
    if joint:
        canonical={p.relative_to(ROOT).as_posix():hashlib.sha256(subprocess.check_output(['git','show',source+':'+p.relative_to(ROOT).as_posix()],cwd=ROOT)).hexdigest() for p in ordered}
        identity=hashlib.sha256(b'JOINT65_MODEL_V1\0'+json.dumps(canonical,sort_keys=True).encode()).hexdigest()
        ids=[identity,hashlib.sha256(('THERMAL65:'+identity).encode()).hexdigest(),hashlib.sha256(('SOIL65:'+identity).encode()).hexdigest()]
        report['joint_context_identities']=ids;report['canonical_compiled_model_source_sha256']=canonical;save()
        run([exe,'hot',*ids],'actual_component_process',30)
        cold=output/'cold';cold.mkdir()
        run([exe,'cold',*ids,output/'checkpoint.bin'],'actual_cold_process',30,cwd=cold)
        assert (output/'final.bin').read_bytes()==(cold/'final.bin').read_bytes()
        report['full_own_hot_cold_final_bytes_exact']=True
    else:run([exe],'actual_component_process',30)
    assert all(H(ROOT/p)==h for p,h in report['input_sha256'].items())
    assert source==subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    report['status']='PRODUCED_NOT_INDEPENDENTLY_QUALIFIED';save()
    print(json.dumps({k:report[k] for k in ['actual_source','provider_count','status']}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True)
    p.add_argument('--optimization',choices=['O0','O2'],required=True)
    p.add_argument('--joint',action='store_true')
    a=p.parse_args();main(a.output.resolve(),a.optimization,a.joint)
