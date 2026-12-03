"""Independent Decimal100 conditional frozen-rule linear slope-envelope contract."""
import json,math,time
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival28-slope-contract';B=lambda x:D.from_float(float(x))
def load(p):return json.loads(Path(p).read_text())
def rows(t,label):return [l.split()[1:] for l in t['stderr'].splitlines() if l.lstrip().startswith(label+' ')]
def one(opt):
    start=time.monotonic();r=load(RAW/(opt+'-result.json'));t=r['trial'];work=0;linear_work=0
    def pay(n=1):
        nonlocal work
        work+=n;assert work<=20000
    assert t['returncode']==0 and t['seconds']<20 and r['public_module_bytes_exact']
    prior=load(ROOT/'arrival28-diagnostic'/(opt+'-result.json'));assert t['stdout']==prior['trial']['stdout']
    assert (Path(r['folder'])/'result-owner.bin').read_bytes()==(Path(prior['folder'])/'result-owner.bin').read_bytes()
    cfg=rows(t,'SLOPE28_CONFIG');assert len(cfg)==1
    frames=rows(t,'SLOPE28_FRAME');values={int(x[0]):x for x in rows(t,'SLOPE28_VALUE')}
    roots={}
    for x in rows(t,'SLOPE28_ROOT'):roots.setdefault(int(x[0]),[]).append(tuple(map(B,x[2:])))
    lines=(ROOT/'incremental-integrated20'/(opt+'-input.txt')).read_text().splitlines();nq=int(lines[1])
    q=[tuple(map(B,l.split())) for l in lines[2:2+nq]]
    out=[]
    with localcontext() as c:
        c.prec=100;alpha,normal,Cbase,seed,epoch=map(B,cfg[0][:5]);n=int(cfg[0][5]);assert len(frames)==n==55
        frozen_sum=D(0);history=[];eps=D(2)**-52;last=None
        for row in frames:
            pay();linear_work+=1;k=int(row[0]);left,end,th0,th1,w0,w1,ts=map(B,row[2:]);width=w1-w0;span=end-left
            assert span>0 and width>=0 and (last is None or left>=last);last=end
            if width==0:
                assert all(a==0 for a,b in roots[k]);continue
            assert left>epoch and len(roots[k])==nq
            d0=ts-th0;d1=ts-th1;delta=d1-d0;assert d0>0 and d1>=0
            qa=qb=post=qscale=D(0)
            for x,w in q:
                pay();linear_work+=1;u=(x+1)/2;v=1-u*u;z=d0+delta*v;assert z>0
                qa+=w*u*u*D('1.5')*d0**alpha
                term=D('1.5')*z**alpha;variation=alpha*delta*v*z**(alpha-1)
                qb+=w*u*u*(term+variation);qscale+=w*u*u*(abs(term)+abs(variation));post+=w*z**alpha/2
            margin=128*eps*(abs(qa)+qscale);assert min(qa,qb)>margin
            own=Cbase*width/span.sqrt()*max(qa,qb,post)
            initial=seed/(2*(left-epoch).sqrt());exact_prior=D(0)
            for oldend,rootset in history:
                for amp,age in rootset:
                    pay();assert amp>=0 and age>0 and left>=oldend
                    exact_prior+=amp/(2*(left-oldend+age).sqrt())
            native=B(values[k][2]);exact=initial+own+exact_prior
            assert exact_prior<=frozen_sum and abs(native-exact)<abs(native)*D('1e-10')
            # Candidate scope: binary128 arithmetic, real64-scale outward
            # allowance and upward binary64 conversion; not a libm theorem.
            linear_work+=1;pad=(4096+8*20000)*eps
            envelope=(initial+own+frozen_sum)*(1+pad)
            published=math.nextafter(float(envelope),math.inf);assert B(published)>=native
            out.append(dict(frame=k,native_slope=str(native),independent_chronological_slope=str(exact),
                proposed_linear_upper=published,ratio=float(B(published)/native),older_frozen_endpoint_sum=str(frozen_sum)))
            for amp,age in roots[k]:
                pay();linear_work+=1;assert amp>=0 and age>0;frozen_sum+=amp/(2*age.sqrt())
            history.append((end,roots[k]))
        linear_work+=n # reverse suffix maximum
    assert len(out)==54 and linear_work<1200
    elapsed=time.monotonic()-start;assert elapsed<20
    return dict(cases=out,independent_operations=work,proposed_linear_paid_operations=linear_work,
        maximum_enlargement=max(v['ratio'] for v in out),seconds=elapsed)
def run():
    p={o:one(o) for o in ('O0','O2')};assert p['O0']['cases']==p['O2']['cases']
    r=dict(status='ORIGINAL28_LINEAR_FROZEN_ENDPOINT_SLOPE_ENVELOPE_CONTRACT_INDEPENDENTLY_BOUNDED',profiles=p,
        scope='Conditional fixed positive quadrature/native birth-root amplitudes and monotone chronological frames; binary128 implementation and negative/runtime tests still required.',
        production_changed=False,original_periods_launched=0,full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(r,indent=2)+'\n');print(r['status']);print({o:{k:v for k,v in x.items() if k!='cases'} for o,x in p.items()})
if __name__=='__main__':run()
