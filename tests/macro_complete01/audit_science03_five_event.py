"""Independent real128 source and Decimal80 cell/pool inventory at the literal event.
Preserve the inherited sub-ULP fixture mismatch; do not alter any native budget.
"""
import json,math,struct
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'five-event';SOURCE=PREVIOUS.parent/'lower-bound-source'
B=lambda x:D.from_float(float(x))
def audit(opt):
    n=json.loads((RAW/(opt+'-result.json')).read_text());o=json.loads((SOURCE/(opt+'-polynomial-result.json')).read_text())
    assert n['native']['returncode']==o['native']['returncode']==0
    lines=[l.split() for l in n['native']['stdout'].splitlines()]
    values=[B(t) for t in next(l[1:] for l in lines if l[0]=='FIVE_EVENT_STATE')]
    t0,t1=values[:2];h0=values[2:4];h=values[4:6];theta0=values[6:8];theta=values[8:10]
    w0=values[10:12];w=values[12:14];native_rates=values[14:16];dt=t1-t0
    work=list(map(int,o['native']['stdout'].splitlines()[-1].split()[:3]));assert work[0]<=20000 and work[1]<=64 and work[2]<=256
    q=list(map(D,o['native']['stdout'].splitlines()[-1].split()[3:]));upper_source=q[4]
    assert float(t1)==float(o['source_point'][2])
    F=B(.95);C=B(.05);E=8*B(1.5)/B(10)**2
    wet=w[0]/C;lower_source=E*((1+wet-h[1])-D('.5'))
    face=F*(h[0]-h[1]+1);mass=[F*(theta[i]-theta0[i]) for i in range(2)]
    cell=[mass[0]+dt*(face-upper_source),mass[1]+dt*(-face-lower_source)]
    pool=sum(w[i]-w0[i] for i in range(2))-dt*(1-upper_source-lower_source)
    inventory=sum(mass)+sum(w[i]-w0[i] for i in range(2))-dt
    gates=[B(t) for t in next(l[1:] for l in lines if l[0]=='FIVE_EVENT_GATES')]
    rate_error=abs(upper_source-native_rates[0]);amount_error=dt*rate_error;reference_error=abs(q[0]-B(o['source_point'][10]))
    assert reference_error<D('2e-19')
    assert max(map(abs,[*cell,pool]))<D('2e-15') and abs(inventory)<D('2e-14')
    assert amount_error<gates[-1] and gates[-1]<D('2e-15')
    old_target=D('2e-18');ulp=B(math.ulp(float(native_rates[0])))
    bits=lambda x:struct.unpack('<Q',struct.pack('<d',x))[0]
    nearest_ulp_distance=abs(bits(float(upper_source))-bits(float(native_rates[0])))
    assert rate_error>old_target and nearest_ulp_distance==1
    result=dict(status='INDEPENDENT_LITERAL_EVENT_CELL_POOL_AND_NATIVE_SOURCE_ERROR_CONTRACT_PASS_SUBULP_TARGET_RETAINED_FAIL',
        independent_source=str(upper_source),native_source=str(native_rates[0]),absolute_rate_difference=str(rate_error),
        binary64_ulp=str(ulp),rate_difference_in_ulp=str(rate_error/ulp),nearest_binary64_distance=nearest_ulp_distance,
        independent_reference_error=str(reference_error),source_amount_error_cm=str(amount_error),
        native_source_amount_uncertainty_cm=str(gates[-1]),cell_residual_cm=list(map(str,cell)),pool_residual_cm=str(pool),
        inventory_cm=str(inventory),independent_lower_source=str(lower_source),native_lower_source=str(native_rates[1]),
        oracle_work=work[0],oracle_iterations=work[1],oracle_created_boxes=work[2],
        old_fixture_absolute_target=str(old_target),old_fixture_target_passed=False,native_physical_contract_passed=True,
        scope='No relaxation of native2e-15cm per-cell or2e-14cm inventory gates,20000work/64roots/256totalboxes/20seconds. The inherited2e-18 rate comparison target is smaller than half a binary64 ULP at this source and remains recorded as failed, rather than silently broadened. Independent real128 quadratures satisfy the unchanged1e-24 coarse/fine threshold with positive rules and distinct transformed physical integrals; finite cross-check, not rigorous all-quadrature/IEEE/global-ODE certification.',
        full_macro_goal_achieved=False)
    (RAW/(opt+'-audit.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,json.dumps(result))
    return result
if __name__=='__main__':
    with localcontext() as c:
        c.prec=80;a=audit('O0');b=audit('O2');assert a==b
