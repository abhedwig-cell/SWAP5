"""Independent quadratic/event Fortran controls vs the stock/history owner."""
import json
from pathlib import Path
import sys
from run_science03 import COMPILER,RECORD,command,sha
from run_science03_saturation_event import RAW
from science03_contact_memory import Parameters,_sorption_integral


def run(opt):
    resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text())
    folder=Path(resources[opt]['path'])/'worker-science03-saturation-reference';folder.mkdir(exist_ok=False)
    source=Path(__file__).parent/'science03_saturation_reference.f90';executable=folder/'reference.exe'
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    result=command([COMPILER,*flags,source.resolve(),'-o',executable],folder)
    (folder/'COMPILE.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    result=command([executable],folder)
    (folder/'RUN.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    paths=[];left=[]
    for line in result['stdout'].splitlines():
        x=line.split()
        if x[0]=='PATH':paths.append(dict(mode=int(x[1]),steps=int(x[2]),matrix=float(x[3]),level=float(x[4]),boundary=float(x[5]),event=float(x[6]),mass_error=float(x[7])))
        else:left.append(dict(alpha=float(x[2]),u0=float(x[3]),integral=float(x[4])))
    report=dict(optimization=opt,paths=paths,left_limits=left,flags=flags,source_sha256=sha(source),executable_sha256=sha(executable),seconds=result['seconds'])
    (RAW/('reference-'+opt+'.json')).write_text(json.dumps(report,indent=2))
    print(json.dumps(dict(opt=opt,paths=len(paths),left_limits=len(left),seconds=result['seconds'])))


def assess():
    a,b=[json.loads((RAW/('reference-'+opt+'.json')).read_text()) for opt in ('O0','O2')]
    assert a['paths']==b['paths'] and a['left_limits']==b['left_limits']
    report=json.loads((RECORD/'SCIENCE03_SATURATION_EVENT_QUALIFICATION.json').read_text())
    errors=[]
    for row in a['paths']:
        if row['mode']==1:
            target=next(x for x in report['boundary_refinement'] if x['steps']==row['steps'])
            errors.append(abs(row['event']-target['event_time']))
        elif row['steps']>=16:
            target=next(x for x in report['Darcy_refinement'] if x['steps']==row['steps'])
            errors.extend([abs(row['event']-target['event_time']),abs(row['level']-target['level'])])
        assert row['mass_error']<2e-14
    assert max(errors)<2e-11
    left_errors=[]
    from dataclasses import replace
    for row in a['left_limits']:
        p=Parameters(alpha=row['alpha'])
        value=_sorption_integral(row['u0'],1.,p,.1,p.theta_s,left_limit=True)
        left_errors.append(abs(value-row['integral']))
        assert _sorption_integral(row['u0'],1.,p,.1,p.theta_s)==0.
    assert max(left_errors)<2e-14
    resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text())
    x,y=[Path(resources[v]['path'])/'worker-science03-saturation-reference' for v in ('O0','O2')]
    files=list(x.glob('event-*.bin'));assert len(files)==24
    assert all(f.read_bytes()==(y/f.name).read_bytes() for f in files)
    output=dict(scope='Independent Fortran quadratic/event controls for boundary-only and Darcy-only saturation, plus exact sorption left-limit controls. Whole variable-sorptivity history/event implementation remains Python; no full SWAP O0/O2 claim.',
                O0_O2_exact=True,all_24_native_payloads_exact=True,all_cold_continuations_exact=True,
                max_owner_reference_difference=max(errors),max_left_limit_difference=max(left_errors),controls=[a,b])
    (RECORD/'SCIENCE03_SATURATION_EVENT_O0_O2.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({k:v for k,v in output.items() if k!='controls'}))


if __name__=='__main__':
    if sys.argv[1]=='assess':assess()
    else:run(sys.argv[1])
