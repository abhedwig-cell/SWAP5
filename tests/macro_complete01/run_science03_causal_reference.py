"""Independent O0/O2 explicit-time controls for the saturation-event reference."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from run_science03 import COMPILER,REPO,RECORD,SOURCES,command,sha
resources=json.loads((RECORD/'RESOURCE_PATHS.json').read_text())
RAW=Path(resources['O0']['path']).parent/'science03-moving-contact'

def run(opt):
    folder=Path(resources[opt]['path'])/'worker-science03-causal-euler';folder.mkdir(exist_ok=False)
    source=SOURCES/'science03_causal_euler.f90';executable=folder/'euler.exe';flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    result=command([COMPILER,*flags,source,'-o',executable],folder)
    (folder/'COMPILE.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    result=command([executable],folder);(folder/'RUN.json').write_text(json.dumps(result,indent=2));assert result['returncode']==0,result
    rows=[]
    for line in result['stdout'].splitlines():
        t=line.split();rows.append({'steps':int(t[1]),'event_time':float(t[2]),'matrix':float(t[3]),'macro':float(t[4]),'max_mass_error':float(t[5])})
    report={'optimization':opt,'flags':flags,'executable_sha256':sha(executable),'source_sha256':sha(source),'seconds':result['seconds'],'rows':rows}
    (RAW/('causal-'+opt+'.json')).write_text(json.dumps(report,indent=2));print(json.dumps({'opt':opt,'seconds':report['seconds'],'rows':len(rows)}))

def assess():
    a,b=[json.loads((RAW/('causal-'+v+'.json')).read_text()) for v in ('O0','O2')]
    expected=json.loads((RECORD/'SCIENCE03_CAUSAL_CONTACT_REFERENCE.json').read_text())
    assert a['rows']==b['rows']
    errors=[]
    for observed,python in zip(a['rows'],expected['independent_explicit_Euler']):
        error=max(abs(observed[k]-python[k]) for k in ('event_time','matrix','macro','max_mass_error'));assert error<2e-13;errors.append(error)
    report={'scope':'Independent explicit Euler evolution compared with the analytic saturation-time reference; not original Richards/Andelst or a production time-integrator qualification.','reference_controls':[a,b],'O0_O2_exact':True,'max_Fortran_Python_explicit_difference':max(errors),'analytic_event_time':expected['saturation_time_days'],'physical_endpoint_requires_new_temporal_residual':True}
    (RECORD/'SCIENCE03_CAUSAL_CONTACT_O0_O2.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'O0_O2_exact':True,'max_independent_difference':max(errors)}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['O0','O2','assess']);args=p.parse_args();assess() if args.action=='assess' else run(args.action)
