"""Compile independent analytic controls O0/O2 and compare actual history state."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from run_science03 import COMPILER,REPO,RECORD,SOURCES,command,sha
from run_science03_memory import RAW,problem,analytic,Parameters
from science03_contact_memory import restore

def run(opt):
    resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text())
    folder=Path(resources[opt]['path'])/'worker-science03-memory-reference-r1';folder.mkdir(exist_ok=False)
    executable=folder/'memory_reference.exe';flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    source=SOURCES/'science03_memory_reference.f90'
    result=command([COMPILER,*flags,source,'-o',executable],folder)
    (folder/'COMPILE.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    result=command([executable],folder);(folder/'RUN.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    rows=[]
    for line in result['stdout'].splitlines():
        t=line.split();rows.append({'case':t[0],'patches':int(t[1]),'amount':float(t[2]),'theoretical':float(t[3]),'mean_age':float(t[4])})
    out={'optimization':opt,'flags':flags,'executable_sha256':sha(executable),'source_sha256':sha(source),'seconds':result['seconds'],'rows':rows}
    target=RAW/('reference-'+opt+'.json')
    initial=RAW/('reference-'+opt+'-initial18.json')
    if target.exists() and not initial.exists():initial.write_bytes(target.read_bytes())
    target.write_text(json.dumps(out,indent=2));print(json.dumps({'opt':opt,'seconds':out['seconds'],'rows':len(rows)}))

def assess():
    a,b=[json.loads((RAW/('reference-'+v+'.json')).read_text()) for v in ('O0','O2')]
    difference=max(abs(x[k]-y[k]) for x,y in zip(a['rows'],b['rows']) for k in ('amount','theoretical','mean_age'))
    assert difference<2e-14
    comparisons=[]
    for row in a['rows']:
        kind,n=row['case'],row['patches']
        if kind=='VARIABLE':
            expected=analytic(Parameters(),theta_sqrt_rate=.01)
            error=abs(row['amount']-expected);assert error<1e-13
            comparisons.append({'case':kind,'reference_difference':error});continue
        layout=problem(n,{'WET':'wetting','WETMAX':'wetting','DRY':'drying','PULSE':'pulse'}.get(kind,'fixed'))
        if kind=='ALPHA0':
            from dataclasses import replace
            layout=replace(layout,parameters=replace(layout.parameters,alpha=0.0,smax=.5))
        path={'FIXED':'fixed-64/final.bin','PULSE':'warm-final.bin','DARCY':'darcy-unlimited/final.bin','MAX':'max-nonlinear/final.bin','ALPHA0':'alpha0-max/final.bin'}.get(kind)
        if kind in ('WET','DRY'):path=('wetting' if kind=='WET' else 'drying')+'-'+str(n)+'/final.bin'
        if kind=='WETMAX':path='wetting-max-'+str(n)+'/final.bin'
        state=restore((RAW/path).read_bytes(),layout)
        value=state.cumulative_exchange_potential_cm if kind=='WETMAX' else state.cumulative_actual_cm
        errors={'amount':abs(row['amount']-value),'theoretical':abs(row['theoretical']-state.cumulative_theoretical_cm),'mean_age':abs(row['mean_age']-sum(w.weight*s.age for w,s in zip(layout.walls,state.patches)))}
        assert max(errors.values())<2e-13,(kind,n,errors)
        comparisons.append({'case':kind,'patches':n,'errors':errors})
    report={'scope':'Independent analytic-integral Fortran controls, not a Fortran implementation of the Python transaction/native component or a full SWAP O0/O2 model qualification.','reference_controls':[a,b],'O0_O2_max_difference':difference,'O0_O2_rows_exact':a['rows']==b['rows'],'history_comparisons':comparisons}
    (RECORD/'SCIENCE03_MOVING_CONTACT_O0_O2.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'O0_O2_difference':difference,'cases':len(comparisons),'max_component_difference':max((max(x['errors'].values()) for x in comparisons if 'errors' in x),default=0)}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['O0','O2','assess']);args=p.parse_args();assess() if args.action=='assess' else run(args.action)
