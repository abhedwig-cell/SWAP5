"""Exact original node2 support and native arithmetic eligibility diagnosis."""
import json,time,struct,hashlib
from fractions import Fraction as F
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from audit_science03_pooled_stock_native import parse

def run():
    started=time.monotonic();mp.mp.dps=75;work=0
    native=json.loads((PREVIOUS.parent/'cached-positive-profile/O0-result.json').read_text());source=Path(native['input']);data=source.read_bytes();state=parse(data)
    rows=[];node=1
    def pay(n=1):
        nonlocal work
        work+=n;assert work<=20000 and time.monotonic()-started<20
    def m(x):return mp.mpf(x.numerator)/x.denominator
    for i in range(2):
        grow=state['frames'][2+i];recede=state['frames'][4+i]
        for field in ('capacity','water'):
            for d in range(2):
                for a,b in (('begin','end'),('end','begin')):
                    pay(2);assert struct.pack('<d',grow[field+'_'+a][d])==struct.pack('<d',recede[field+'_'+b][d])
    growth=state['frames'][2:4]
    for d in range(2):
        pay(6);C=F.from_float(growth[node]['capacity_begin'][d]);D=F.from_float(growth[node]['capacity_end'][d])-C
        A=sum(F.from_float(f['water_begin'][d]) for f in growth);B=sum(F.from_float(f['water_end'][d]) for f in growth)-A
        start=A/C;peak=(A+B)/(C+D);kappa=B*C-A*D;assert kappa>0
        old=min(F(1),max(F(0),start))
        if old==1:
            mode='ENTIRELY_OLD_CONTINUOUS_BIRTH0';lower=None;upper=None;full=None
        else:
            assert 0<old<1<peak
            full=(C-A)/(B-D);assert 0<full<1
            lower=1-full;upper=F(1);mode='OLD_PLUS_CLIPPED_CLOSED_NEWBORN'
        rows.append(dict(domain=d+1,affine_front_coefficients=list(map(str,(A,B,C,D))),front_begin=str(start),front_peak=str(peak),old_width=str(old),
            mode=mode,full_contact_fraction=str(full) if full is not None else None,
            birth_interval_exact=['1',str(1+full)] if full is not None else None,
            closed_root_squared_interval=list(map(str,(lower,upper))) if lower is not None else None))
    pay(4);cap0=sum(F.from_float(x) for x in growth[node]['capacity_begin']);cap1=sum(F.from_float(x) for x in growth[node]['capacity_end'])
    G=1-cap1;beta=cap0-cap1;z=beta/G
    assert F(4,100)<z<F(7,100)
    pay();tail=mp.sqrt(m(G))*mp.sqrt(2)*m(z)**13/(1-m(z))
    report=dict(status='ORIGINAL_NODE2_CLIPPED_PREFIX_CONTRACT_IDENTIFIED_NOT_QUALIFIED',source_sha256=sha(__file__),input_sha256=sha(source),
        input_preserved_in='SCIENCE03_REVERSAL_NATIVE_EVIDENCE.zip (original-input.bin logical role)',node=2,query=3,original_capacity_stock_reversal_checks=16,
        support=rows,gamma_at_peak_exact=str(G),beta_exact=str(beta),maximum_real_kernel_ratio_exact=str(z),maximum_real_kernel_ratio=str(m(z)),
        degree12_normalized_kernel_tail_bound_at_R1=str(tail),work=work,seconds=time.monotonic()-started,
        native_obstacle='Existing factory explicitly limits node1, the prefix assumes an unclipped peak, and the arithmetic kernel has selected-family z<.04 guard. Original node2 needs a clipped material chart and has z about.06383; this is not evidence of a physical discontinuity.',
        minimal_contract='Keep the one arithmetic kernel and original exact-word reversal/birth semantics. Admit original node2 only after bounding its selected higher real z with unchanged analytic tail and reference gate. Domain1 contributes only old uniform birth0. Domain2 old width1/2 plus closed newborn R from sqrt(1-full_fraction) to1. Prove clipped inverse-front chart, price every endpoint/parameter/panel/kernel and retain support-boundary uncertainty. Split only if its complex capacity/constitutive guard requires it. No scalar theta/clock reset or imported free prefix.',
        qualification_open=['native node2 prefix O0/O2','independent actual original node2 history oracle','native source/word invariance and genuine refusal/retry','all-node current-reference publication under its full budget'],
        native_node2_prefix_implemented=False,native_reference_published=False,production_changed=False,original_periods_launched=0,full_macro_goal_achieved=False)
    assert sha(source)==report['input_sha256']
    out=REPO/'integration/macro-complete01/SCIENCE03_CLIPPED_PREFIX_CONTRACT.json';out.write_text(json.dumps(report,indent=2)+'\n')
    print(report['status'],work,report['maximum_real_kernel_ratio'],report['degree12_normalized_kernel_tail_bound_at_R1'])
if __name__=='__main__':run()
