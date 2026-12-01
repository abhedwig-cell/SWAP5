"""Independent Fortran product integration and rate-collocation controls."""
import json
from pathlib import Path
import sys
from run_science03_newborn_mean import RAW
from run_science03 import COMPILER,RECORD,command,sha


def build(opt):
    resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text())
    folder=Path(resources[opt]['path'])/'worker-science03-newborn-reference';folder.mkdir(exist_ok=False)
    source=Path(__file__).with_name('science03_newborn_reference.f90').resolve()
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    result=command([COMPILER,*flags,source,'-o',folder/'probe.exe'],folder)
    (folder/'BUILD.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    metadata=dict(optimization=opt,source_sha256=sha(source),executable_sha256=sha(folder/'probe.exe'),flags=flags,executable=str(folder/'probe.exe'))
    (RAW/(opt+'-fortran-build.json')).write_text(json.dumps(metadata,indent=2)+'\n')
    print(json.dumps(metadata))


def run(opt,n,method,constant):
    metadata=json.loads((RAW/(opt+'-fortran-build.json')).read_text())
    native=Path(metadata['executable']);assert sha(native)==metadata['executable_sha256']
    calibration=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    theta0=json.loads((RAW/('O2-N16-variable.json')).read_text())['final']
    # Same immutable initial native theta as the Python owner; not its final theta.
    payload=(RAW/'O2-N16-variable.bin').read_bytes()
    theta0=json.loads(payload[40:])['identity']['theta0']
    result=command([native,str(n),str(method),'1' if constant else '0',str(calibration['smax']),str(calibration['alpha']),str(theta0)],native.parent)
    label=opt+'-F-N'+str(n)+'-M'+str(method)+'-'+('constant' if constant else 'variable')
    (RAW/(label+'-route.json')).write_text(json.dumps(result,indent=2)+'\n');assert result['returncode']==0,result
    values=[float(x) for x in result['stdout'].split()]
    report=dict(optimization=opt,n=n,method=method,constant=constant,values=values,seconds=result['seconds'],build=metadata)
    (RAW/(label+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='build'}))


def assess():
    rows=[json.loads(p.read_text()) for p in RAW.glob('O*-F-N*-M*-*.json') if not p.name.endswith('route.json')]
    def item(opt,n,method,constant):
        return next(r for r in rows if (r['optimization'],r['n'],r['method'],r['constant'])==(opt,n,method,constant))
    for r in rows:
        assert r['values']==item('O2' if r['optimization']=='O0' else 'O0',r['n'],r['method'],r['constant'])['values']
    differences=[]
    for constant in (False,True):
        p=json.loads((RAW/('O2-N64-'+('constant' if constant else 'variable')+'.json')).read_text())
        differences.append(abs(p['final']['level']-item('O2',64,1,constant)['values'][3]))
    assert max(differences)<2e-13
    pi=[item('O2',n,1,False)['values'][3] for n in (64,512,1024)]
    rate=[item('O2',n,2,False)['values'][3] for n in (1024,2048,4096)]
    rate_estimate=2*rate[-1]-rate[-2]
    pi_estimate=pi[-1]+(pi[-1]-pi[-2])/3
    assert abs(rate_estimate-pi_estimate)<1e-7
    errors=[abs(json.loads((RAW/('O2-N'+str(n)+'-variable.json')).read_text())['final']['level']-pi[-1]) for n in (16,32,64)]
    assert errors[0]>errors[1]>errors[2]
    report=dict(status='CAUSAL_NEWBORN_TWO_DISCRETIZATIONS_AND_NATIVE_BACKENDS_QUALIFIED_SELECTED',
                original_coefficients_source='SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json',
                native_cases_per_variant=len(rows)//2,o0_o2_exact_native_endpoint_rows=True,
                python_fortran_same_equation_max_difference=max(differences),
                integrated_levels_64_512_1024=pi,instantaneous_rate_levels_1024_2048_4096=rate,
                integrated_fine_level=pi[-1],python_16_32_64_errors_to_fine_discrete_reference=errors,
                integrated_second_order_extrapolation=pi_estimate,rate_first_order_extrapolation=rate_estimate,
                extrapolated_discretization_difference=abs(pi_estimate-rate_estimate),
                exact_constant_sp_level=item('O2',64,1,True)['values'][5],
                constant_sp_integrated512_error=abs(item('O2',512,1,True)['values'][3]-item('O2',512,1,True)['values'][5]),
                max_native_seconds=max(r['seconds'] for r in rows),route_cap=20,
                limitation='Fortran method1 independently implements the same integrated collocation equation. Method2 collocates instantaneous Abel rate and refines toward the same continuous limit. Extrapolations are numerical estimates, not validated continuous-time bounds or a full-profile root proof.',
                production_changed=False,original_periods_launched=0,canonical_admission=False,full_macro_goal_achieved=False)
    (RECORD/'SCIENCE03_NEWBORN_REFERENCE_QUALIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))


if __name__=='__main__':
    if sys.argv[1]=='build':build(sys.argv[2])
    elif sys.argv[1]=='assess':assess()
    else:run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]=='constant')
