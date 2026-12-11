"""Actual joint71 surface water/energy transaction with retained unchanged core objects."""
import argparse,hashlib,json,os,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from fortran_build import closure,MODULE,INTRINSICS
from tests.nomacro_science71.source_inverse import inverse
from tests.nomacro_science71.joint_fixture import decode
H=lambda b:hashlib.sha256(b).hexdigest()
BASE='392723bf2973d6a72c8fe9c3d1bf4e4621d4551e'

def main(output,opt,cache):
    started=time.monotonic()
    def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
    def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
    actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    git('merge-base','--is-ancestor',BASE,actual);old=tree(BASE);now=tree(actual)
    changed=json.loads((Path(__file__).parent/'SOURCE_DERIVATION_V1.json').read_bytes())['files']
    for path,entry in old.items():
        if path in changed:assert inverse(path,git('show',actual+':'+path))==git('show',BASE+':'+path)
        else:assert now.get(path)==entry,('Undeclared old source change',path)
    for path in set(now)-set(old):
        assert path.startswith(('tests/nomacro_science71/','integration/nomacro-science71/')) or path in ['src/process/mod_open_water_ports71.f90','src/process/mod_surface_water_observation71.f90','src/process/mod_surface_port_energy71.f90'],path
    selection=json.loads((Path(__file__).parent/'SELECT_JOINT_V1.json').read_bytes())
    units,imports=closure('tests/nomacro_science71/joint_driver71.f90')
    paths=[p.relative_to(ROOT).as_posix() for p in units];assert paths==selection['actual_module_and_external_closure']
    provided={name.lower() for p in units for name in MODULE.findall(p.read_text())}
    for p in units:assert imports[p]<=provided,('Unclosed real native module dependency',p,imports[p]-provided)
    fc=Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe').resolve()
    material=json.loads((cache/'MATERIALIZATION.json').read_bytes());assert H(fc.read_bytes())==material['compiler_sha256']
    for path,row in material['files'].items():
        body=(cache/path).read_bytes();assert len(body)==row['bytes'] and H(body)==row['sha256']
    variant=material['variants'][opt];common=[f for f in variant['flags'] if not f.startswith(('-J','-I'))]
    assert '-'+opt in common;output.mkdir(exist_ok=False);flags=common+['-J'+str(output),'-I'+str(output)]
    data,input_custody=decode(output)
    for path in variant['module_files']:shutil.copyfile(cache/path,output/Path(path).name)
    models={p:H(git('show',actual+':'+p)) for p in paths}
    report=dict(actual_source=actual,compiler=str(fc),compiler_sha256=material['compiler_sha256'],flags=flags,model_source_sha256=models,retained_core_data=material['retained_data'],core_materialization_sha256=H((cache/'MATERIALIZATION.json').read_bytes()),events=[],reused_objects={},status='BUILDING',compiled_closure_files=len(units),whole_SWAP_energy_qualified=False,actual_Richards_surface_energy_composition_qualified=False,excluded_pair_actual_selections=0)
    def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
    def run(argv,kind,stdin=None):
        begin=time.monotonic();save()
        try:r=subprocess.run(list(map(str,argv)),cwd=output,capture_output=True,timeout=120,env={**os.environ,'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'})
        except subprocess.TimeoutExpired as e:
            (output/(kind+'.stdout')).write_bytes(e.stdout or b'');(output/(kind+'.stderr')).write_bytes(e.stderr or b'');report['events'].append(dict(kind=kind,command=list(map(str,argv)),status='CENSORED_TIMEOUT',timeout=120));report['status']='CENSORED_TIMEOUT';save();raise
        (output/(kind+'.stdout')).write_bytes(r.stdout);(output/(kind+'.stderr')).write_bytes(r.stderr)
        report['events'].append(dict(kind=kind,command=list(map(str,argv)),returncode=r.returncode,seconds=time.monotonic()-begin))
        if r.returncode:report['status']='FAILED_'+kind
        save();r.check_returncode()
    save();objects=[]
    for i,(path,source) in enumerate(zip(units,paths)):
        obj=output/(str(i)+'.o');row=variant['objects'].get(source)
        if row and row['source_sha256']==models[source]:
            body=(cache/row['file']).read_bytes();assert H(body)==row['object_sha256'];obj.write_bytes(body)
            report['reused_objects'][source]=dict(object_sha256=H(body),source_sha256=models[source],retained_data=material['retained_data'],original_source=row['original_source'])
        else:run([fc,*flags,'-c',path,'-o',obj],'compile'+str(i))
        objects.append(obj);save()
    exe=output/'joint_surface71.exe';run([fc,*flags,*objects,'-o',exe],'link');report['executable_sha256']=H(exe.read_bytes());save()
    for n in [2,4]:run([exe,n],'model_N'+str(n),data)
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    report.update(status='ACTUAL_JOINT_SURFACE71_EXECUTED_INDEPENDENT_READ_PENDING',measured_total_seconds=time.monotonic()-started,actual_compiles=sum(e['kind'].startswith('compile') for e in report['events']),actual_links=1,actual_model_processes=2);save()
    print(json.dumps({k:report[k] for k in ['status','actual_source','compiled_closure_files','actual_compiles','actual_links','actual_model_processes']}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--core-cache',type=Path,required=True);a=p.parse_args();main(a.output.resolve(),a.optimization,a.core_cache.resolve())
