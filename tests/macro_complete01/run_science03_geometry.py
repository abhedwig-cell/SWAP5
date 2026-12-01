"""Original full MACROSTATE ownership witness; no model period or physics edit."""
import json
from pathlib import Path
import sys
from run_science03 import COMPILER, RECORD, command, sha

RES=json.loads((RECORD/'RESOURCE_PATHS.json').read_text())
RAW=Path(RES['O2']['path']).parent/'science03-geometry-history'
REFERENCE=Path(RES['O2']['path'])/'original-worker-reference'

def run(opt,repaired=False):
    tag='repair' if repaired else 'original'
    folder=Path(RES[opt]['path'])/('worker-science03-geometry-history-'+tag+'-capacity')
    folder.mkdir(exist_ok=False)
    objects=REFERENCE/'build/swap-obj';tt=REFERENCE/'build/ttutil-obj'
    original=REFERENCE/'build/swap-selected/macropore.f90'
    probe=Path(__file__).with_name('science03_geometry_probe.f90').resolve()
    source=original
    if repaired:
        text=original.read_text(encoding='utf-8-sig')
        needle='                  AwlCorFac(ic)        = 0.d0'
        assert text.count(needle)==1
        source=folder/'macropore-repaired.f90'
        source.write_text(text.replace(needle,'! Shared geometric wall factor survives a domain-local event reset.'))
    flags=['-'+opt,'-ffree-line-length-none','-I'+str(objects),'-I'+str(tt)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    logs=[]
    for item,name in [(source,'macropore.o'),(probe,'probe.o')]:
        value=command([COMPILER,*flags,'-c',item,'-o',folder/name],folder)
        logs.append(value)
        (folder/'BUILD.json').write_text(json.dumps(logs,indent=2))
        assert value['returncode']==0,value
    pool=[p for p in sorted(objects.glob('*.o')) if p.name not in ('swap_main.o','macropore.o')]
    value=command([COMPILER,'-o',folder/'probe.exe',folder/'probe.o',folder/'macropore.o',*pool,tt/'libttutil.a'],folder)
    logs.append(value);(folder/'BUILD.json').write_text(json.dumps(logs,indent=2))
    assert value['returncode']==0,value
    value=command([folder/'probe.exe'],folder)
    (folder/'RUN.json').write_text(json.dumps(value,indent=2))
    assert value['returncode']==0,value
    rows=[[float(x) for x in line.split()] for line in value['stdout'].splitlines()]
    assert len(rows)==4
    for r in rows[:3]:
        assert abs(r[5]-(.9**.5))<1e-15 and abs(r[6]-.1)<1e-15 and abs(r[7]-.1)<1e-15
    assert abs(rows[0][1]-.405-rows[0][8])<5e-17
    assert rows[0][1]==rows[0][2]
    assert rows[1][1]==0 and rows[1][2]==(rows[0][2] if repaired else .405)
    assert rows[2][1]==rows[0][1] and rows[2][2]==0
    assert all(abs(a-b)<2e-17 for a,b in zip(rows[3][1:8],[.04,.04,.04,.04,.03,.05,.08]))
    report=dict(optimization=opt,scope='Full original MACROSTATE including MPVOLUME(2), with exactly one documented reset removed only for repair controls; one active cell, remaining fixed output-array slots inactive, two identical wet domains, swmbf=2. Named optimization applies to original macropore and probe; unchanged O2 donor dependency pool.',
                original_sha256=sha(original),compiled_source_sha256=sha(source),probe_sha256=sha(probe),executable_sha256=sha(folder/'probe.exe'),flags=flags,
                donor_pool={p.name:sha(p) for p in pool},rows=rows,run=value,build=logs,
                conclusion='MINIMAL_SHARED_GEOMETRY_RESET_REPAIR_QUALIFIED' if repaired else 'CONFIRMED_CROSS_DOMAIN_GEOMETRY_RESET_DEFECT',
                suppressed_reference_increment=rows[0][2]-rows[1][2])
    (RAW/(opt+'-'+tag+'-capacity.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('donor_pool','build','run')}))

if __name__=='__main__':run(sys.argv[1],len(sys.argv)>2 and sys.argv[2]=='repair')
