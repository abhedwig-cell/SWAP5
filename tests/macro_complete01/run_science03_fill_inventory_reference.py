"""Independent real128 bound integrals and inventories for the actual own root.

Old nonlinear birth clocks are reconstructed from raw native history. New
clock curves are certified derivative bounds supplied as parameters; no Python
flux values or contact roots enter either native reference calculation.
"""
from decimal import Decimal
import json
import math
from pathlib import Path
import subprocess
import sys
import time
from audit_science03_active_reference_error import gauss
from run_science03_partition_root import RAW as ROOT
from run_science03_split_time_water import RAW as SOURCE
from run_science03_stable_retention_fit import RAW as BUILDS,StableSoil
from run_science03_geometry import RES
from run_science03 import COMPILER,command,sha

RAW=ROOT.parent/'fill-inventory-reference';RAW.mkdir(exist_ok=True)


def build(opt,kind):
    folder=Path(RES[opt]['path'])/('worker-science03-fill-'+kind+'-reference');folder.mkdir(exist_ok=True)
    filename='science03_fill_old_reference.f90' if kind=='old' else 'science03_new_flux_reference.f90'
    source=Path(__file__).with_name(filename);exe=folder/'reference.exe';flags=['-'+opt,'-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    quadrature=Path(__file__).with_name('science03_reference_gauss.f90')
    recipe=command([COMPILER,*flags,quadrature,source,'-o',exe],folder)
    result=dict(build=recipe,flags=flags,source_sha256=sha(source),quadrature_sha256=sha(quadrature),compiler_sha256=sha(COMPILER),executable=str(exe))
    if recipe['returncode']==0:result['executable_sha256']=sha(exe)
    (RAW/(f'{opt}-{kind}-build.json')).write_text(json.dumps(result,indent=2)+'\n')
    assert recipe['returncode']==0,result


def child(opt,kind,label,order):
    begin=time.monotonic();root_path=ROOT/(opt+'-16-body12-result.json');root=json.loads(root_path.read_text())['event']
    reference=root['reference_evaluation'];tau=reference['duration'];target=root['duration']
    payload=(SOURCE/(opt+'-final.bin')).read_bytes();body=json.loads(payload[40:]);old=body['state'];history=old['history'];anchor=history['anchor'];identity=body['identity']['reference']
    c=StableSoil(json.loads((BUILDS/(opt+'-build.json')).read_text()),1).coefficients()
    d0=.405-old['theta'];hbar=-(1-c[41]/(c[40]*d0)*math.log1p(c[40]*d0/c[41]))/c[40]
    growth=((.05+.001*(.5-hbar))*tau-.95*d0)/.05
    if kind=='old':
        coefficient=next(r for r in reference['late_guard']['coefficients'] if r['envelope']==label)
        rows=[(old['time'],anchor['time'],identity['gamma'],.95,.405,identity['calibration']['smax'],identity['calibration']['alpha'],identity['normalized_range'],anchor['reference'],old['reference']),
            (tau,d0,old['macro']/.05,growth,coefficient['T1'],coefficient['L'],c[41],c[40],c[2],identity['calibration']['factor']),
            (len(anchor['cohorts']),len(history['future']),len(identity['old_source_quadrature']),len(identity['quadrature']),16,8,12)]
        keys=('begin','end','theta0','theta1','reference0','reference1','w0','dw','c0','dc','first','last','left','right')
        rows+=[tuple(b[k] for k in keys) for b in anchor['cohorts']]
        rows+=[tuple(b[k] for k in ('begin','end','theta0','theta1','left','right')) for b in history['future']]
        rows+=list(identity['old_source_quadrature'])+list(identity['quadrature'])
    else:
        profile=reference['clock_profile'];orders=(8,8,8,16,order,12)
        rows=[(tau,target,d0,old['macro']/.05,identity['gamma'],identity['calibration']['smax'],identity['calibration']['alpha'],identity['normalized_range'],c[41],c[40],c[2],identity['calibration']['factor']),
            (.95,.05,.05,.001,.5),(4,12,20,*orders),tuple(profile['grid']),tuple(profile['directed_coefficients'][label])]
    def number(x):return str(Decimal.from_float(x)) if isinstance(x,float) else str(x)
    name=f'{opt}-{kind}-{label}-{order}';path=RAW/(name+'-input.txt')
    path.write_text('\n'.join(' '.join(number(x) for x in row) for row in rows)+'\n')
    build=json.loads((RAW/(f'{opt}-{kind}-build.json')).read_text());assert sha(build['executable'])==build['executable_sha256']
    process=subprocess.run([build['executable'],str(path)],capture_output=True,text=True,timeout=20)
    result=dict(optimization=opt,kind=kind,label=label,time_tail_order=order,seconds=time.monotonic()-begin,
        returncode=process.returncode,stdout=process.stdout,stderr=process.stderr,source_native_sha256=sha(SOURCE/(opt+'-final.bin')),
        root_result_sha256=sha(root_path),source_sha256=sha(Path(__file__)),reference_duration=tau,target_duration=target)
    (RAW/(name+'-result.json')).write_text(json.dumps(result,indent=2)+'\n');assert process.returncode==0,result
    values=list(map(float,process.stdout.split()));assert len(values)==(9 if kind=='old' else 10) and values[-2]<=20000
    result['values']=values;(RAW/(name+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,kind=kind,label=label,order=order,seconds=result['seconds'],values=values)))


if __name__=='__main__':
    if len(sys.argv)==5:child(sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]))
    else:
        for opt in ('O0','O2'):
            for kind in ('old','new'):build(opt,kind)
            for kind,label,order in [(kind,label,order) for kind in ('old','new') for label in ('lower','upper') for order in ((12,) if kind=='old' else (20,24))]:
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,kind,label,str(order)],capture_output=True,text=True,timeout=20)
                name=f'{opt}-{kind}-{label}-{order}';(RAW/(name+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
