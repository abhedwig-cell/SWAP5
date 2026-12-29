"""Bounded actual joint71 trajectory and genuine separate-process cold restart."""
import argparse,json,os,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from fortran_build import closure,MODULE
from tests.nomacro_science71.source_inverse import inverse
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
BASE='392723bf2973d6a72c8fe9c3d1bf4e4621d4551e'

def main(output,opt,retained_local_compiler=False):
    started=time.monotonic();actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    git('merge-base','--is-ancestor',BASE,actual)
    def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
    old=tree(BASE);now=tree(actual);derivation=json.loads((Path(__file__).parent/'SOURCE_DERIVATION_V1.json').read_bytes())
    changed=derivation['files'];post=blobs(actual,changed)
    for path,entry in old.items():
        if path in changed:assert inverse(path,post[path])==git('show',BASE+':'+path)
        else:assert now.get(path)==entry,('Undeclared old source change',path)
    for path in set(now)-set(old):
        assert path.startswith(('tests/nomacro_science71/','integration/nomacro-science71/')) or path in ['src/process/mod_open_water_ports71.f90','src/process/mod_surface_water_observation71.f90','src/process/mod_surface_port_energy71.f90','.github/workflows/nomacro-science71.yml'],path
    selection=json.loads((Path(__file__).parent/'SELECT_TRAJECTORY_V1.json').read_bytes())
    units,imports=closure('tests/nomacro_science71/trajectory_driver71.f90');paths=[p.relative_to(ROOT).as_posix() for p in units]
    assert paths==selection['actual_module_and_external_closure'] and len(paths)==38
    provided={name.lower() for p in units for name in MODULE.findall(p.read_text())}
    for p in units:assert imports[p]<=provided,('Unclosed real native dependency',p,imports[p]-provided)
    fc=Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe').resolve()
    output.mkdir(exist_ok=False)
    common=['-'+opt,'-std=f2008','-ffree-line-length-none','-fopenmp','-fcheck=all','-fbacktrace','-ffpe-trap=invalid,zero,overflow']
    flags=common+['-J'+str(output),'-I'+str(output)]
    source_bodies=blobs(actual,paths);models={path:H(body) for path,body in source_bodies.items()}
    for path in paths:assert H((ROOT/path).read_bytes().replace(b'\r\n',b'\n'))==models[path]
    report=dict(actual_source=actual,compiler=str(fc),compiler_sha256=H(fc.read_bytes()),flags=flags,model_source_sha256=models,compiled_closure_files=len(units),events=[],reused_objects={},status='BUILDING',whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
    def run(argv,kind):
        begin=time.monotonic();save()
        try:r=subprocess.run(list(map(str,argv)),cwd=output,capture_output=True,timeout=60,env={**os.environ,'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'})
        except subprocess.TimeoutExpired as e:
            (output/(kind+'.stdout')).write_bytes(e.stdout or b'');(output/(kind+'.stderr')).write_bytes(e.stderr or b'');report['events'].append(dict(kind=kind,command=list(map(str,argv)),status='CENSORED_TIMEOUT',timeout=60));report['status']='CENSORED_TIMEOUT';save();raise
        (output/(kind+'.stdout')).write_bytes(r.stdout);(output/(kind+'.stderr')).write_bytes(r.stderr)
        report['events'].append(dict(kind=kind,command=list(map(str,argv)),returncode=r.returncode,seconds=time.monotonic()-begin))
        if r.returncode:report['status']='FAILED_'+kind
        save();r.check_returncode()
    reuse={};old_build=None;archive=None
    if retained_local_compiler:
        pin=json.loads((ROOT/'integration/nomacro-science71/LOCAL_JOINT_CUSTODY.json').read_bytes())
        archive=RetainedArchive(pin);assert archive.manifest['result']['local_joint_surface_water_energy_transaction_qualified']
        prefix='science71-joint-surface-'+opt+('-v3' if opt=='O0' else '-v1')+'/compiled/'
        raw=archive.read(prefix+'BUILD.json');old_build=json.loads(raw);(output/'ORIGINAL_BUILD.json').write_bytes(raw)
        assert old_build['compiler_sha256']==report['compiler_sha256']
        assert [f for f in old_build['flags'] if not f.startswith(('-J','-I'))]==common
        for path,sha in old_build['model_source_sha256'].items():
            if not path.startswith('tests/'):
                assert models[path]==sha;reuse[path]=list(old_build['model_source_sha256']).index(path)
        assert len(reuse)==37
        for name in archive.manifest['files']:
            if name.startswith(prefix) and name.lower().endswith(('.mod','.smod')):(output/Path(name).name).write_bytes(archive.read(name))
        report['retained_compiler_custody']=pin
    objects=[];save()
    for i,(path,source) in enumerate(zip(units,paths)):
        obj=output/(str(i)+'.o')
        if source in reuse:
            name=prefix+str(reuse[source])+'.o';body=archive.read(name);obj.write_bytes(body)
            report['reused_objects'][source]=dict(object_sha256=H(body),source_sha256=models[source],retained_logical_member=name,original_source=old_build['actual_source'])
        else:run([fc,*flags,'-c',path,'-o',obj],'compile'+str(i))
        objects.append(obj);save()
    if archive:
        (output/'COMPILER_INPUT_CUSTODY.json').write_text(json.dumps(dict(pin=archive.pin,exact_member_locators=archive.read_rows),indent=2)+'\n')
    exe=output/'trajectory71.exe';run([fc,*flags,*objects,'-o',exe],'link');report['executable_sha256']=H(exe.read_bytes());save()
    identities={}
    for n in [2,4]:
        stem=json.dumps(models,sort_keys=True)+'|N'+str(n)
        ids=[H((role+'|'+stem).encode()) for role in ['joint71','thermal71','soil71']];identities[str(n)]=ids
        checkpoint=output/('checkpoint_N'+str(n)+'.bin')
        run([exe,'hot',n,*ids,checkpoint],'model_hot_N'+str(n));assert checkpoint.stat().st_size==8*(80+11*n)
        original_checkpoint=checkpoint.read_bytes()
        run([exe,'cold',n,*ids,checkpoint],'model_cold_N'+str(n));assert checkpoint.read_bytes()==original_checkpoint
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    report.update(status='ACTUAL_JOINT_SURFACE71_HOT_AND_PROCESS_COLD_TRAJECTORY_EXECUTED_INDEPENDENT_READ_PENDING',identities=identities,measured_total_seconds=time.monotonic()-started,actual_compiles=sum(e['kind'].startswith('compile') for e in report['events']),actual_links=1,actual_OS_processes=4);save()
    print(json.dumps({k:report[k] for k in ['status','actual_source','compiled_closure_files','actual_compiles','actual_links','actual_OS_processes']}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--retained-local-compiler',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.retained_local_compiler)
