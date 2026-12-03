"""Independent exact inventory witness for raw affine contact versus pooled geometry."""
import json
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from pathlib import Path
from run_science03 import REPO,sha
from run_science03_pooled_path_candidate import RAW

def load(p):return json.loads(Path(p).read_text())
def exact(x):return F.from_float(float(x))
def dec(x):return D(x.numerator)/D(x.denominator)

def assess(r):
    t=r['trial'];assert t['returncode']==0 and t['seconds']<20
    rows=[x.split() for x in t['stdout'].splitlines()];inputs={};out=[]
    with localcontext() as ctx:
        ctx.prec=100
        for x in rows:
            if x and x[0]=='POOLED_WITNESS_INPUT':inputs[int(x[1]),int(x[2])]=list(map(exact,x[3:]))
        assert len(inputs)==4
        for x in rows:
            if not x or x[0]!='POOLED_WITNESS_LEDGER':continue
            domain,step=map(int,x[1:3]);f=F(step,4);W0=sum(inputs[domain,i][2] for i in (1,2));W1=sum(inputs[domain,i][3] for i in (1,2))
            total=(1-f)*W0+f*W1;raw=F(0)
            for i in (1,2):
                c0,c1,w0,w1=inputs[domain,i]
                raw+=((1-f)*c0+f*c1)*((1-f)*w0/c0+f*w1/c1)
            guard=D(128)*(D(2)**-52)*max(D(1),abs(dec(raw)))
            assert abs(D(x[3])-dec(total))<D('1e-32')
            assert abs(D(x[4])-dec(raw))<=guard and abs(D(x[5])-dec(raw-total))<=guard
            out.append(dict(domain=domain,step=step,fraction=str(f),exact_pooled_total_cm=str(total),
                exact_raw_affine_contact_implied_total_cm=str(raw),implied_inventory_difference_cm=str(raw-total),
                native_difference_cm=x[5]))
        witness=next(v for v in out if v['domain']==2 and v['step']==2)
        assert F(witness['implied_inventory_difference_cm'])>F(7,1000)
        contacts=[x for x in rows if x and x[0]=='POOLED_WITNESS_CONTACT' and x[1:4]==['2','2','1']]
        assert len(contacts)==1 and D(contacts[0][4])==0 and D(contacts[0][5])>D('.24')
        work=next(x for x in rows if x and x[0]=='POOLED_WITNESS_PASS');assert int(work[2])<=20000
    return dict(observations=out,decisive_witness=witness,native_builder_and_reference_work=int(work[1]),native_total_work=int(work[2]),
        top_domain2_midpoint_actual_wet_height_cm=contacts[0][4],top_domain2_midpoint_raw_frame_height_cm=contacts[0][5])

def run():
    profiles={opt:assess(load(RAW/(opt+'-result.json'))) for opt in ('O0','O2')};assert profiles['O0']==profiles['O2']
    grow=REPO/'src/process/macropore/mod_macropore_growing_history_exchange.f90'
    text=grow.read_text();assert 'if(.not.clock%constant_geometry)then' in text
    result=dict(status='ACTUAL_CURRENT_NATIVE_CANDIDATE_DYNAMIC_CONTACT_PATH_INCONSISTENCY_CONFIRMED_O0_O2',profiles=profiles,
        mechanism='Interpolating local wet heights independently while capacities change does not preserve the affine actual domain-water path or simultaneous bottom-up pooling. In the actual two-domain source-derived closure, domain2 top is dry at the midpoint but its raw frame assigns about0.25cm wet height; implied porewater exceeds the same domain ledger by about0.0075cm.',
        admission_scope='This is an obstacle to promoting dynamic geometry, not an accepted full-runtime mass failure. Current198 GROW explicitly refuses nonconstant geometry. Its guard is retained; no accepted original model period is reclassified.',
        required_native_data='Retain actual endpoint cell water stocks (or an independently exact equivalent) alongside actual supported capacities and a distinct contact-path/source identity. Reconstruct pooled within-frame contacts and actual birth/death maps from their common domain ledger. Do not silently reinterpret existing affine-height frames or infer lost endpoint water bytes from rounded wet fractions.',
        growing_guard_source_sha256=sha(grow),runtime_guard_removed=False,production_default_changed=False,model_period_invocations=0,
        original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
    print(profiles['O0']['decisive_witness']);print('native_work',profiles['O0']['native_total_work'])

if __name__=='__main__':run()
