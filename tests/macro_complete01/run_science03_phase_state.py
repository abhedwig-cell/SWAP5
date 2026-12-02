"""Native no-active-epoch closure/carrier qualification; no hydraulic phase solve."""
import json
import sys
import zipfile
import shutil
import time
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_fmr_material import RAW as PREVIOUS

RAW=PREVIOUS.parent/'phase-state-native';RAW.mkdir(exist_ok=True)
HERE=Path(__file__).parent

def child(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-phase-state';folder.mkdir(exist_ok=True)
    sources=[REPO/p for p in ['src/runtime/mod_macropore_continuation_state.f90',
        'src/process/macropore/mod_macropore_material_reference.f90',
        'src/process/macropore/mod_macropore_history_reference.f90',
        'src/process/macropore/mod_macropore_material_age_cache.f90',
        'src/process/macropore/mod_macropore_history_prefix_cache.f90',
        'src/adapter/mod_macropore_material_codec.f90',
        'src/runtime/mod_macropore_absorption_epoch.f90','tests/macro_complete01/science03_phase_state_probe.f90']]
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    exe=folder/'phase.exe';build=command([COMPILER,*flags,*sources,'-o',exe],folder)
    b=dict(recipe=build,source_sha256={p.relative_to(REPO).as_posix():sha(p) for p in sources},
        executable=str(exe),compiler_sha256=sha(COMPILER))
    (RAW/(opt+'-build.json')).write_text(json.dumps(b,indent=2)+'\n')
    assert build['returncode']==0,build
    b['executable_sha256']=sha(exe);(RAW/(opt+'-build.json')).write_text(json.dumps(b,indent=2)+'\n')
    fixture=PREVIOUS.parent/'water-supported-native'/(opt+'-geometry-state.bin')
    native=command([exe,fixture,PREVIOUS/(opt+'-fmr-input.txt'),folder],folder)
    result=dict(native=native,fixture=str(fixture),fixture_sha256=sha(fixture),input=str(PREVIOUS/(opt+'-fmr-input.txt')),
        input_sha256=sha(PREVIOUS/(opt+'-fmr-input.txt')),
        capsules={p.name:dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size) for p in folder.glob('*.bin')})
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(native['stdout'],native['stderr'],flush=True)
    assert native['returncode']==0 and 'NATIVE_PHASE_STATE_PASS' in native['stdout'],native

def legacy(opt):
    receipt=json.loads((REPO/'integration/macro-complete01/SCIENCE03_MATERIAL_CODEC_PRESERVATION.json').read_text())
    archive=REPO/'integration/macro-complete01'/receipt['archive'];assert sha(archive)==receipt['sha256']
    folder=Path(RES[opt]['path'])/'worker-science03-phase-state'/'legacy-reader';folder.mkdir(exist_ok=True)
    extracted=[]
    with zipfile.ZipFile(archive) as z:
        rows=json.loads(z.read('MANIFEST.json'))['files']
        for suffix in ('src/runtime/mod_macropore_continuation_state.f90','src/adapter/mod_macropore_material_codec.f90'):
            row=next(r for r in rows if r['path'].endswith(suffix))
            path=folder/Path(suffix).name;path.write_bytes(z.read(row['member']));assert sha(path)==row['sha256'];extracted.append(path)
    probe=folder/'legacy_reader.f90'
    probe.write_text('''program legacy_reader
 use iso_fortran_env,only:int64
 use mod_macropore_continuation_state
 use mod_macropore_material_codec
 implicit none
 integer(int64),allocatable::words(:)
 type(macropore_continuation_state_t)::state
 integer::n,u
 logical::ok
 character(2048)::path
 call get_command_argument(1,path)
 inquire(file=trim(path),size=n)
 allocate(words(n/8))
 open(newunit=u,file=trim(path),access='stream',form='unformatted',status='old',action='read')
 read(u)words
 close(u)
 call decode_macropore_material_words(words,state,ok)
 if(ok.or.state%ready().or.words(2)/=2)error stop 'legacy reader accepted schema2'
 print '(a)','LEGACY_SCHEMA2_REFUSAL_PASS'
end program
''')
    exe=folder/'legacy.exe';flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    build=command([COMPILER,*flags,*extracted,probe,'-o',exe],folder);assert build['returncode']==0,build
    native=json.loads((RAW/(opt+'-result.json')).read_text());runs=[]
    for label,row in native['capsules'].items():
        assert sha(row['path'])==row['sha256'];r=command([exe,row['path']],folder)
        assert r['returncode']==0 and 'LEGACY_SCHEMA2_REFUSAL_PASS' in r['stdout'],r
        runs.append(dict(capsule=label,native=r))
    result=dict(status='ACTUAL_ACCEPTED_SCHEMA1_SOURCE_READER_REFUSES_ALL_SCHEMA2_CAPSULES',archive_sha256=receipt['sha256'],
        build=build,runs=runs,executable=str(exe),executable_sha256=sha(exe),
        source_sha256={str(p):sha(p) for p in [*extracted,probe]})
    (RAW/(opt+'-legacy-reader.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'],len(runs),flush=True)

