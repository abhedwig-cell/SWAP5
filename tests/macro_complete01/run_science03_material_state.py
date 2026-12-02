"""Native optional material state, genuine partial work, legacy regression."""
import json
from pathlib import Path
import subprocess
import sys
import time
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_water_supported_geometry import RAW as GEOMETRY

RAW=GEOMETRY.parent/'material-state-native';RAW.mkdir(exist_ok=True)
HERE=Path(__file__).parent
SOURCES=[REPO/'src/runtime/mod_macropore_continuation_state.f90',
    REPO/'src/process/macropore/mod_macropore_material_reference.f90',HERE/'science03_material_state_probe.f90']


def child(opt):
    begin=time.monotonic();folder=Path(RES[opt]['path'])/'worker-science03-material-state';folder.mkdir(exist_ok=True)
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    exe=folder/'native.exe';b=command([COMPILER,*flags,*SOURCES,'-o',exe],folder)
    build=dict(recipe=b,compiler_sha256=sha(COMPILER),source_sha256={str(p.relative_to(REPO)):sha(p) for p in SOURCES})
    (RAW/(opt+'-build.json')).write_text(json.dumps(build,indent=2)+'\n');assert b['returncode']==0,b
    checkpoint=GEOMETRY/(opt+'-geometry-state.bin')
    r=command([exe,checkpoint],folder);(RAW/(opt+'-native.json')).write_text(json.dumps(r,indent=2)+'\n')
    assert r['returncode']==0 and 'MATERIAL_STATE_OWNERSHIP_PASS' in r['stdout'],r
    fields=r['stdout'].split();assert list(map(int,fields[1:4]))==[25,6,12]
    result=dict(status='OPTIONAL_NATIVE_MATERIAL_HISTORY_OWNERSHIP_AND_PARTIAL_REFERENCE_REFUSAL_PASSED',
        optimization=opt,seconds=time.monotonic()-begin,checkpoint=str(checkpoint),checkpoint_sha256=sha(checkpoint),
        executable=str(exe),executable_sha256=sha(exe),source_sha256=build['source_sha256'],
        runner_sha256=sha(__file__),reported_fields=fields[1:],identity_and_shape_controls=25,
        genuine_partial_refusal=dict(cap=5,work=6,increment_candidate_unpublished=True,accepted_exact=True),
        retry=dict(work=12,direct_candidate_exact=True),
        scope='Native optional owned history and a fixed-capacity reference-only proposal over declared uniform patches added to actual S3WG0001 geometry. No hydraulic step, nonlinear birth feedback, production codec or full field qualification.',
        legacy_operator_refuses_new_law_state=True,runtime_default_behavior_changed=False,
        original_periods_launched=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','seconds','reported_fields')}))


if __name__=='__main__':
    if len(sys.argv)>2 and sys.argv[1]=='regression':
        import run_science03_supported_geometry_regression as regression
        regression.RAW=RAW;regression.child(sys.argv[2])
    elif len(sys.argv)==2:child(sys.argv[1])
    else:
        for label in ('ownership','regression'):
            for opt in ('O0','O2'):
                begin=time.monotonic();args=[sys.executable,'-B',__file__]
                args+=['regression',opt] if label=='regression' else [opt]
                r=subprocess.run(args,capture_output=True,text=True,timeout=20)
                (RAW/(opt+'-'+label+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,
                    stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
