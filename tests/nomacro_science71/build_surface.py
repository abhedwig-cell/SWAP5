"""Measured real production surface-port closure; no whole-column qualification."""
import argparse,hashlib,json,os,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from fortran_build import MODULE,USE,INTRINSICS
H=lambda b:hashlib.sha256(b).hexdigest()

def main(output,opt):
    def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
    actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    output.mkdir(exist_ok=False)
    # The file-project helper forcibly appends external HeadCalc; this standalone
    # physical component does not call it. Link the declared real module closure.
    paths=['src/process/mod_phase_energy13.f90','src/process/mod_pure_water_phase31.f90',
           'src/process/mod_open_water_phase33.f90','src/process/mod_open_water_ports71.f90',
           'tests/nomacro_science71/surface_driver71.f90']
    units=[ROOT/p for p in paths];provided=set()
    for path in units:
        text=path.read_text();imports={x.lower() for x in USE.findall(text)}-INTRINSICS
        assert imports<=provided,('Missing prior module provider',path,imports-provided)
        provided.update(x.lower() for x in MODULE.findall(text))
    assert len(units)==5
    fc=Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe').resolve()
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fcheck=all','-fbacktrace','-ffpe-trap=invalid,zero,overflow','-J'+str(output),'-I'+str(output)]
    models={p.relative_to(ROOT).as_posix():H(git('show',actual+':'+p.relative_to(ROOT).as_posix())) for p in units}
    report=dict(actual_source=actual,compiler=str(fc),compiler_sha256=H(fc.read_bytes()),flags=flags,model_source_sha256=models,events=[],status='BUILDING',whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
    def run(argv,kind):
        started=time.monotonic();save()
        try:r=subprocess.run(list(map(str,argv)),cwd=output,capture_output=True,timeout=60)
        except subprocess.TimeoutExpired as e:
            (output/(kind+'.stdout')).write_bytes(e.stdout or b'');(output/(kind+'.stderr')).write_bytes(e.stderr or b'');report['events'].append(dict(kind=kind,command=list(map(str,argv)),status='CENSORED_TIMEOUT',timeout=60));save();raise
        (output/(kind+'.stdout')).write_bytes(r.stdout);(output/(kind+'.stderr')).write_bytes(r.stderr)
        report['events'].append(dict(kind=kind,command=list(map(str,argv)),returncode=r.returncode,seconds=time.monotonic()-started));save();r.check_returncode()
    save();objects=[]
    for i,path in enumerate(units):
        obj=output/(str(i)+'.o');run([fc,*flags,'-c',path,'-o',obj],'compile'+str(i));objects.append(obj)
    exe=output/'surface71.exe';run([fc,*flags,*objects,'-o',exe],'link');report['executable_sha256']=H(exe.read_bytes());save()
    run([exe],'model')
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    report.update(status='REAL_SURFACE_PORT_DRIVER_EXECUTED_INDEPENDENT_READ_PENDING',compiled_closure_files=len(units),compiler_executions=len(units)+1,model_executions=1);save();print(json.dumps({k:report[k] for k in ['status','actual_source','compiled_closure_files','compiler_executions','model_executions']}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args();main(a.output.resolve(),a.optimization)
