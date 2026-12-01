"""Independent compiled variable-alpha moving-cohort quadrature and root control."""
import json
from pathlib import Path
import sys
from run_science03 import COMPILER, RECORD, command, sha
from run_science03_coupled_path import RAW


def run(opt):
    resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text())
    folder=Path(resources[opt]['path'])/'worker-science03-cohort-reference';folder.mkdir(exist_ok=False)
    source=Path(__file__).parent/'science03_cohort_reference.f90';executable=folder/'reference.exe'
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    result=command([COMPILER,*flags,source.resolve(),'-o',executable],folder)
    (folder/'COMPILE.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    result=command([executable],folder)
    (folder/'RUN.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    rows=[]
    for line in result['stdout'].splitlines():
        a=line.split();rows.append(dict(mode=int(a[0]),steps=int(a[1]),alpha=float(a[2]),level=float(a[3]),theta=float(a[4]),matrix_gain=float(a[5]),max_residual=float(a[6])))
    out=dict(optimization=opt,rows=rows,source_sha256=sha(source),executable_sha256=sha(executable),flags=flags,seconds=result['seconds'])
    (RAW/('cohort-reference-'+opt+'.json')).write_text(json.dumps(out,indent=2))
    print(json.dumps(dict(opt=opt,cases=len(rows),seconds=result['seconds'])))


def assess():
    a,b=[json.loads((RAW/('cohort-reference-'+v+'.json')).read_text()) for v in ('O0','O2')]
    maximum=max(abs(x[k]-y[k]) for x,y in zip(a['rows'],b['rows']) for k in ('level','theta','matrix_gain'))
    assert maximum<2e-14
    differences=[]
    for alpha in (.25,.5,1.):
        p=json.loads((RECORD/('SCIENCE03_RISING_COHORT_ALPHA'+str(alpha)+'.json')).read_text())
        py=p['variable_alpha_refinement'][0]['refinement']
        fort=[x for x in a['rows'] if x['alpha']==alpha]
        assert len(py)==len(fort)==6
        for x,y in zip(py,fort):
            assert x['steps']==y['steps']
            error=abs(x['level']-y['level']);assert error<2e-11
            differences.append(dict(alpha=alpha,steps=x['steps'],level_difference=error))
    report=dict(scope='Independent Fortran four-point Gauss quadrature and bisection vs analytic age integral and bracketed interpolation in Python, for declared variable-alpha rising-cohort temporal law. Not an independent physical oracle or full original-model qualification.',
                O0_O2_exact=a['rows']==b['rows'],O0_O2_max_stock_difference=maximum,controls=[a,b],comparisons=differences,
                max_Python_Fortran_level_difference=max(x['level_difference'] for x in differences))
    (RECORD/'SCIENCE03_RISING_COHORT_O0_O2.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('controls','comparisons')}))


if __name__=='__main__':
    if sys.argv[1]=='assess':assess()
    else:run(sys.argv[1])
