"""Current72 preservation of admitted70 zero-port bytes using literal Fortran fixture. No sealed owner is executed."""
import argparse,json,os,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from fortran_build import closure
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science72.current_scope import check
BASE='392723bf2973d6a72c8fe9c3d1bf4e4621d4551e'
OLD=dict(data='dad6571334c38465be4f98424924263061081d1d',path='integration/nomacro-science70/RAW/SCIENCE70_LOCAL_DISTRIBUTED_WATER_ENERGY_V1.zip',sha256='cdba62d7a1a77932212ecaaa6366ffb12786a56763f693a2c2da0eb7a7128751')

def normalized(raw,n):
    assert len(raw)==8*(80+11*n);value=bytearray(raw);child=224+16*n
    for offset in [32,child+24,child+256]:value[offset:offset+64]=bytes(64)
    return bytes(value)

def main(output,opt):
    actual=check()['actual_head']
    driver='tests/nomacro_science70/joint_driver70.f90'
    assert git('show',actual+':'+driver)==git('show',BASE+':'+driver)
    selection=json.loads((Path(__file__).parent/'SELECT_PRESERVATION_V1.json').read_bytes())
    units,_=closure(driver);paths=[p.relative_to(ROOT).as_posix() for p in units]
    assert len(paths)==39 and paths==selection['actual_compile_closure']
    models={p:H(body) for p,body in blobs(actual,paths).items()}
    pin=json.loads((ROOT/selection['compiler_custody_by_optimization'][opt]).read_bytes());archive=RetainedArchive(pin)
    prefix=selection['compiler_member_prefix_by_optimization'][opt]
    old_build=json.loads(archive.read(prefix+'BUILD.json'));old_paths=list(old_build['model_source_sha256'])
    fc=Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe').resolve();assert H(fc.read_bytes())==old_build['compiler_sha256']
    output.mkdir(exist_ok=False);common=[f for f in old_build['flags'] if not f.startswith(('-J','-I'))];assert '-'+opt in common
    flags=common+['-J'+str(output),'-I'+str(output)]
    for name in archive.manifest['files']:
        if name.startswith(prefix) and name.lower().endswith(('.mod','.smod')):(output/Path(name).name).write_bytes(archive.read(name))
    report=dict(actual_source=actual,compiler=str(fc),compiler_sha256=H(fc.read_bytes()),flags=flags,model_source_sha256=models,compiled_closure_files=39,events=[],reused_objects={},status='BUILDING',old_closed_scientific_owners_executed=False,old_owner_HEAD_projected=False,original_Fortran_fixture_literal=True,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
    def run(argv,kind,cwd=None):
        start=time.monotonic();save()
        try:r=subprocess.run(list(map(str,argv)),cwd=cwd or output,capture_output=True,timeout=60,env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'})
        except subprocess.TimeoutExpired as e:
            (output/(kind+'.stdout')).write_bytes(e.stdout or b'');(output/(kind+'.stderr')).write_bytes(e.stderr or b'');report['events'].append(dict(kind=kind,command=list(map(str,argv)),status='CENSORED_TIMEOUT',timeout=60));report['status']='CENSORED_TIMEOUT';save();raise
        (output/(kind+'.stdout')).write_bytes(r.stdout);(output/(kind+'.stderr')).write_bytes(r.stderr)
        report['events'].append(dict(kind=kind,command=list(map(str,argv)),returncode=r.returncode,seconds=time.monotonic()-start))
        if r.returncode:report['status']='FAILED_'+kind
        save();r.check_returncode()
    objects=[];save()
    for i,(p,path) in enumerate(zip(units,paths)):
        obj=output/(str(i)+'.o')
        if path==driver:run([fc,*flags,'-c',p,'-o',obj],'compile'+str(i))
        else:
            assert old_build['model_source_sha256'][path]==models[path]
            name=prefix+str(old_paths.index(path))+'.o';body=archive.read(name);obj.write_bytes(body)
            report['reused_objects'][path]=dict(object_sha256=H(body),source_sha256=models[path],retained_logical_member=name)
        objects.append(obj);save()
    assert len(report['reused_objects'])==38
    exe=output/'preserve_zero71.exe';run([fc,*flags,*objects,'-o',exe],'link');report['executable_sha256']=H(exe.read_bytes())
    identities={}
    for n in [1,2]:
        folder=output/('N'+str(n));folder.mkdir();hot=folder/'hot';cold=folder/'cold';hot.mkdir();cold.mkdir()
        stem=json.dumps(models,sort_keys=True)+'|N'+str(n)
        ids=[H((role+'|'+stem).encode()) for role in ['CURRENT72_ZERO_JOINT','CURRENT72_ZERO_THERMAL','CURRENT72_ZERO_SOIL']];identities[str(n)]=ids
        run([exe,'hot',*ids,'-',n,'-',0,0,'zero'],'model_hot_N'+str(n),hot)
        run([exe,'cold',*ids,hot/'checkpoint.bin',n,'-',0,0,'zero'],'model_cold_N'+str(n),cold)
        assert (hot/'final.bin').read_bytes()==(cold/'final.bin').read_bytes()
    retained=RetainedArchive(OLD);old_prefix='science70-distributed-ports-'+opt+'-v1/compiled/zero/'
    pairs={}
    for name in retained.manifest['files']:
        if not name.startswith(old_prefix) or not name.endswith('.bin'):continue
        rel=name[len(old_prefix):];parts=Path(rel).parts
        if parts[0] not in ['N1','N2']:continue
        n=int(parts[0][1:]);old=retained.read(name);new=(output/rel).read_bytes()
        assert normalized(old,n)==normalized(new,n),('Changed old zero-surface full native image',rel)
        pairs[rel]=dict(retained_sha256=H(old),current_sha256=H(new))
    assert len(pairs)==278,len(pairs)
    current={p.relative_to(output).as_posix():H(p.read_bytes()) for p in output.rglob('*.bin')};assert set(current)==set(pairs)
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    report.update(status='CURRENT72_EXACT_ACCEPTED70_ZERO_SURFACE_NATIVE_PRESERVATION_PASS',retained_compiler_custody=pin,compiler_member_prefix=prefix,context_identities=identities,actual_compiles=1,actual_links=1,actual_OS_processes=4,retained_raw=OLD,retained_zero_full_native_frame_pairs=pairs,current_full_native_frame_sha256=current,only_normalization='Exactly three64byte context identity fields; physical states, MAGIC66, versions, origins, accumulated exteriors, negative controls and cold histories untouched',whole_SWAP_energy_qualified=False);save()
    print(json.dumps({k:report[k] for k in ['status','actual_source','actual_compiles','actual_links','actual_OS_processes']}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args();main(a.output.resolve(),a.optimization)
