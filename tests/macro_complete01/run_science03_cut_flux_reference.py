"""Independent native/real128 cut-aware controls at the accepted endpoint."""
from decimal import Decimal
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from science03_common_contact import GAUSS
from audit_science03_active_reference_error import gauss
from run_science03_cut_aware_water import RAW as PREVIOUS
from run_science03_common_contact_reference import SOILS
from run_science03_geometry import RES
from run_science03 import COMPILER,command,sha

RAW=PREVIOUS.parent/'cut-flux-reference';RAW.mkdir(exist_ok=True)


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-cut-flux-reference';folder.mkdir(exist_ok=False)
    native=json.loads((SOILS/('soil-build-'+opt+'.json')).read_text());library=Path(native['library'])
    assert sha(library)==native['library_sha256']
    source=Path(__file__).with_name('science03_cut_flux_reference.f90');exe=folder/'reference.exe'
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    row=command([COMPILER,*flags,source,library,'-o',exe],folder)
    result=dict(build=row,flags=flags,native=native,source_sha256=sha(source),compiler_sha256=sha(COMPILER),executable=str(exe))
    if row['returncode']==0:result['executable_sha256']=sha(exe)
    (RAW/(opt+'-build.json')).write_text(json.dumps(result,indent=2)+'\n');assert row['returncode']==0,row


def child(opt,n,panel):
    begin=time.monotonic();case=json.loads((PREVIOUS/(opt+'-result.json')).read_text());s=case['state'];a=s['history']['anchor']
    payload=(PREVIOUS/(opt+'-final.bin')).read_bytes();identity=json.loads(payload[40:])['identity']['reference']
    cal=identity['calibration'];source_nodes=identity['old_source_quadrature'];new_nodes=identity['quadrature']
    phi_nodes=GAUSS;time_nodes=GAUSS if n==8 else gauss(n)
    rows=[(a['time'],a['reference'],a['theta'],s['theta'],a['level'],s['history']['future'][0]['right'],s['time']-a['time'],
           identity['gamma'],cal['smax'],cal['alpha'],cal['factor'],identity['normalized_range']),
          (.405,.95,.05,.05,.001,.5,.12,a['matrix'],s['matrix'],a['macro'],s['macro']),
          (len(a['cohorts']),len(source_nodes),len(new_nodes),len(phi_nodes),len(time_nodes))]
    keys=('begin','end','theta0','theta1','reference0','reference1','w0','dw','c0','dc','first','last','left','right')
    rows+=[tuple(frame[k] for k in keys) for frame in a['cohorts']]
    rows+=list(source_nodes)+list(new_nodes)+list(phi_nodes)+list(time_nodes)
    def format_number(x):return str(Decimal.from_float(x)) if isinstance(x,float) else str(x)
    label=opt+'-'+str(n)+'-'+str(panel);path=RAW/(label+'-input.txt')
    path.write_text('\n'.join(' '.join(format_number(x) for x in row) for row in rows)+'\n')
    receipt=json.loads((RAW/(opt+'-build.json')).read_text());assert sha(receipt['executable'])==receipt['executable_sha256']
    env=dict(os.environ,PATH=str(Path(receipt['native']['library']).parent)+os.pathsep+str(COMPILER.parent)+os.pathsep+os.environ.get('PATH',''),PYTHONDONTWRITEBYTECODE='1')
    r=subprocess.run([receipt['executable'],str(path),str(panel)],capture_output=True,text=True,env=env,timeout=20)
    result=dict(optimization=opt,time_order=n,wall_order=8,panel=panel,returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin)
    (RAW/(label+'-result.json')).write_text(json.dumps(result,indent=2)+'\n');assert r.returncode==0,result
    values=list(map(float,r.stdout.split()));assert len(values)==7 and values[-1]<=20000
    result.update(values=values,source_water_native_sha256=sha(PREVIOUS/(opt+'-final.bin')),
        scope='Independent Fortran real128 old/new wall splitting, numerical event root and original native inverse; fixed accepted endpoint only, not a second water solve.')
    if panel==-1:
        expected=(case['info']['integrated_exchange'],case['info']['integrated_boundary'],s['reference'])
        difference=max(abs(x-y) for x,y in zip(values[1:4],expected))
        assert difference<2e-14 and max(abs(values[4]),abs(values[5]))<2e-14,(values,expected)
        result['max_physical_difference']=difference
    (RAW/(label+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,time_order=n,panel=panel,seconds=result['seconds'],work=values[-1],exchange=values[1],matrix_defect=values[4])))


if __name__=='__main__':
    if len(sys.argv)==4:child(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
    else:
        for opt in ('O0','O2'):
            build(opt)
            for n,panel in ((8,-1),(16,0),(16,1)):
                t=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(n),str(panel)],capture_output=True,text=True,timeout=20)
                (RAW/(opt+'-'+str(n)+'-'+str(panel)+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
