"""Selected point and seam-crossing interval/dual hydraulic controls, O0/O2."""
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_native_interval import I,V
from science03_piecewise_hydraulics import PiecewiseHydraulics
from run_science03_stable_retention_fit import RAW as PREVIOUS,StableSoil
from run_science03 import sha

RAW=PREVIOUS.parent/'piecewise-hydraulics';RAW.mkdir(exist_ok=True)


def child(opt):
    begin=time.monotonic();build=json.loads((PREVIOUS/(opt+'-build.json')).read_text());rows=[];boxes=[];work=0
    def tick():
        nonlocal work
        work+=1
        assert work<=20000
    midpoint=lambda value:float((value.lo+value.hi)/2)
    for layer in range(1,9):
        soil=StableSoil(build,layer);hyd=PiecewiseHydraulics(soil)
        for head in (-100.,-11.,-10.500001,-10.5,-10.499999,-10.25,-10.,-9.75,-5.,-1.,-.1):
            tick();native=soil.evaluate(head);theta,k=hyd.curves(V(I(head),1),tick)
            errors=[abs(midpoint(theta.v)-native[0]),abs(midpoint(k.v)-native[1]),abs(midpoint(theta.d)-native[2])]
            assert errors[0]<2e-14 and errors[1]<2e-12*max(1.,native[1]) and errors[2]<2e-13,(layer,head,errors)
            inverse,cond=hyd.inverse(native[0],tick);dual=hyd.inverse_dual(V(I(native[0]),1),tick)
            assert abs(inverse-head)<2e-10 and abs(midpoint(dual.v)-head)<2e-10
            assert abs(midpoint(dual.d)*native[2]-1)<2e-11
            rows.append(dict(layer=layer,head=head,native=native,reconstruction_errors=errors,inverse_head=inverse,
                inverse_dual_value=dual.v.record(),inverse_dual_derivative=dual.d.record()))
        for left,right in ((-11.,-10.25),(-10.25,-9.75),(-11.,-9.75)):
            theta,k=hyd.curves(V(I(left,right),1),tick)
            assert theta.d.lo>0 and k.d.lo>=0
            tick();tl=soil.evaluate(left)[0];tick();tr=soil.evaluate(right)[0]
            inv=hyd.inverse_dual(V(I(tl,tr),1),tick)
            assert inv.d.lo>0
            for f in (0.,.25,.5,.75,1.):
                tick();h=left+(right-left)*f;t,conduct,C=soil.evaluate(h)
                assert float(theta.v.lo)-2e-14<=t<=float(theta.v.hi)+2e-14
                assert float(k.v.lo)-2e-12<=conduct<=float(k.v.hi)+2e-12
                assert float(theta.d.lo)-2e-13<=C<=float(theta.d.hi)+2e-13
                assert float(inv.v.lo)-2e-10<=h<=float(inv.v.hi)+2e-10
            boxes.append(dict(layer=layer,head=[left,right],theta=theta.v.record(),capacity=theta.d.record(),
                conductivity=k.v.record(),conductivity_derivative=k.d.record(),inverse=inv.v.record(),inverse_derivative=inv.d.record()))
    result=dict(optimization=opt,seconds=time.monotonic()-begin,work=work,points=rows,boxes=boxes,
        native_sha256=build['library_sha256'],source_sha256=sha(Path(__file__)),kernel_sha256=sha(Path(__file__).with_name('science03_piecewise_hydraulics.py')),
        scope='Actual selected eight factored-native parameter sets. Point agreement plus outward frozen-real branch union and positive storage/inverse derivatives across retention/K seams; no full-flux/cut/time/water proof or formal IEEE/native interval enclosure.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,seconds=result['seconds'],work=work,points=len(rows),seam_boxes=len(boxes))))


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
