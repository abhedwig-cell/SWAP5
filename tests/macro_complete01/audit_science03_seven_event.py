"""Preserve actual seven-grown frontier: native success, independent budget refusals."""
import json,math
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'seven-event';COUPLED=ROOT/'past-darcy-coupled19'
B=lambda x:D.from_float(float(x))
def load(p):return json.loads(Path(p).read_text())
def run():
    profiles={}
    for opt in ('O0','O2'):
        n=load(RAW/(opt+'-native.json'));assert n['native']['returncode']==0 and n['native']['seconds']<20
        cap=n['capture'];normal=n['locator'];assert cap['native']['stdout']==normal['native']['stdout']
        files={}
        for name in ('private-half-macro.bin','private-half-matrix.bin'):
            p=Path(cap['folder'])/name;assert p.read_bytes()==(Path(cap['folder'])/'read'/name).read_bytes();files[name]=sha(p)
        lines=[l.split() for l in n['native']['stdout'].splitlines()]
        state=list(map(B,next(t[1:] for t in lines if t[0]=='FIVE_EVENT_STATE')));dt=state[1]-state[0]
        h=state[4:6];theta0=state[6:8];theta=state[8:10];w0=state[10:12];w=state[12:14];rates=state[14:16]
        F=B(.95);C=B(.05);E=8*B(1.5)/B(10)**2
        lower=E*(D('.5')+w[0]/C-h[1]);face=F*(h[0]-h[1]+1);mass=[F*(theta[i]-theta0[i]) for i in range(2)]
        lower_cell=mass[1]+dt*(-face-lower);inventory=sum(mass)+sum(w[i]-w0[i] for i in range(2))-dt
        assert abs(lower_cell)<D('2e-15') and abs(inventory)<D('2e-14') and dt*abs(lower-rates[1])<D('2e-15')
        steps=list(map(int,next(t[1:] for t in lines if t[0]=='FIVE_EVENT_WORK')));assert steps==[18585,18810,18810]
        oracle=[]
        original=load(RAW/(opt+'-oracle.json'));assert original['native']['returncode']!=0 and 'independent source-work cap' in original['native']['stderr']
        oracle.append(dict(method='original-polynomial4',returncode=original['native']['returncode'],stdout=original['native']['stdout'],seconds=original['native']['seconds']))
        for kind in ('bracket','smooth','weighted'):
            r=load(RAW/(opt+'-'+kind+'-oracle.json'))
            for x in r['results']:
                assert x['native']['seconds']<20
                if x['case']=='seven':assert x['native']['returncode']!=0 and 'independent source-work cap' in x['native']['stderr']
                else:
                    assert (x['native']['returncode']!=0)==(kind=='smooth')
                    if x['native']['returncode']==0:
                        q=x['native']['stdout'].splitlines()[-1].split();assert int(q[0])<=20000 and int(q[2])<=256
                oracle.append(dict(method=kind,case=x['case'],returncode=x['native']['returncode'],stdout=x['native']['stdout'],seconds=x['native']['seconds']))
            if kind=='weighted':
                for x in r['results']:
                    moments=[t.split() for t in x['native']['stdout'].splitlines() if t.lstrip().startswith('JACOBI_MOMENTS')]
                    assert len(moments)==2 and all(D(t[3])<D('5e-30') for t in moments)
            if kind in ('bracket','smooth','weighted'):
                for x in r['results']:
                    for l in x['native']['stdout'].splitlines():
                        t=l.split()
                        if not t or t[0]!='PAST_ACTUAL_BRACKET':continue
                        assert int(t[2])<=64 and D(t[5])-D(t[4])<=D(2)**-64 and D(t[6])<=0<=D(t[7])
        failures={}
        for invalid in ('day','prefix'):
            r=load(COUPLED/(opt+'-adjacent-receipt-invalid-'+invalid+'.json'));f={}
            for run in (r['native'],r['reader']):
                assert run['returncode']!=0 and run['seconds']<20 and '20001' in run['stdout'] and 'RECEIPT_ELIGIBILITY_INVALIDATED' in run['stderr']
            for p in Path(r['folder']).rglob('*.bin'):f[p.relative_to(r['folder']).as_posix()]=sha(p)
            for root in (Path(r['folder']),Path(r['folder'])/'read'):
                assert (root/'refusal-owner.bin').read_bytes()==(root/'step003.bin').read_bytes()
                for p in root.glob('step*-before.bin'):assert p.read_bytes()==p.with_name(p.name.replace('-before','-after')).read_bytes()
            failures[invalid]=f
        profiles[opt]=dict(native_stdout=n['native']['stdout'],packets=files,work=steps,independent_lower_cell_cm=str(lower_cell),independent_inventory_cm=str(inventory),oracle=oracle,eligibility_failures=failures)
    for key in ('native_stdout','packets','work','independent_lower_cell_cm','independent_inventory_cm','eligibility_failures'):
        assert profiles['O0'][key]==profiles['O2'][key],key
    assert [r['stdout'] for r in profiles['O0']['oracle']]==[r['stdout'] for r in profiles['O2']['oracle']]
    result=dict(status='SEVEN_GROWN_NATIVE_EVENT_AND_ELIGIBILITY_ROLLBACK_EXACT_INDEPENDENT_FULL_SOURCE_STILL_WORK_REFUSED',profiles=profiles,
       decision='Keep private locator experimental. The independent all-source uncertainty/upper-cell audit did not finish, so no native source-uncertainty acceptance or integration claim. Exact inventory/lower SAT equation and true root/preparation/native owner checks pass. Original day66 UNKNOWN; Route C; whole goal not reached.',
       independent_methods='Original64-bisection/poly4 genuinely exhausts. One safeguarded old-support Ridder bracket keeps actual endpoint signs, width<=2^-64,64iteration cap and all charged source queries; reduces old-support work10833->8317 but still exhausts during young quadrature. Analytically smoother poly8 also exhausts, including earlier five-grown control: reject this optimization. Positive Jacobi weight x^(2alpha) plus exact Darcy polynomial integration independently verifies moments0..2n-1 to5e-30 and old cut bracket; still exhausts for seven-grown, while earlier five-grown case finishes19815. Original1e-24 coarse/fine target,20kactualwork/64cuts/256boxes/20seconds unchanged. These finite controls are not all-quadrature/IEEE certificates.',
       next='Do not try more unconstrained map/order variants. Inspect chronological mean kernel at the fixed source-rule birth scales and derive a bounded positive physical source enclosure or stable divided-difference evaluation. Retain all current failures and distinguish physical row tolerance from unqualified native uncertainty and inherited sub-ULP fixture target.',
       references=['https://dlmf.nist.gov/18.9.E2','https://dlmf.nist.gov/18.3'],full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':
    with localcontext() as c:c.prec=80;run()
