"""Native no-active-epoch closure/carrier qualification; no hydraulic phase solve."""
import json
import sys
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

if __name__=='__main__':child(sys.argv[1])
