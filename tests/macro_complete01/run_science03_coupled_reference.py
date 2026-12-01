"""Run independent Fortran controls; assess only their declared closed limit."""
import json
from pathlib import Path
import sys
from run_science03 import COMPILER, RECORD, command, sha
from run_science03_coupled_path import RAW


def run(opt):
    resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text())
    folder=Path(resources[opt]['path'])/'worker-science03-coupled-path-r1'
    folder.mkdir(exist_ok=False)
    source=Path(__file__).parent/'science03_coupled_reference.f90'
    executable=folder/'reference.exe'
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    compile_result=command([COMPILER,*flags,source.resolve(),'-o',executable],folder)
    (folder/'COMPILE.json').write_text(json.dumps(compile_result,indent=2))
    assert compile_result['returncode']==0,compile_result
    result=command([executable],folder)
    (folder/'RUN.json').write_text(json.dumps(result,indent=2))
    assert result['returncode']==0,result
    rows=[]
    for line in result['stdout'].splitlines():
        a=line.split()
        rows.append(dict(mode=int(a[0]),patches=int(a[1]),steps_per_event=int(a[2]),
                         matrix=float(a[3]),macro=float(a[4]),transfer=float(a[5])))
    report=dict(optimization=opt,flags=flags,source_sha256=sha(source),
                executable_sha256=sha(executable),seconds=result['seconds'],rows=rows)
    (RAW/('reference-'+opt+'.json')).write_text(json.dumps(report,indent=2))
    print(json.dumps(dict(opt=opt,cases=len(rows),seconds=result['seconds'])))


def assess():
    a,b=[json.loads((RAW/('reference-'+opt+'.json')).read_text()) for opt in ('O0','O2')]
    assert len(a['rows'])==len(b['rows'])==12
    differences=[abs(x[k]-y[k]) for x,y in zip(a['rows'],b['rows']) for k in ('matrix','macro','transfer')]
    assert max(differences)<2e-14
    qualification=json.loads((RECORD/'SCIENCE03_COUPLED_PATH_QUALIFICATION.json').read_text())
    comparisons=[]
    for target in qualification['nonlinear_refinement']:
        n=target['patches'];expected=target['refinements'][-1]['state']['matrix']
        selected=[x for x in a['rows'] if x['patches']==n]
        errors=[abs(x['matrix']-expected) for x in selected]
        assert errors[-1]<2e-10,(n,errors)
        comparisons.append(dict(patches=n,Python_adaptive_matrix=expected,Fortran_fixed_refinement_errors=errors))
    report=dict(scope='Independent fixed-step Fortran integration vs adaptive Python common-path owner. Manufactured constitutive law/prescribed contacts; not full SWAP O0/O2 qualification.',
                controls=[a,b],O0_O2_exact=a['rows']==b['rows'],O0_O2_max_difference=max(differences),comparisons=comparisons)
    (RECORD/'SCIENCE03_COUPLED_PATH_O0_O2.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(O0_O2_exact=report['O0_O2_exact'],comparisons=comparisons)))


if __name__=='__main__':
    if sys.argv[1]=='assess':assess()
    else:run(sys.argv[1])
