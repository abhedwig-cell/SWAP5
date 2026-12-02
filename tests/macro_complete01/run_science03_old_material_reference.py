"""Independent real128 old-wall material/time integral from the native history."""
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import time
from audit_science03_active_reference_error import gauss
from audit_science03_old_material_refinement import RAW as PREVIOUS
from run_science03_split_time_water import RAW as SOURCE
from run_science03_stable_retention_fit import RAW as BUILDS,StableSoil
from run_science03_geometry import RES
from run_science03 import COMPILER,command,sha

RAW=PREVIOUS.parent/'old-material-reference';RAW.mkdir(exist_ok=True)


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-old-material-reference';folder.mkdir(exist_ok=False)
    source=Path(__file__).with_name('science03_old_material_reference.f90');exe=folder/'reference.exe'
    flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    receipt=command([COMPILER,*flags,source,'-o',exe],folder);assert receipt['returncode']==0,receipt
    result=dict(build=receipt,flags=flags,source_sha256=sha(source),compiler_sha256=sha(COMPILER),executable=str(exe),executable_sha256=sha(exe))
    (RAW/(opt+'-build.json')).write_text(json.dumps(result,indent=2)+'\n')


def child(opt):
    begin=time.monotonic();previous=json.loads((PREVIOUS/(opt+'-16-result.json')).read_text())
    payload=(SOURCE/(opt+'-final.bin')).read_bytes();body=json.loads(payload[40:]);old=body['state'];history=old['history'];anchor=history['anchor'];identity=body['identity']['reference']
    c=StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1).coefficients()
    tau=previous['duration'];d0=.405-old['theta'];hbar=-(1-c[41]/(c[40]*d0)*__import__('math').log1p(c[40]*d0/c[41]))/c[40]
    growth=((.05+.001*(.5-hbar))*tau-.95*d0)/.05
    T1=sum(r['clock_at_fill'] for r in previous['envelopes'])/2;L=sum(r['clock_derivative'] for r in previous['envelopes'])/2
    source_nodes=identity['old_source_quadrature'];current=identity['quadrature'];material=gauss(16);rules=[gauss(8),gauss(12)]
    rows=[(old['time'],anchor['time'],identity['gamma'],.95,.405,identity['calibration']['smax'],identity['calibration']['alpha'],identity['normalized_range'],anchor['reference']),
        (tau,d0,old['macro']/.05,growth,T1,L,c[41],c[40],c[2],identity['calibration']['factor']),
        (len(anchor['cohorts']),len(history['future']),len(source_nodes),len(current),len(material),8,12)]
    keys=('begin','end','theta0','theta1','reference0','reference1','w0','dw','c0','dc','first','last','left','right')
    rows+=[tuple(b[k] for k in keys) for b in anchor['cohorts']]
    rows+=[tuple(b[k] for k in ('begin','end','theta0','theta1','left','right')) for b in history['future']]
    rows+=list(source_nodes)+list(current)+list(material)+list(rules[0])+list(rules[1])
    def number(x):return str(Decimal.from_float(x)) if isinstance(x,float) else str(x)
    path=RAW/(opt+'-input.txt');path.write_text('\n'.join(' '.join(number(x) for x in row) for row in rows)+'\n')
    receipt=json.loads((RAW/(opt+'-build.json')).read_text());assert sha(receipt['executable'])==receipt['executable_sha256']
    process=subprocess.run([receipt['executable'],str(path)],capture_output=True,text=True,timeout=20)
    result=dict(optimization=opt,seconds=time.monotonic()-begin,returncode=process.returncode,stdout=process.stdout,stderr=process.stderr,
        source_native_sha256=sha(SOURCE/(opt+'-final.bin')),source_sha256=sha(Path(__file__)),
        midpoint_clock_at_fill=T1,midpoint_clock_derivative=L,material_order=16,time_orders=[8,12],
        scope='Independent raw native prefix/future material reconstruction and real128 nonlinear birth-reference evaluation. The future clock is the fixed midpoint of the already bounded clock envelopes, not a replacement physical clock. Independent Ridders roots and material/time quadrature; no whole fill/native phase admission.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n');assert process.returncode==0,result
    values=list(map(float,process.stdout.split()));assert len(values)==5 and values[3]<=20000 and values[4]==144
    low,high=[r['integrals_cm']['8'] for r in previous['envelopes']]
    assert low<values[1]<high
    result.update(values=values,within_python_clock_envelope_integrals=True,
        difference_from_python_envelope_midpoint=values[1]-(low+high)/2,
        python_comparison_sha256=sha(PREVIOUS/(opt+'-16-result.json')))
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','seconds','values','difference_from_python_envelope_midpoint')}))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            build(opt);begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
