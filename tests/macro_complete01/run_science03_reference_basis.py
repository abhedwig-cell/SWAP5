"""Native sorption coefficient/basis audit; no model period or production edit."""
import json
from pathlib import Path
import sys
from run_science03_geometry import RAW as BASE,RES,REFERENCE
from run_science03 import COMPILER,command,sha,RECORD

RAW=BASE/'reference-basis';RAW.mkdir(exist_ok=True)


def run(opt,normalized=False):
    tag='normalized' if normalized else 'original'
    folder=Path(RES[opt]['path'])/('worker-science03-reference-basis-r1'+('-normalized' if normalized else ''))
    folder.mkdir(exist_ok=False)
    objects=REFERENCE/'build/swap-obj';tt=REFERENCE/'build/ttutil-obj'
    flags=['-'+opt,'-ffree-line-length-none','-I'+str(objects),'-I'+str(tt)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    logs=[];sources=[REFERENCE/'build/swap-selected/macrorate.f90',REFERENCE/'build/swap-selected/watstor.f90',Path(__file__).with_name('science03_reference_basis_probe.f90').resolve()]
    for source,name in zip(sources,['macrorate.o','watstor.o','probe.o']):
        value=command([COMPILER,*flags,'-c',source,'-o',folder/name],folder)
        logs.append(value);(folder/'BUILD.json').write_text(json.dumps(logs,indent=2));assert value['returncode']==0,value
    pool=[p for p in sorted(objects.glob('*.o')) if p.name not in ('swap_main.o','macropore.o','macrorate.o','watstor.o','MOD_MvG_functions.o')]
    hyd=Path(RES[opt]['path'])/'worker-science03-soil-certificate'
    macro=Path(RES[opt]['path'])/'worker-science03-geometry-history-original-capacity/macropore.o'
    if normalized:
        original=REFERENCE/'build/swap-selected/macropore.f90'
        text=original.read_text(encoding='utf-8-sig')
        needle='* SorpDmCp(id,ic)   * (dsqrt(Time+DT)-dsqrt(Time))'
        assert text.count(needle)==1
        patched=folder/'macropore-normalized.f90'
        patched.write_text(text.replace(needle,needle+' / FrArMtrx(ic)'))
        value=command([COMPILER,*flags,'-c',patched,'-o',folder/'macropore.o'],folder)
        logs.append(value);(folder/'BUILD.json').write_text(json.dumps(logs,indent=2));assert value['returncode']==0,value
        macro=folder/'macropore.o';sources.append(patched)
    linked=[folder/'probe.o',folder/'macrorate.o',folder/'watstor.o',macro,hyd/'probe.o',hyd/'hydraulics.o',*pool,tt/'libttutil.a']
    value=command([COMPILER,'-o',folder/'probe.exe',*linked],folder)
    logs.append(value);(folder/'BUILD.json').write_text(json.dumps(logs,indent=2));assert value['returncode']==0,value
    value=command([folder/'probe.exe'],folder)
    (folder/'RUN.json').write_text(json.dumps(value,indent=2));assert value['returncode']==0,value
    rows=[dict(kind=line.split()[0],values=[float(x) for x in line.split()[1:]]) for line in value['stdout'].splitlines()]
    assert len(rows)==11
    report=dict(optimization=opt,normalized=normalized,scope='Full original PARLANGE/ABSORPTION/MACROSTATE/WATSTOR interfaces, original or explicit one-line reference-basis repair. Eight original soil/coefficient rows; three declared pure-absorption basis controls with alpha0, fixed initial pore volume. Named modules/probe O0/O2, unchanged O2 donor dependencies. Host stock update is explicit in the driver; no field run.',
                flags=flags,sources={str(p):sha(p) for p in sources},linked_objects={str(p):sha(p) for p in linked},
                executable_sha256=sha(folder/'probe.exe'),rows=rows,run=value,build=logs)
    (RAW/(opt+'-'+tag+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('linked_objects','build','run','sources','flags')}))


def assess():
    original=[json.loads((RAW/(opt+'.json')).read_text()) for opt in ('O0','O2')]
    normalized=[json.loads((RAW/(opt+'-normalized.json')).read_text()) for opt in ('O0','O2')]
    assert original[0]['rows']==original[1]['rows'] and normalized[0]['rows']==normalized[1]['rows']
    parlange=[r['values'] for r in original[0]['rows'] if r['kind']=='P']
    assert parlange==[r['values'] for r in normalized[0]['rows'] if r['kind']=='P']
    assert all(r[1]>0 and 0<r[2]<1 for r in parlange)
    assert abs(parlange[1][1]/parlange[0][1]-(3.08**.5))<2e-15
    assert abs(parlange[7][1]/parlange[6][1]-((10/1.37)**.5))<2e-15
    old=[r['values'] for r in original[0]['rows'] if r['kind']=='B']
    new=[r['values'] for r in normalized[0]['rows'] if r['kind']=='B']
    controls=[]
    for a,b in zip(old,new):
        _,f,water,stored,theta,history,wet1,wet2,macro,age1,age2=a
        assert abs(water-stored)<5e-17 and abs(theta-water/f)<5e-17 and abs(history-water)<5e-17
        assert b[:5]==a[:5] and b[6:]==a[6:]
        assert abs(b[5]-theta)<5e-17
        assert wet1==wet2==1 and age1==age2==1.01 and abs(.25-macro-water)<5e-17
        controls.append(dict(matrix_fraction=f,actual_exchange_cm=water,actual_matrix_theta_gain=theta,
                             original_theoretical_theta_gain=history,corrected_theoretical_theta_gain=b[5],
                             original_relative_underestimate=1-history/theta))
    report=dict(status='ORIGINAL_REFERENCE_BASIS_DEFECT_AND_ONE_LINE_REPAIR_QUALIFIED_NATIVE',
                contract='SCIENCE03_REFERENCE_BASIS_CONTRACT.json',scope=normalized[0]['scope'],
                original_parlange=[dict(layer=int(r[0]),smax=r[1],alpha=r[2],factor=r[3]) for r in parlange],
                controls=controls,o0_o2_exact=True,actual_exchange_and_water_stocks_unchanged=True,
                original_intrinsic_parlange_unchanged=True,coefficient_sqrt_K_scaling_controls_pass=True,
                max_execution_seconds=max(x['run']['seconds'] for x in original+normalized),route_cap=20,
                retained_invalid_pilot='Initial driver reversed PARLANGE arguments and treated ABSORPTION step amounts as rates. Its source, executables and raw outputs are retained as invalid harness evidence; corrected original/normalized controls alone support the findings.',
                scientific_limit='Single-cell pure-absorption alpha0 reference-basis identity; does not validate multi-domain closure, full physical calibration or original field trajectory.',
                production_changed=False,original_periods_launched=0,canonical_admission=False,full_macro_goal_achieved=False)
    (RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))


if __name__=='__main__':assess() if sys.argv[1]=='assess' else run(sys.argv[1],len(sys.argv)>2 and sys.argv[2]=='normalized')
