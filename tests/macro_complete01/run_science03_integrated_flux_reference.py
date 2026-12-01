"""Independent actual-native/real128 flux controls on the retained candidate."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from audit_science03_active_reference_error import gauss
from science03_common_contact import GAUSS
from run_science03_common_contact_reference import SOILS
from run_science03_geometry import RES
from run_science03_integrated_reference_candidate import RAW as PREVIOUS
from run_science03 import RECORD,COMPILER,command,sha

RAW=PREVIOUS.parent/'integrated-flux-reference';RAW.mkdir(exist_ok=True)


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-integrated-flux-reference';folder.mkdir(exist_ok=False)
    native=json.loads((SOILS/('soil-build-'+opt+'.json')).read_text());library=Path(native['library'])
    assert sha(library)==native['library_sha256']
    source=Path(__file__).with_name('science03_integrated_flux_reference.f90')
    exe=folder/'reference.exe';flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    row=command([COMPILER,*flags,source,library,'-o',exe],folder)
    receipt=dict(build=row,flags=flags,native=native,source_sha256=sha(source),compiler_sha256=sha(COMPILER),executable=str(exe))
    if row['returncode']==0:receipt['executable_sha256']=sha(exe)
    (RAW/(opt+'-build.json')).write_text(json.dumps(receipt,indent=2)+'\n');assert row['returncode']==0,row


def child(opt,n):
    begin=time.monotonic();case=json.loads((PREVIOUS/(opt+'-result.json')).read_text())
    assert case['status']=='SELECTED_REAL_ROOT_CERTIFIED_WATER_OWNER_NOT_ACCEPTED'
    candidate=case['candidate'];anchor=candidate['history']['anchor']
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    # Explicit native coefficient25 (Fortran numbering) from the accepted
    # reference-component identity, rather than a guessed theta deficit.
    identity=json.loads((PREVIOUS.parent/'reference-history'/(opt+'-final.bin')).read_bytes()[40:])['identity']
    nodes=GAUSS if n==8 else gauss(n)
    rows=[(anchor['time'],anchor['reference'],anchor['theta'],candidate['theta'],anchor['level'],candidate['macro']/.05,
           candidate['time']-anchor['time'],identity['gamma'],cal['smax'],cal['alpha'],cal['factor'],identity['normalized_range']),
          (n,len(anchor['cohorts']))]
    rows+=list(nodes);rows+=[tuple(frame.values()) for frame in anchor['cohorts']]
    # JSON serialization sorts field names in native payloads. The retained
    # result uses dataclass field order; name every original birth coordinate.
    keys=('begin','end','theta0','theta1','reference0','reference1','w0','dw','c0','dc','first','last','left','right')
    rows=rows[:2+len(nodes)]+[tuple(frame[k] for k in keys) for frame in anchor['cohorts']]
    input_path=RAW/(opt+'-'+str(n)+'-input.txt')
    input_path.write_text('\n'.join(' '.join(map(str,row)) for row in rows)+'\n')
    build_record=json.loads((RAW/(opt+'-build.json')).read_text())
    assert sha(build_record['executable'])==build_record['executable_sha256']
    env=dict(os.environ,PATH=str(Path(build_record['native']['library']).parent)+os.pathsep+str(COMPILER.parent)+os.pathsep+os.environ.get('PATH',''),PYTHONDONTWRITEBYTECODE='1')
    r=subprocess.run([build_record['executable'],str(input_path)],capture_output=True,text=True,env=env,timeout=20)
    result=dict(optimization=opt,order=n,returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin)
    (RAW/(opt+'-'+str(n)+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    assert r.returncode==0,result
    values=list(map(float,r.stdout.split()));assert len(values)==7 and values[-1]<=20000
    expected=(case['info']['integrated_exchange'],case['info']['integrated_boundary'],candidate['reference'])
    difference=max(abs(x-y) for x,y in zip(values[:3],expected))
    if n==8:assert difference<2e-14,(values,expected)
    result.update(values=values,max_difference_from_candidate=difference,source_candidate_sha256=sha(PREVIOUS/(opt+'-result.json')))
    (RAW/(opt+'-'+str(n)+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,order=n,seconds=result['seconds'],work=values[-1],difference=difference,matrix_defect=values[3],macro_defect=values[4])))


if __name__=='__main__':
    if len(sys.argv)==3:child(sys.argv[1],int(sys.argv[2]))
    else:
        for opt in ('O0','O2'):
            build(opt)
            for n in (8,16):
                t=time.monotonic()
                r=subprocess.run([sys.executable,'-B',__file__,opt,str(n)],capture_output=True,text=True,timeout=20)
                (RAW/(opt+'-'+str(n)+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
