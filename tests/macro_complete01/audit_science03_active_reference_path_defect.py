"""Independent continuous-rate defects on two retained linear physical paths.

Analytically integrate theoretical sorption in time on growing static support.
This evaluates prescribed paths; it is not an independently solved trajectory.
"""
import json
import math
import subprocess
import sys
import time
from audit_science03_active_reference_error import gauss,RAW
from science03_active_reference_cycle import ActiveCycleModel
from science03_original_soil import Soil
from run_science03_common_contact_reference import SOILS
from run_science03 import RECORD,sha
from pathlib import Path

OUT=RAW.parent/'active-reference-path-defect'
OUT.mkdir(exist_ok=True)


def child(opt,n,time_order=8):
    begin=time.monotonic();work=0
    def tick():
        nonlocal work
        work+=1
        if work>20000:raise ValueError('Continuous-path diagnostic work cap')
    soil=Soil(json.loads((SOILS/('soil-build-'+opt+'.json')).read_text()),1)
    original_evaluate=soil.evaluate
    def evaluate(h):tick();return original_evaluate(h)
    soil.evaluate=evaluate
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    model=ActiveCycleModel(soil,cal)
    old=model.restore((RAW/(opt+'-youngs-prefix.bin')).read_bytes())
    step=json.loads((RAW/('refinement-'+str(n)+'.json')).read_text())['steps'][0]['segments'][0]
    end=step['end'];dt=end-old.time;head=.5-step['integrated_boundary']/(dt*.001)
    theta1=soil.evaluate(head)[0];z1=step['path_segments'][-1]['z1']
    if not(old.theta<theta1<.405 and old.level<z1<1 and old.capacity==.05):
        raise ValueError('Selected growing static physical path required')
    speed=(z1-old.level)/dt;gamma=model.gamma;alpha=model.seed.alpha;smax=model.seed.smax;range_=model.seed.range
    rows=[]
    for order in (8,16):
        nodes=gauss(order);oldpoints=[]
        for birth in old.cohorts:
            for node,weight in nodes:
                x=(birth.left+birth.right)/2+(birth.right-birth.left)*node/2
                f=birth.fraction(x);born=birth.born(x)
                S0=smax*((.405-(birth.theta0+(birth.theta1-birth.theta0)*f))/range_)**alpha
                oldpoints.append((x,weight*(birth.right-birth.left)/2,born,S0,
                    birth.reference0+(birth.reference1-birth.reference0)*f))
        def theta(t):return old.theta+(theta1-old.theta)*(t-old.time)/dt
        def newpoints(t):
            age=t-old.time
            for node,weight in nodes:
                v=(node+1)/2;u=math.sqrt(age)*v;born=t-u*u
                x=old.level+speed*(born-old.time)
                dx=weight*speed*age*v
                S0=smax*((.405-theta(born))/range_)**alpha
                yield x,dx,born,S0,u
        def theory(t):
            # Integrate each source1/(2sqrt(age)) exactly in time before
            # wall quadrature; no assumed linear common-reference history.
            amount=0.
            for x,dx,born,S0,Tb in oldpoints:
                tick();a=old.time-born
                difference=(t-old.time)/(math.sqrt(t-born)+math.sqrt(a)) if t>old.time else 0.
                amount+=dx*gamma*S0*difference
            for x,dx,born,S0,u in newpoints(t):
                tick();amount+=dx*gamma*S0*u
            return old.reference+amount/.95
        J=0.;B=0.;rates=[];birth_samples=[]
        for node,weight in gauss(time_order):
            t=old.time+dt*(node+1)/2
            h,k=soil.from_theta(theta(t));T=theory(t);z=old.level+speed*(t-old.time)
            factor=1-(1-cal['factor'])*((.405-theta(t))/range_)**alpha
            E=.12*k*factor;flux=0.
            for x,dx,born,S0,Tb in oldpoints:
                tick();sact=smax*(max(0.,.405+T-Tb-theta(t))/range_)**alpha
                flux+=dx*max(gamma*sact/(2*math.sqrt(t-born)),E*(z-h-x))
            for x,dx,born,S0,u in newpoints(t):
                tick();Tb=theory(born);birth_samples.append((born,Tb))
                sact=smax*(max(0.,.405+T-Tb-theta(t))/range_)**alpha
                flux+=dx*max(gamma*sact/(2*u),E*(z-h-x))
            boundary=.001*(.5-h)
            J+=dt*weight*flux/2;B+=dt*weight*boundary/2
            rates.append(dict(time=t,head=h,theta=theta(t),reference=T,lateral_rate=flux,boundary_rate=boundary))
        T=theory(end)
        matrix_change=.95*(theta1-old.theta);macro_change=.05*(z1-old.level)
        rows.append(dict(wall_order=order,time_order=time_order,exchange=J,boundary=B,reference=T,
            max_actual_birth_reference_difference_from_linear_endpoints=max(abs(Tb-(old.reference+(T-old.reference)*(born-old.time)/dt)) for born,Tb in birth_samples),
            matrix_defect=matrix_change-B-J,macro_defect=macro_change-.05*dt+J,
            external_defect=matrix_change+macro_change-.05*dt-B,
            endpoint_rule_exchange=step['integrated_exchange'],endpoint_rule_boundary=step['integrated_boundary'],
            endpoint_rule_reference=old.reference+step['theoretical_increment'],rates=rates))
    result=dict(optimization=opt,n=n,dt=dt,rows=rows,queries=work,seconds=time.monotonic()-begin,
        source_sha256=sha(Path(__file__)),scope='Prescribed retained first-step theta/water paths only. Actual native inverse at intermediate theta; old material history frozen, future theoretical age integral analytic in time, new birth common reference evaluated at its own birth. No accepted state or trajectory-solution claim; wall8/16 and time8/16 defects are numerical diagnostics, not rigorous error bounds.')
    label=opt+'-'+str(n)+('' if time_order==8 else '-t'+str(time_order))
    (OUT/(label+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(optimization=opt,n=n,time_order=time_order,seconds=result['seconds'],work=work,
        defects=[{k:r[k] for k in ('wall_order','matrix_defect','macro_defect','external_defect')} for r in rows])))


if __name__=='__main__':
    if len(sys.argv) in (3,4):child(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)==4 else 8)
    else:
        for opt in ('O0','O2'):
            for n in (2,64):
                t=time.monotonic()
                r=subprocess.run([sys.executable,'-B',__file__,opt,str(n),'16'],capture_output=True,text=True,timeout=20)
                (OUT/(opt+'-'+str(n)+'-t16-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True)
                assert r.returncode==0
