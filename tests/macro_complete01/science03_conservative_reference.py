"""Hydrostatic matrix/macropore Darcy-only reference, not a SWAP runtime.

Fixed geometry, linear/clipped matrix retention, constant wall conductance,
no sorptivity, no external forcing or rapid drainage. Conserves one water
inventory and derives both water elevations from the same candidate stock.
"""
from __future__ import annotations
from dataclasses import dataclass, astuple, replace
import hashlib
import json
import math
from pathlib import Path
import struct
import time

REPO=Path(__file__).resolve().parents[2]
OUT=REPO/'integration/macro-complete01/SCIENCE03_CONSERVATIVE_REFERENCE.json'
RAW=Path(json.loads((REPO/'integration/macro-complete01/RESOURCE_PATHS.json').read_text())['O0']['path']).parent/'science03-independent-benchmarks/conservative-reference'

@dataclass(frozen=True)
class Properties:
    bottom:float=-10.0
    top:float=0.0
    area:float=.02
    theta_s:float=.45
    theta_r:float=.05
    retention_slope:float=.01
    conductance:float=.0002
    @property
    def length(self):return self.top-self.bottom
    @property
    def capacity(self):return self.area*self.length
    @property
    def matrix_min(self):return self.theta_r*self.length
    @property
    def matrix_max(self):return self.theta_s*self.length

@dataclass(frozen=True)
class State:
    matrix:float
    macro:float
    total:float
    time:float=0.0
    cumulative_exchange:float=0.0

class StepRejected(RuntimeError):pass

def matrix_level(mass,p):
    """Analytic inverse of the depth integral of clipped linear retention.

    The stated formulas require (theta_s-theta_r)/slope >= cell length,
    which holds for this manufactured reference. No new SWAP retention law.
    """
    length=p.length;c=p.retention_slope;contrast=p.theta_s-p.theta_r
    assert contrast/c>=length
    assert p.matrix_min-1e-12<=mass<=p.matrix_max+1e-12
    wet_limit=p.matrix_max-.5*c*length*length
    dry_limit=p.matrix_min+.5*c*length*length
    if mass>=wet_limit:
        return p.top-math.sqrt(max(0.0,2*(p.matrix_max-mass)/c))
    if mass<=dry_limit:
        return p.bottom-contrast/c+math.sqrt(max(0.0,2*(mass-p.matrix_min)/c))
    return .5*(p.bottom+p.top)+(mass-p.matrix_max)/(c*length)

def flux(macro,total,p):
    """Integral of finite Darcy wet-wall and matched dry-pore seepage laws."""
    matrix=total-macro
    em=matrix_level(matrix,p);length=macro/p.area;ep=p.bottom+length
    if ep>=em:
        return p.conductance*(ep-em)*length
    difference=em-ep
    return -p.conductance*(difference*length+.5*difference*difference)

def step(old,dt,p,budget=64):
    assert dt>0 and math.isfinite(dt)
    lower=max(0.0,old.total-p.matrix_max)
    upper=min(p.capacity,old.total-p.matrix_min)
    def residual(w):return w-old.macro+dt*flux(w,old.total,p)
    lo=residual(lower);hi=residual(upper)
    assert lo<=1e-12 and hi>=-1e-12
    accepted=None
    for iteration in range(budget):
        middle=.5*(lower+upper);value=residual(middle)
        if abs(value)<=2e-14:
            accepted=middle;break
        if value>0:upper=middle
        else:lower=middle
    if accepted is None:raise StepRejected('Conservative residual did not meet the declared prototype tolerance')
    matrix=old.total-accepted;transfer=matrix-old.matrix
    candidate=State(matrix,accepted,old.total,old.time+dt,old.cumulative_exchange+transfer)
    assert 0<=candidate.macro<=p.capacity+1e-12
    assert p.matrix_min-1e-12<=candidate.matrix<=p.matrix_max+1e-12
    assert abs(candidate.matrix+candidate.macro-old.total)<1e-12
    # Separate integrated exchange identity from the chosen nonlinear residual.
    assert abs(transfer-dt*flux(candidate.macro,old.total,p))<5e-14
    return candidate,iteration+1

FORMAT='<8s12d'
def native(state,p):return struct.pack(FORMAT,b'S3P00001',*astuple(state),*astuple(p))
def restore(payload,p):
    if len(payload)!=struct.calcsize(FORMAT):raise ValueError('Prototype native length')
    values=struct.unpack(FORMAT,payload)
    if values[0]!=b'S3P00001' or tuple(values[6:])!=astuple(p):raise ValueError('Prototype native physics identity')
    state=State(*values[1:6])
    if not all(math.isfinite(x) for x in astuple(state)):raise ValueError('Nonfinite prototype state')
    if not (0<=state.macro<=p.capacity and p.matrix_min<=state.matrix<=p.matrix_max):raise ValueError('Prototype state bounds')
    if abs(state.matrix+state.macro-state.total)>1e-12:raise ValueError('Prototype water inventory')
    return state

def rk4_reference(old,duration,p,n):
    """Independent explicit ODE integration; does not call the implicit solver."""
    w=old.macro;dt=duration/n
    for _ in range(n):
        k1=-flux(w,old.total,p)
        k2=-flux(w+.5*dt*k1,old.total,p)
        k3=-flux(w+.5*dt*k2,old.total,p)
        k4=-flux(w+dt*k3,old.total,p)
        w+=dt*(k1+2*k2+2*k3+k4)/6
        assert 0<=w<=p.capacity
    return w

