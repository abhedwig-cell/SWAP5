"""Original raw-birth error envelope in the existing Darcy-ratio proof.

Conditional on the existing32eps per-piece source/libm contract, not a new
formal elementary-function certificate or a replacement for native guards.
"""
import json
from decimal import Decimal as D, localcontext
from run_science03_arrival_cold import sealed
from run_science03 import RECORD

def run():
    capture=json.loads(sealed('SCIENCE03_ARRIVAL_EIGHT_VALUES_EVIDENCE.zip','cost/O0/record.json'))
    with localcontext() as ctx:
        ctx.prec=100;B=lambda v:D.from_float(float(v));eps=D(2)**-52;u=eps/2
        # A positive pairwise sum with at most20000terms has depth<=15.
        # Error-tree products/additions and the declared final reduction
        # allowance are bounded separately with explicit upward factors.
        depth=15
        factor=(32*(1+u)**(depth+2)/(1-u)**depth+(32+4*depth)*(1+u)**3)*(1+u)
        assert factor<128
        geometric=128*eps/(1-128*eps)
        assert geometric<256*eps
        rows=[]
        for route,rn in (('full',capture['runs'][0]),('half',capture['retry_runs'][1])):
            for line in rn['stderr'].splitlines():
                t=line.split()
                if not t or t[0]!='ARRIVAL8_OLD_REFERENCE' or t[8]!='T':continue
                value=B(t[10]);error=B(t[11]);assert value>0
                assert error<=128*eps*value
                rows.append(dict(route=route,current_day=t[1],birth_day=t[4],reference=t[10],
                    reported_error=t[11],positive_reduction_upper=str(128*eps*value)))
        assert rows
        result=dict(status='ORIGINAL_RAW_BIRTH_AND_CURRENT_ERROR_SUM_FITS_EXISTING_RATIO_ALLOWANCE_CONDITIONALLY',
            source='src/process/macropore/mod_macropore_arrival_source.f90:evaluate_planned_birth_reference/strict_past_darcy_bound',
            positive_piece_limit=20000,pairwise_depth_limit=15,
            finite_reduction_factor_eps=str(factor),declared_uniform_factor_eps=128,
            target_conversion_factor=str(geometric),existing_ratio_birth_factor=str(256*eps),captured=rows,
            derivation=[
                'Given the existing per-positive-piece32eps allowance, the positive error tree and final(32+4depth)eps reduction allowance total less than128eps times the returned raw birth reference R. Explicit operation/tree factors are evaluated above with unit roundoff eps/2.',
                'The original prepared context and completed charged birth construction must establish at most20000positivepieces. A work-failed query cannot bypass this condition or publish a bound. The selected native S7owner has far fewer pieces; this conditional count must remain a runtime guard for general contexts.',
                'If |R-Tbirth|<=128eps*R and the continuous chronological target is nondecreasing, Tbirth<=Tcurrent<=Tnow+Terror. Hence birth_error<=128eps/(1-128eps)*(Tnow+Terror)<256eps*(Tnow+Terror).',
                'Therefore Terror+birth_error <= max(2e-15,Terror)+256eps*(Tnow+Terror), exactly the existing E in strict_past_darcy_bound. Its max term need not sum two full2e-15ceilings because this derivation bounds the actual raw-birth positive-reduction error. Separate M*time_pad/amin accounts for birth-time rounding in the existing ratio.',
                'This proof is specific to the original raw birth evaluator and its existing piece/library error contract. A new approximate birth evaluator with a full2e-15allowance would need a new current-plus-birth sum. Endpoint shortcut cache means are not derivatives of returned point values.'
            ],
            limitations='Conditional arithmetic algebra and captured original raw envelopes, not a formal IEEE/libm proof. General-runtime piece count, physical chronological monotonicity and finite valid ratio publication must be explicit. No claim that adjacent arrival residual signs remain separated under the new nonzero source enclosure.',
            automatic_integration_allowed=False,full_macro_goal_achieved=False)
    (RECORD/'SCIENCE03_RATIO_REFERENCE_ERROR_QUALIFICATION.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'],len(rows),str(factor))

if __name__=='__main__':run()
