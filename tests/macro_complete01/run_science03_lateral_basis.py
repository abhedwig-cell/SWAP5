"""Bounded real-interface conductivity-basis discriminator, no field run."""
import json
import math
from pathlib import Path
import sys
from run_science03_geometry import RES,REFERENCE
from run_science03 import RECORD,COMPILER,command,sha
from audit_science03_saturation_boundary import RAW


def run(opt,repaired):
    tag='intrinsic' if repaired else 'literal'
    folder=Path(RES[opt]['path'])/('worker-science03-lateral-basis-r1-'+tag)
    folder.mkdir(exist_ok=False)
    objects=REFERENCE/'build/swap-obj';tt=REFERENCE/'build/ttutil-obj'
    source=REFERENCE/'build/swap-selected/macrorate.f90'
    if repaired:
        text=source.read_text(encoding='utf-8-sig')
        begin=text.index('      subroutine ABSORPTION(')
        a,b=text[:begin],text[begin:]
        needle='                            K(ic) / DiPoCp(ic)**2'
        assert b.count(needle)==1
        b=b.replace(needle,'                            (K(ic)/FrArMtrx(ic)) / DiPoCp(ic)**2')
        needle='      use MOD_arrays,    only: macp, madm'
        assert b.count(needle)>=1
        b=b.replace(needle,'      use MOD_swap_mp, only: FrArMtrx\n'+needle,1)
        source=folder/'macrorate-intrinsic.f90';source.write_text(a+b)
    probe=Path(__file__).with_name('science03_lateral_basis_probe.f90').resolve()
    flags=['-'+opt,'-ffree-line-length-none','-I'+str(objects),'-I'+str(tt)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    logs=[]
    for path,name in ((source,'macrorate.o'),(probe,'probe.o')):
        row=command([COMPILER,*flags,'-c',path,'-o',folder/name],folder)
        logs.append(row);(folder/'BUILD.json').write_text(json.dumps(logs,indent=2));assert row['returncode']==0,row
    pool=[p for p in sorted(objects.glob('*.o')) if p.name not in ('swap_main.o','macropore.o','macrorate.o','MOD_MvG_functions.o')]
    hyd=Path(RES[opt]['path'])/'worker-science03-soil-certificate'
    macro=Path(RES[opt]['path'])/'worker-science03-geometry-history-original-capacity/macropore.o'
    linked=[folder/'probe.o',folder/'macrorate.o',macro,hyd/'probe.o',hyd/'hydraulics.o',*pool,tt/'libttutil.a']
    row=command([COMPILER,'-o',folder/'probe.exe',*linked],folder)
    logs.append(row);(folder/'BUILD.json').write_text(json.dumps(logs,indent=2));assert row['returncode']==0,row
    result=command([folder/'probe.exe'],folder)
    (folder/'RUN.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    rows=[dict(kind=x.split()[0],values=[float(v) for v in x.split()[1:]]) for x in result['stdout'].splitlines()]
    assert len(rows)==15
    assert all(math.isfinite(v) for row in rows for v in row['values'])
    record=dict(optimization=opt,repaired=repaired,rows=rows,run=result,build=logs,
        sources={str(p):sha(p) for p in (source,probe)},linked_objects={str(p):sha(p) for p in linked},
        executable_sha256=sha(folder/'probe.exe'),compiler_sha256=sha(COMPILER),flags=flags,
        scope='Actual complete ABSORPTION/SATFLOW bodies. SOILWATER K scaling and MACROINI CDarcy supplied by their explicit literal source definitions, not by running those hosts. No sorption: SorpMax=0 only in this discriminator. Pp=1, full cell contact, Hmp=.5, layers fixed1. Named probe/macrorate/macropore/MvG objects O0/O2; unchanged donor dependencies O2.')
    (RAW/(opt+'-lateral-'+tag+'.json')).write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,tag=tag,rows=rows)))


if __name__=='__main__':run(sys.argv[1],sys.argv[2]=='intrinsic')