def run():
    start=time.monotonic();p=Properties();results=[]
    cases=[('MACRO_TO_MATRIX',4.0,.18),('MATRIX_TO_MACRO',4.45,.01),('INITIALLY_EMPTY_MACRO',4.45,0.0),('DRY_MATRIX',2.0,.05)]
    for name,m,w in cases:
        raw=RAW/name;raw.mkdir(parents=True,exist_ok=False)
        old=State(m,w,m+w);duration=5.0
        (raw/'initial.bin').write_bytes(native(old,p))
        reference=rk4_reference(old,duration,p,8192)
        fine=rk4_reference(old,duration,p,16384)
        assert abs(reference-fine)<2e-12
        errors=[];paths=[]
        for n in (4,8,16,32,64,128):
            state=old;max_balance=0.0;max_iterations=0
            trace=[]
            for _ in range(n):
                previous=state
                state,count=step(state,duration/n,p)
                max_iterations=max(max_iterations,count)
                max_balance=max(max_balance,abs(state.matrix+state.macro-old.total))
                trace.append({'before':astuple(previous),'after':astuple(state),'step_exchange':state.matrix-previous.matrix,'implicit_exchange':duration/n*flux(state.macro,state.total,p),'iterations':count})
            (raw/('trajectory-'+str(n)+'.json')).write_text(json.dumps(trace,indent=2))
            errors.append(abs(state.macro-fine));paths.append({'steps':n,'matrix':state.matrix,'macro':state.macro,'max_inventory_error':max_balance,'max_iterations':max_iterations})
        assert all(a>b for a,b in zip(errors,errors[1:])),(name,errors)
        assert 1.8<errors[-2]/errors[-1]<2.2,(name,errors)
        warm=old
        for _ in range(13):warm,_=step(warm,.1,p)
        (raw/'midpoint.bin').write_bytes(native(warm,p))
        cold=restore(native(warm,p),p)
        for _ in range(17):
            warm,_=step(warm,.1,p);cold,_=step(cold,.1,p)
        assert native(warm,p)==native(cold,p)
        (raw/'warm-final.bin').write_bytes(native(warm,p));(raw/'cold-final.bin').write_bytes(native(cold,p))
        payload=native(old,p)
        (raw/'rejection-before.bin').write_bytes(payload)
        try:step(old,.2,p,budget=1)
        except StepRejected:pass
        else:raise AssertionError('Expected declared-work-limit rejection')
        assert native(old,p)==payload
        (raw/'rejection-after.bin').write_bytes(native(old,p))
        retry,_=step(old,.1,p);direct,_=step(restore(payload,p),.1,p)
        assert native(retry,p)==native(direct,p)
        (raw/'retry.bin').write_bytes(native(retry,p));(raw/'direct-small.bin').write_bytes(native(direct,p))
        try:restore(payload,replace(p,conductance=p.conductance*2))
        except ValueError as error:
            (raw/'wrong-properties-refusal.json').write_text(json.dumps({'properties':astuple(replace(p,conductance=p.conductance*2)),'error':str(error)},indent=2))
        else:raise AssertionError('Wrong-physics prototype native accepted')
        # Analytic common-head equilibrium in the upper retention regime.
        if 4.0<old.total<4.7:
            eq=(p.area-math.sqrt(p.area*p.area+2*p.retention_slope*(p.matrix_max+p.capacity-old.total)))/p.retention_slope
            eq_w=p.area*(eq-p.bottom)
            assert abs(flux(eq_w,old.total,p))<1e-12
            equilibrium={'eta':eq,'macro':eq_w,'flux_error':flux(eq_w,old.total,p)}
        else:
            equilibrium={'eta_macro':p.bottom,'macro':0.0,'flux_error':flux(0.0,old.total,p)}
        results.append({'case':name,'initial':astuple(old),'RK4_macro':fine,'RK4_refinement_difference':reference-fine,'implicit_Euler_errors':errors,'last_error_ratio':errors[-2]/errors[-1],'trajectories':paths,'analytic_equilibrium':equilibrium,'prototype_native_exact':True,'work_limit_rejection_and_direct_retry_exact':True,'rejection_scope':'Explicit one-iteration work-limit control, not a naturally refusing original Andelst timestep.','wrong_properties_refused':True})
    report={'scope':'Independent fixed-geometry Darcy-only hydrostatic two-domain reference; not the production SWAP operator and not an Andelst day66 claim.','properties':astuple(p),'properties_order':list(Properties.__dataclass_fields__),'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'seconds':time.monotonic()-start,'cases':results,'native_format':{'magic':'S3P00001','bytes':struct.calcsize(FORMAT),'state_fields':list(State.__dataclass_fields__),'meaning':'Isolated test-reference format only, NOT original S5MAC006 or a proposed production wire change.'},'limitations':['Constant conductivity and clipped linear retention','Hydrostatic shape and fixed geometric capacity','Zero sorptivity: event/reference history deliberately inactive, not qualified by this restart','No external forcing, drainage, shrinkage, solute or full Richards spatial residual','Python independent numerical reference; no whole-operator Fortran O0/O2 or production admission claim'],'well_posedness':'On the stock interval max(0,total-Ms)<=W<=min(V,total-Mr), eta_p increases and eta_m decreases with W; integrated J is continuous and nondecreasing. R(W)=W-Wold+dt*J is strictly increasing with opposite endpoint signs, so this manufactured step has one root. This theorem does not apply to the original topological floor operator.'}
    assert report['seconds']<20
    OUT.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'cases':len(results),'seconds':report['seconds'],'max_RK4_refinement_difference':max(abs(r['RK4_refinement_difference']) for r in results),'all_prototype_native_exact':True}))

if __name__=='__main__':run()
