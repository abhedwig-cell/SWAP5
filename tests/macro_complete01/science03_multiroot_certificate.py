"""Exact rational Sturm certificate for a continuous changed point-law limit.

This is NOT a root certificate for the original112-head Andelst residual.
It tests whether continuity of a gate correction implies unique solvability.
"""
from fractions import Fraction as Q
import json
from pathlib import Path

REPO=Path(__file__).resolve().parents[2]
OUT=REPO/'integration/macro-complete01/SCIENCE03_MULTIROOT.json'
WORK=Path(json.loads((REPO/'integration/macro-complete01/RESOURCE_PATHS.json').read_text())['O0']['path']).parent/'science03-independent-benchmarks'

def trim(p):
    p=list(p)
    while len(p)>1 and p[-1]==0:p.pop()
    return p
def value(p,x):
    y=Q(0)
    for c in reversed(p):y=y*x+c
    return y
def remainder(a,b):
    a=trim(a);b=trim(b)
    while len(a)>=len(b) and a!=[0]:
        factor=a[-1]/b[-1];shift=len(a)-len(b)
        for i,c in enumerate(b):a[i+shift]-=factor*c
        a=trim(a)
    return a
def sturm(p):
    chain=[trim(p),[i*p[i] for i in range(1,len(p))]]
    while True:
        r=remainder(chain[-2],chain[-1])
        if r==[0]:return chain
        chain.append([-c for c in r])
def variations(chain,x):
    signs=[1 if y>0 else -1 for y in [value(p,x) for p in chain] if y]
    return sum(a!=b for a,b in zip(signs,signs[1:]))
def count(chain,a,b):return variations(chain,a)-variations(chain,b)

def run():
    cm=Q(1,1000);area=Q(1,50);dtk=Q(1,100);head=Q(1);c=Q(67,1000);deficit=Q(9999,1000000)
    b=1+cm/area
    poly=[deficit-dtk*head,dtk*c*head,-(cm+dtk*b),dtk*c*b]
    chain=sturm(poly);assert count(chain,Q(0),Q(6))==2
    queue=[(Q(0),Q(6))];roots=[]
    while queue:
        lo,hi=queue.pop();n=count(chain,lo,hi)
        if not n:continue
        if n==1 and hi-lo<Q(1,2**60):roots.append((lo,hi));continue
        mid=(lo+hi)/2
        assert value(poly,mid)!=0,'Handle exact rational midpoint separately if parameters change'
        queue.extend([(lo,mid),(mid,hi)])
    roots.sort();w_sat=Q(3,100);ms=Q(2,5);initial_matrix=ms-deficit;initial_macro=w_sat+deficit
    candidates=[]
    for lo,hi in roots:
        t=(lo+hi)/2;pressure=-t*t
        m=ms+cm*pressure;w=w_sat-cm*pressure
        assert -Q(30)<pressure<0 and 0<w<Q(6,100)
        candidates.append({'sqrt_negative_head_interval':[str(lo),str(hi)],'head_interval':[str(-hi*hi),str(-lo*lo)],'head':float(pressure),'matrix':float(m),'macro':float(w),'nominal_exact_water_balance':str(m+w-ms-w_sat),'polynomial_residual_float':float(value(poly,t))})
    positive=head-deficit/dtk;assert positive==Q(1,10000)
    candidates.append({'head':float(positive),'head_exact':str(positive),'matrix':float(ms),'macro':float(w_sat),'nominal_exact_water_balance':'0'})
    report={'scope':'Changed gate-zero, original empirical SorpFac, manufactured linear wet-end retention and constant conductivity; one active wall cell, common end-state macro level. NOT original temporal operator, not full Richards or day66.','parameters_exact':{'matrix_saturated_stock':str(ms),'matrix_retention_capacity':str(cm),'macro_area':str(area),'macro_capacity':'3/50','macro_stock_at_matrix_saturation':str(w_sat),'macro_head_at_wall_when_matrix_saturated':str(head),'dt':'1/10','Darcy_reciprocal_resistance':'1/10','sorptivity_exponent':'1/2','SorpFacParl':'33/100','theta_s':'2/5','theta_r':'3/10','theta_deficit_per_negative_head':'1/1000','sqrt_factor_coefficient':str(c),'initial_matrix':str(initial_matrix),'initial_macro':str(initial_macro)},'reduction':'For h<0 put t=sqrt(-h). Conservation gives W=Wsat-Cm*h; hmp=Hs-(Cm/area)*h. In the Darcy-dominant regime F=D0-Cm*t^2-dt*kappa*(1-c*t)*(Hs+(1+Cm/area)*t^2).','polynomial_coefficients_ascending':[str(x) for x in poly],'sturm_chain_ascending':[[str(c) for c in p] for p in chain],'sturm_count_on_t_0_to_6':2,'physical_interval':'0<=t<=sqrt(30)<6 from W<=.06; both isolated roots have t<1, so both are physical. There are no additional negative-head roots in the physical interval.','positive_head_root_count':1,'candidates':candidates,'verdict':'THREE_DISTINCT_CONSERVATIVE_STEP_ROOTS_IN_THIS_DECLARED_CONTINUOUS_REFERENCE_LIMIT','limits':'The negative-root reduction assumes Darcy dominates Philip absorption; validate with actual source primitive before claiming source-kernel compatibility. Nominal exact real arithmetic certificate and floating native witnesses are separate. No original root nonexistence/uniqueness claim.'}
    OUT.write_text(json.dumps(report,indent=2)+'\n')
    (WORK/'MULTIROOT_HEADS.txt').write_text('3\n'+'\n'.join(format(r['head'],'.17g') for r in candidates)+'\n')
    print(json.dumps({'negative_roots_exactly':2,'positive_root_exactly':str(positive),'heads':[r['head'] for r in candidates]}))

if __name__=='__main__':run()
