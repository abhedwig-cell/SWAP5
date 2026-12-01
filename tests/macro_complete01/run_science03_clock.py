"""Constant wet-wall experiment, original flags vs declared wet-contact history."""
import argparse
import json
import math
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from run_science03 import COMPILER,REPO,RECORD,SOURCES,OUTPUT,command,sha

def run(opt):
    resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text());root=Path(resources[opt]['path'])
    build=root/'worker-science03-clock';build.mkdir(exist_ok=False)
    source=build/'exchange.f90';source.write_bytes((root/'worker-science03-absorption-component-r1/ORIGINAL/exchange.f90').read_bytes())
    flags=['-'+opt,'-finit-local-zero','-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    executable=build/'clock.exe'
    result=command([COMPILER,*flags,SOURCES/'science03_absorption_fixture.f90',source,SOURCES/'science03_clock_probe.f90','-o',executable],build)
    (build/'COMPILE.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    result=command([executable],build);(build/'RUN.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    rows=[]
    for line in result['stdout'].splitlines():
        t=line.split();rows.append({'mode':int(t[1]),'steps':int(t[2]),'integrated_transfer_cm':float(t[3]),'final_age_days':float(t[4]),'end_flags_taken':int(t[5])})
    report={'optimization':opt,'flags':flags,'seconds':result['seconds'],'executable_sha256':sha(executable),'source_sha256':sha(source),'probe_sha256':sha(SOURCES/'science03_clock_probe.f90'),'rows':rows}
    (OUTPUT/('clock-'+opt+'.json')).write_text(json.dumps(report,indent=2));print(json.dumps({'opt':opt,'seconds':result['seconds'],'rows':len(rows)}))

def assess():
    controls=[json.loads((OUTPUT/('clock-'+v+'.json')).read_text()) for v in ('O0','O2')]
    assert controls[0]['rows']==controls[1]['rows']
    S=.2;q=.27;critical=(S/(2*q))**2;correct=q+S*S/(4*q)
    cycles=math.floor(1/critical);remaining=1-cycles*critical;reset_limit=cycles*S*math.sqrt(critical)+S*math.sqrt(remaining)
    rows=controls[0]['rows'];legacy=[r for r in rows if r['mode']==1];wet=[r for r in rows if r['mode']==2]
    assert all(r['final_age_days']==1 and r['end_flags_taken']==0 for r in wet)
    assert all(r['end_flags_taken']>0 and r['final_age_days']<.2 for r in legacy)
    assert abs(wet[-1]['integrated_transfer_cm']-correct)<2e-7
    assert legacy[-1]['integrated_transfer_cm']>correct+.2
    report={'scope':'Constant head/moisture and permanently wet wall reservoir experiment. Original ABSORPTION body supplies potential rates and flags; selected original scalar MACROSTATE clock/reference equations are copied explicitly. Not full MACROSTATE, no finite-water/native trajectory claim.','parameters':{'SorpAlfa':0,'SorpFacParl':1,'constant_sorptivity_wall_coefficient_cm_sqrt_day':S,'Darcy_rate_cm_day':q,'theta_s':.4,'theta_r':.05,'head':-11,'K':.25,'wall_length':1,'polygon_diameter':10,'MP_water_elevation':0,'external_reservoirs':'Macro resupply and matrix withdrawal each equal actual transfer; reservoirs hold h/theta/wet geometry fixed. Conservation alone cannot choose the history law.'},'original_source_controls':controls,'O0_O2_rows_exact':True,'continuous_wet_contact_reference':{'switch_age_days':critical,'analytic_integrated_transfer_cm':correct,'derivation':'Integral0..T max(S/(2sqrt(t)),q) dt; contact never disappears.','last_discrete_transfer':wet[-1]['integrated_transfer_cm']},'source_reset_model':{'formal_reset_cycle_age_days':critical,'formal_reset_cycle_limit_cm':reset_limit,'last_discrete_transfer':legacy[-1]['integrated_transfer_cm'],'last_age_days':legacy[-1]['final_age_days'],'last_resets':legacy[-1]['end_flags_taken']},'finding':'Original end-event flag becomes true when Darcy wins the maximum, even with permanently wet contact and no stock limiter. Clock resets and creates repeated Philip starts. This is different from elapsed time since first continuous wet contact as described in the manual. Alpha0 isolates that clock effect from nonlinear sorptivity-reference feedback.','scientific_disposition':'The original source defines a mechanism-selected sorption age; it is not automatically equivalent to wet-contact age. A history successor must choose and qualify clock AND theoretical-reference ownership together, not change only the event flag or average branch clocks.','limits':['Manufactured constant-alpha0 limit, not actual Andelst alpha.5 evolution','No assertion that mode2 alone is a complete correction for variable sorptivity or moving walls','No production state/native interpretation silently changed']}
    (RECORD/'SCIENCE03_CLOCK_CONTRACT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'O0_O2_exact':True,'continuous_contact_reference':correct,'legacy_transfer':legacy[-1]['integrated_transfer_cm'],'legacy_resets':legacy[-1]['end_flags_taken']}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['O0','O2','assess']);args=p.parse_args();assess() if args.action=='assess' else run(args.action)
