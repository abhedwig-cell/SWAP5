"""Compile actual original hydraulic module O0/O2; no model period."""
import json
from pathlib import Path
import sys
from run_science03 import COMPILER, RECORD, command, sha
from run_science03_coupled_path import RAW


def run(opt,folder_name='worker-science03-soil-native',output=RAW):
    resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text())
    reference=Path(resources['O2']['path'])/'original-worker-reference'
    objects=reference/'build/swap-obj';tt=reference/'build/ttutil-obj'
    folder=Path(resources[opt]['path'])/folder_name
    folder.mkdir(exist_ok=False)
    original=reference/'build/swap-selected/MOD_MvG_functions.f90'
    probe=Path(__file__).parent/'science03_soil_probe.f90'
    flags=['-'+opt,'-ffree-line-length-none','-I'+str(objects),'-I'+str(tt)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    logs=[]
    for source,name in [(original,'hydraulics.o'),(probe.resolve(),'probe.o')]:
        result=command([COMPILER,*flags,'-c',source,'-o',folder/name],folder)
        logs.append(result)
        if result['returncode']:break
    else:
        pool=[p for p in sorted(objects.glob('*.o')) if p.name not in ('swap_main.o','MOD_MvG_functions.o')]
        result=command([COMPILER,'-shared','-o',folder/'soil.dll',folder/'probe.o',folder/'hydraulics.o',*pool,tt/'libttutil.a'],folder)
        logs.append(result)
    (folder/'BUILD.json').write_text(json.dumps(logs,indent=2))
    assert all(x['returncode']==0 for x in logs),logs[-1]
    report=dict(optimization=opt,scope='Actual original MOD_MvG functions recompiled with named optimization; unchanged original O2 donor dependency pool, not whole-model O0/O2.',
                original_source_sha256=sha(original),probe_sha256=sha(probe),library_sha256=sha(folder/'soil.dll'),
                pool={p.name:sha(p) for p in pool},flags=flags,library=str(folder/'soil.dll'))
    (output/('soil-build-'+opt+'.json')).write_text(json.dumps(report,indent=2))
    print(json.dumps({k:v for k,v in report.items() if k not in ('pool','flags')}))


if __name__=='__main__':run(sys.argv[1])