def regression(opt):
    import run_science03_material_codec as codec
    import run_science03_growing_exchange as growing
    begin=time.monotonic();codec.child(opt)
    out=RAW/'active-regression';out.mkdir(exist_ok=True)
    for kind in ('build','result'):
        shutil.copyfile(codec.RAW/(opt+'-'+kind+'.json'),out/(opt+'-codec-'+kind+'.json'))
    receipt=json.loads((REPO/'integration/macro-complete01/SCIENCE03_MATERIAL_CODEC_PRESERVATION.json').read_text())
    archive=REPO/'integration/macro-complete01'/receipt['archive'];assert sha(archive)==receipt['sha256']
    with zipfile.ZipFile(archive) as z:
        rows=json.loads(z.read('MANIFEST.json'))['files']
        current=json.loads((out/(opt+'-codec-result.json')).read_text())
        for name,row in current['fixtures'].items():
            old=next(r for r in rows if r['path']=='fixtures/'+opt+'/'+name)
            assert Path(row['path']).read_bytes()==z.read(old['member'])
    growing.RAW=out;growing.build(opt);growing.child(opt,32)
    old=json.loads((PREVIOUS.parent/'growing-exchange-native'/(opt+'-source32-result.json')).read_text())
    new=json.loads((out/(opt+'-source32-result.json')).read_text())
    assert all(old[k]==new[k] for k in ('values','work','birth_queries','cut_iterations','independent_real128'))
    result=dict(status='SCHEMA1_ENCODED_BYTES_AND_RETAINED_SOURCE32_VALUES_COUNTERS_REAL128_EXACT',
        seconds=time.monotonic()-begin)
    (out/(opt+'-summary.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'],flush=True)

def legacy_full(opt):
    receipt=json.loads((REPO/'integration/macro-complete01/SCIENCE03_COLD_MATERIAL_PRESERVATION.json').read_text())
    archive=REPO/'integration/macro-complete01'/receipt['archive'];assert sha(archive)==receipt['sha256']
    folder=Path(RES[opt]['path'])/'worker-science03-phase-state'/'legacy-reader';folder.mkdir(exist_ok=True)
    with zipfile.ZipFile(archive) as z:
        rows=json.loads(z.read('MANIFEST.json'))['files'];row=next(r for r in rows if r['path']=='native/'+opt+'.exe')
        assert 'archive' not in row
        exe=folder/'legacy-fmr.exe';exe.write_bytes(z.read(row['member']));assert sha(exe)==row['sha256']
    from run_science03_cold_material import RAW as COLD
    phase=json.loads((COLD/(opt+'-phase-carrier.json')).read_text());capsule=Path(phase['folder'])/'phase.bin'
    assert sha(capsule)==phase['capsule_sha256']
    r=command([exe,PREVIOUS/(opt+'-fmr-input.txt'),'reject',capsule,folder],folder)
    assert r['returncode']==0 and 'COLD_REFUSAL_PASS' in r['stdout'],r
    result=dict(status='ACTUAL_PRE_SCHEMA2_FMR_FILE_READER_REFUSES_NEW_INACTIVE_CAPSULE',native=r,
        archive_sha256=receipt['sha256'],executable=str(exe),executable_sha256=sha(exe),capsule_sha256=sha(capsule))
    (RAW/(opt+'-legacy-full-reader.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'],flush=True)

def point_regression(opt):
    import run_science03_material_exchange as point
    point.RAW=RAW/'point-regression';point.RAW.mkdir(exist_ok=True)
    point.child(opt)

if __name__=='__main__':
    mode=sys.argv[2] if len(sys.argv)>2 else 'child'
    dict(child=child,legacy=legacy,regression=regression,legacy_full=legacy_full,point=point_regression)[mode](sys.argv[1])
