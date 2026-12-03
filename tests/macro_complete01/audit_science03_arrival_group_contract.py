"""Independent positive-root secant/Fenwick envelope on original28 and coarse contexts."""
import json,math,time
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival-group-contract';RAW.mkdir(exist_ok=True)
B=lambda x:D.from_float(float(x))
def load(p):return json.loads(Path(p).read_text())
def contexts(trial):
    out=[]
    for line in trial['stderr'].splitlines():
        t=line.split()
        if not t:continue
        if t[0]=='SLOPE28_CONFIG':out.append(dict(config=t[1:],frames=[],roots={},values={}))
        elif t[0]=='SLOPE28_FRAME':out[-1]['frames'].append(t[1:])
        elif t[0]=='SLOPE28_ROOT':out[-1]['roots'].setdefault(int(t[1]),[]).append(tuple(map(B,t[3:])))
        elif t[0]=='SLOPE28_VALUE':out[-1]['values'][int(t[1])]=t[2:]
    return out
def evaluate(c,q):
    started=time.monotonic();work=0;priced=1;groups={};history=[];latest=D(0);out=[]
    def pay(n=1):
        nonlocal work
        work+=n;assert work<=20000
    with localcontext() as ctx:
        ctx.prec=100;alpha,normal,Cbase,seed,epoch=map(B,c['config'][:5]);n=int(c['config'][5]);eps=D(2)**-52
        assert len(c['frames'])==n;previous=None
        for row in c['frames']:
            pay();priced+=1;k=int(row[0]);left,end,th0,th1,w0,w1,ts=map(B,row[2:]);width=w1-w0;span=end-left
            assert span>0 and width>=0 and (previous is None or left>=previous);previous=end
            older=latest;qend=k-2;query_groups=[];exact_prior=D(0)
            if history:
                e,rs=history[-1]
                for amp,age in rs:
                    pay()
                    if amp:exact_prior+=amp/(2*(left-e+age).sqrt())
            while qend>0:
                pay();priced+=1;mass,moment,amin,amax,endtime=groups[qend]
                if mass:
                    elapsed=left-endtime;mean=moment/mass;assert amin<=mean<=amax and elapsed+amin>0
                    if amax>amin:
                        priced+=1;pay();rho=(mean-amin)/(amax-amin)
                        bound=mass*((1-rho)/(2*(elapsed+amin).sqrt())+rho/(2*(elapsed+amax).sqrt()))
                    else:bound=mass/(2*(elapsed+amin).sqrt())
                    # Check the group itself against literal native roots.
                    exact=D(0);lo=qend-(qend&-qend)+1
                    for j in range(lo,qend+1):
                        e=B(c['frames'][j-1][3])
                        for amp,age in c['roots'][j]:
                            pay()
                            if amp:exact+=amp/(2*(left-e+age).sqrt())
                    assert exact<=bound*(1+D('1e-90'))
                    exact_prior+=exact;older+=bound;query_groups.append(dict(end=qend,size=qend&-qend,exact=str(exact),upper=str(bound)))
                qend-=qend&-qend
            if width:
                assert left>epoch;d0=ts-th0;d1=ts-th1;delta=d1-d0;assert d0>0 and d1>=0
                qa=qb=post=scale=D(0)
                for x,w in q:
                    pay();priced+=1;u=(x+1)/2;v=1-u*u;z=d0+delta*v;assert z>0
                    qa+=w*u*u*D('1.5')*d0**alpha
                    term=D('1.5')*z**alpha;variation=alpha*delta*v*z**(alpha-1)
                    qb+=w*u*u*(term+variation);scale+=w*u*u*(abs(term)+abs(variation));post+=w*z**alpha/2
                margin=128*eps*(abs(qa)+scale);assert min(qa,qb)>margin
                own=Cbase*width/span.sqrt()*max(qa,qb,post)
                initial=seed/(2*(left-epoch).sqrt())
                assert exact_prior<=older*(1+D('1e-90'))
                native=B(c['values'][k][1]) if k in c['values'] else initial+own+exact_prior
                assert abs(native-(initial+own+exact_prior))<native*D('1e-10')
                priced+=1;upper=(initial+own+older)*(1+(4096+8*20000)*eps)
                published=math.nextafter(float(upper),math.inf);assert B(published)>=native
                out.append(dict(frame=k,native_slope=str(native),proposed_group_upper=published,ratio=float(B(published)/native),groups=query_groups))
            mass=moment=D(0);amin=D('Infinity');amax=D(0);latest=D(0)
            for amp,age in c['roots'][k]:
                pay();priced+=1;assert amp>=0
                if not amp:continue
                assert age>0;mass+=amp;moment+=amp*age;amin=min(amin,age);amax=max(amax,age);latest+=amp/(2*age.sqrt())
            start=k-(k&-k)+1;j=k-1
            while j>=start:
                pay();priced+=1;m,mo,mi,ma,e=groups[j];shift=end-e;assert shift>=0
                if m:
                    mass+=m;moment+=mo+m*shift;amin=min(amin,mi+shift);amax=max(amax,ma+shift)
                j-=j&-j
            groups[k]=(mass,moment,amin,amax,end);history.append((end,c['roots'][k]))
        priced+=n
    elapsed=time.monotonic()-started;assert elapsed<20
    return dict(cases=out,independent_operations=work,proposed_priced_operations=priced,maximum_enlargement=max(v['ratio'] for v in out),seconds=elapsed)
def run():
    profiles={}
    for opt in ('O0','O2'):
        lines=(ROOT/'incremental-integrated20'/(opt+'-input.txt')).read_text().splitlines();nq=int(lines[1]);q=[tuple(map(B,l.split())) for l in lines[2:2+nq]]
        selected=load(ROOT/'arrival28-slope-contract'/(opt+'-result.json'));coarse=load(ROOT/'arrival-group-coarse-context'/(opt+'-result.json'))
        assert selected['trial']['seconds']<20 and coarse['all_prior_stdout_and_native_bytes_exact']
        profiles[opt]=[evaluate(c,q) for c in contexts(selected['trial'])+contexts(coarse['trial'])]
        assert len(profiles[opt])==3
    for a,b in zip(profiles['O0'],profiles['O2']):assert a['cases']==b['cases']
    result=dict(status='POSITIVE_ROOT_GROUP_SECANT_CONTRACT_ON_ORIGINAL28_AND_BOTH_COARSE_CONTEXTS_BOUNDED',profiles=profiles,
        scope='Conditional fixed positive native frozen roots and chronological frames. Secant convexity gives each exact group bound; publication uses declared real64-scale pads. Native implementation/negative/runtime gates not inferred.',
        production_changed=False,original_periods_launched=0,full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
    print([{k:v for k,v in c.items() if k!='cases'} for c in profiles['O0']])
if __name__=='__main__':run()
