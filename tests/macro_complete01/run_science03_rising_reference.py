"""Independent compiled continuum-front controls against analytic solution."""
import json
from pathlib import Path
import sys
from run_science03 import COMPILER, RECORD, command, sha
from run_science03_coupled_path import RAW


def run(opt):
    resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text())
    folder=Path(resources[opt]['path'])/'worker-science03-rising-abel';folder.mkdir(exist_ok=False)
    source=Path(__file__).parent/'science03_rising_abel_reference.f90'
    executable=folder/'reference.exe'
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    result=command([COMPILER,*flags,source.resolve(),'-o',executable],folder)
    (folder/'COMPILE.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    result=command([executable],folder)
    (folder/'RUN.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    rows=[]
    for line in result['stdout'].splitlines():
        a=line.split();rows.append(dict(steps=int(a[0]),level=float(a[1]),analytic=float(a[2]),error=float(a[3]),macro=float(a[4]),matrix_gain=float(a[5])))
    out=dict(optimization=opt,rows=rows,source_sha256=sha(source),executable_sha256=sha(executable),flags=flags,seconds=result['seconds'])
    (RAW/('rising-reference-'+opt+'.json')).write_text(json.dumps(out,indent=2))
    print(json.dumps(dict(opt=opt,cases=len(rows),seconds=result['seconds'])))


def assess():
    a,b=[json.loads((RAW/('rising-reference-'+v+'.json')).read_text()) for v in ('O0','O2')]
    assert a['rows']==b['rows']
    python=json.loads((RECORD/'SCIENCE03_RISING_ABEL_QUALIFICATION.json').read_text())
    difference=max(abs(x['level']-y['level']) for x,y in zip(a['rows'],python['refinement']))
    assert difference<2e-14
    report=dict(scope='Independent compiled rising-wall Volterra reference, alpha0 and zero Darcy. Not full SWAP O0/O2.',
                O0_O2_exact=True,max_Python_Fortran_level_difference=difference,controls=[a,b])
    (RECORD/'SCIENCE03_RISING_ABEL_O0_O2.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(O0_O2_exact=True,max_Python_Fortran_level_difference=difference)))


if __name__=='__main__':
    if sys.argv[1]=='assess':assess()
    else:run(sys.argv[1])
