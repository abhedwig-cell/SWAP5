"""Original water-held-open geometry and current native owner comparison."""
import json
from pathlib import Path
import subprocess
import sys
import time
from run_science03_geometry import RES,REFERENCE,RAW as BASE
from run_science03 import REPO,COMPILER,command,sha

RAW=BASE/'water-supported-native';RAW.mkdir(exist_ok=True)
HERE=Path(__file__).parent
TYPED=('src/runtime/mod_macropore_continuation_state.f90',
    'src/process/macropore/mod_ppa_wu05a5_top_partition.f90',
    'src/process/macropore/mod_ppa_wu05a5_multi_domain_process.f90',
    'src/process/macropore/mod_macropore_standard_storage.f90')


def child(opt):
    begin=time.monotonic();folder=Path(RES[opt]['path'])/'worker-science03-water-supported-native';folder.mkdir(exist_ok=True)
    objects=REFERENCE/'build/swap-obj';tt=REFERENCE/'build/ttutil-obj'
    original=Path(RES[opt]['path'])/'worker-science03-geometry-history-original-capacity/macropore.o'
    original_source=REFERENCE/'build/swap-selected/macropore.f90'
    probe=HERE/'science03_water_supported_geometry_probe.f90'
    flags=['-'+opt,'-ffree-line-length-none','-I'+str(folder),'-I'+str(objects),'-I'+str(tt),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    logs=[];typed=[]
    for path in [REPO/p for p in TYPED]+[probe]:
        obj=folder/(path.stem+'.o');r=command([COMPILER,*flags,'-c',path,'-o',obj],folder)
        logs.append(r);(RAW/(opt+'-build-log.json')).write_text(json.dumps(logs,indent=2)+'\n');assert r['returncode']==0,r
        typed.append(obj)
    pool=[p for p in sorted(objects.glob('*.o')) if p.name not in ('swap_main.o','macropore.o')]
    exe=folder/'probe.exe';r=command([COMPILER,'-o',exe,*typed,original,*pool,tt/'libttutil.a'],folder)
    logs.append(r);(RAW/(opt+'-build-log.json')).write_text(json.dumps(logs,indent=2)+'\n');assert r['returncode']==0,r
    build=dict(optimization=opt,compiler_sha256=sha(COMPILER),flags=flags,executable=str(exe),executable_sha256=sha(exe),
        original_macropore_object_sha256=sha(original),original_macropore_source_sha256=sha(original_source),
        typed_source_sha256={p:sha(REPO/p) for p in TYPED},probe_sha256=sha(probe),donor_objects_sha256={p.name:sha(p) for p in pool},
        scope='Original macropore/probe named O0/O2, typed components named O0/O2; unchanged original donor dependency pool is O2.')
    (RAW/(opt+'-build.json')).write_text(json.dumps(build,indent=2)+'\n')
    r=command([exe],folder);(RAW/(opt+'-native.json')).write_text(json.dumps(r,indent=2)+'\n');assert r['returncode']==0,r
    cases=[];controls=[]
    for line in r['stdout'].splitlines():
        t=line.split()
        if t[0]=='CASE':cases.append(dict(case=int(t[1]),work=int(t[2]),values=list(map(float,t[3:]))))
        elif t[0]=='CONTROL':controls.append(list(map(int,t[1:])))
        else:raise ValueError(line)
    warm=folder/'geometry-direct-next.bin';checkpoint=folder/'geometry-state.bin';cold=folder/'geometry-cold-next.bin'
    cold_run=command([exe,'cold',checkpoint,cold],folder)
    (RAW/(opt+'-cold-native.json')).write_text(json.dumps(cold_run,indent=2)+'\n');assert cold_run['returncode']==0,cold_run
    assert warm.read_bytes()==cold.read_bytes()
    negative={}
    for mode in ('foreign_header','foreign_shape','truncated','trailing'):
        data=checkpoint.read_bytes()
        if mode=='foreign_header':data=b'OTHER001'+data[8:]
        elif mode=='foreign_shape':data=data[:8]+(3).to_bytes(4,'little')+data[12:]
        elif mode=='truncated':data=data[:-8]
        else:data+=b'EXTRA'
        path=folder/(mode+'.bin');path.write_bytes(data)
        result=command([exe,'cold',path,folder/(mode+'-output.bin')],folder)
        (RAW/(opt+'-'+mode+'-native.json')).write_text(json.dumps(result,indent=2)+'\n')
        assert result['returncode']!=0 and not(folder/(mode+'-output.bin')).exists(),mode
        negative[mode]=True
    for name in ('geometry-state.bin','geometry-direct-next.bin','geometry-cold-next.bin'):
        (RAW/(opt+'-'+name)).write_bytes((folder/name).read_bytes())
    value=dict(status='SELECTED_NATIVE_WATER_SUPPORTED_GEOMETRY_AND_ORIGINAL_CAPACITY_COMPARISON_PASSED',optimization=opt,
        seconds=time.monotonic()-begin,cases=cases,controls=controls,source_sha256=sha(Path(__file__)),
        actual_component_fresh_process_stock_transfer_followup_exact=True,component_checkpoint_sha256=sha(checkpoint),
        followup_sha256=sha(warm),component_codec_negative_controls=negative,
        probe_sha256=sha(probe),typed_source_sha256=build['typed_source_sha256'],
        runtime_default_behavior_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(value,indent=2)+'\n');print(json.dumps(value))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
