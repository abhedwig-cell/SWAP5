"""Independent compiled max-flux/common-geometry rising-wall controls."""
import json
from pathlib import Path
import sys
from run_science03 import COMPILER, RECORD, command, sha
from run_science03_coupled_path import RAW


def run(opt):
    resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text())
    folder=Path(resources[opt]['path'])/'worker-science03-cohort-darcy-reference';folder.mkdir(exist_ok=False)
    source=Path(__file__).parent/'science03_cohort_darcy_reference.f90';executable=folder/'reference.exe'
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    result=command([COMPILER,*flags,source.resolve(),'-o',executable],folder)
    (folder/'COMPILE.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    result=command([executable],folder)
    (folder/'RUN.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    rows=[]
    for line in result['stdout'].splitlines():
        a=line.split();rows.append(dict(steps=int(a[0]),level=float(a[1]),theta=float(a[2]),flux=float(a[3]),residual=float(a[4])))
    out=dict(optimization=opt,rows=rows,source_sha256=sha(source),executable_sha256=sha(executable),flags=flags,seconds=result['seconds'])
    (RAW/('cohort-darcy-reference-'+opt+'.json')).write_text(json.dumps(out,indent=2))
    print(json.dumps(dict(opt=opt,cases=len(rows),seconds=result['seconds'])))


def assess():
    a,b=[json.loads((RAW/('cohort-darcy-reference-'+v+'.json')).read_text()) for v in ('O0','O2')]
    assert a['rows']==b['rows']
    python=json.loads((RECORD/'SCIENCE03_COHORT_DARCY_QUALIFICATION.json').read_text())
    errors=[]
    for x,y in zip(a['rows'],python['refinement']):
        assert x['steps']==y['steps']
        error=abs(x['level']-y['level']);assert error<2e-11
        errors.append(error)
    report=dict(scope='Independent four-point Gauss age integral and bisection vs analytic age integral and bracketed interpolation for combined Darcy/Philip on a common rising wall. Constant conductance/linear retention only; not turning-wall or variable-K/full-original-model O0/O2.',
                O0_O2_exact=True,max_Python_Fortran_level_difference=max(errors),controls=[a,b])
    (RECORD/'SCIENCE03_COHORT_DARCY_O0_O2.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='controls'}))


if __name__=='__main__':
    if sys.argv[1]=='assess':assess()
    else:run(sys.argv[1])
