"""Selected analytic-disc/Gauss enclosure contract, separate from native source.

Positive real centres and enclosing complex discs prove an analytic extension
of each fixed contact template. Conditional mpmath arithmetic, not formal IEEE.
All failed proof attempts and analytic point/group visits retain one20000 cap.
"""
import heapq,json,sys,time
from pathlib import Path
import mpmath as mp
from audit_science03_pooled_reference import Oracle,RAW
from run_science03 import sha

class Unsupported(Exception):pass
class Disc:
    def __init__(self,c,r=0):self.c=mp.mpf(c);self.r=mp.mpf(r)
    def __add__(self,y):
        y=disc(y);return Disc(self.c+y.c,self.r+y.r+mp.mpf('1e-40')*(abs(self.c)+abs(y.c)))
    __radd__=__add__
    def __neg__(self):return Disc(-self.c,self.r)
    def __sub__(self,y):return self+-disc(y)
    def __rsub__(self,y):return disc(y)+-self
    def __mul__(self,y):
        y=disc(y);c=self.c*y.c
        return Disc(c,abs(self.c)*y.r+abs(y.c)*self.r+self.r*y.r+mp.mpf('1e-40')*abs(c))
    __rmul__=__mul__
    def __truediv__(self,y):
        y=disc(y)
        if abs(y.c)<=y.r:raise Unsupported('disc pole')
        inv=Disc(1/y.c,y.r/(abs(y.c)*(abs(y.c)-y.r))+mp.mpf('1e-40')/abs(y.c))
        return self*inv
    def __rtruediv__(self,y):return disc(y)/self
    def power(self,p):
        if self.c==self.r==0:return Disc(0)
        if self.c<=self.r:raise Unsupported('disc branch')
        c=self.c**p
        return Disc(c,p*self.r*(self.c-self.r)**(p-1)+mp.mpf('1e-40')*abs(c))
    def upper(self):return abs(self.c)+self.r
def disc(x):return x if isinstance(x,Disc) else Disc(x)

class Enclosure(Oracle):
    def __init__(self,text,limit=20000):
        self.limit=limit;super().__init__(text)
    @property
    def work(self):return self._work
    @work.setter
    def work(self,value):
        self._work=value
        if value>self.limit:raise RuntimeError('work limit')
    def pay(self):
        self.work+=1
        if self.work>20000:raise RuntimeError('work limit')
        if time.monotonic()-self.started>=20:raise RuntimeError('time limit')

    def templates(self,d,z,q):
        H=self.cfg[4];out=[];last=None;birth=None
        for g,group in enumerate(self.groups):
            self.pay();f=group[0];span=f['t1']-f['t0']
            if q<=f['t0']:break
            end=min(mp.mpf(1),(q-f['t0'])/span)
            A=sum(x['w0'][d] for x in group)-group[1]['c0'][d]
            B=sum(x['w1'][d]-x['w0'][d] for x in group)-(group[1]['c1'][d]-group[1]['c0'][d])
            C=f['c0'][d];D=f['c1'][d]-C
            g0=A-z/H*C;change=B-z/H*D;g1=g0+end*change
            if max(g0,g1)<=0:continue
            root=lambda zz,A=A,B=B,C=C,D=D,span=span,t=f['t0']:t+span*(-(A-zz/H*C)/(B-zz/H*D))
            start=(lambda zz,t=f['t0']:disc(t)) if g0>0 else root
            stop=(lambda zz,t=f['t0']+span*end:disc(t)) if g1>0 else root
            s=start(Disc(z)).c;e=stop(Disc(z)).c
            if e<=s:continue
            if last is None or s!=last:
                birth=(g,start);is_new=True
            else:is_new=False
            out.append((g,start,stop,birth,is_new))
            last=e
        return out

    def modulus(self,d,z,r,q,templates):
        ts,tr,sm,alpha,H,diam,p1,p2,M=self.cfg
        Z=Disc(z,r);bound=mp.mpf(0)
        for g,start,stop,(bg,birth),new in templates:
            self.pay();f=self.groups[g][0];bf=self.groups[bg][0]
            b=birth(Z);s=start(Z);e=stop(Z)
            theta=bf['th0']+(b-bf['t0'])/(bf['t1']-bf['t0'])*(bf['th1']-bf['th0'])
            S=((ts-theta)/(ts-tr)).power(alpha)*sm
            u0=Disc(0) if new else (s-b).power(mp.mpf('.5'))
            u1=(e-b).power(mp.mpf('.5'))
            if u0.c>u1.c:raise Unsupported('age order')
            dv=(sum(f['c1'])-sum(f['c0']))/(f['t1']-f['t0'])
            # Straight complex root-age contour: real centre stays in[u0,u1],
            # radius<=max(r0,r1). Its whole radicand disc stays right of zero.
            ur=max(u0.r,u1.r);um=max(abs(u0.c),abs(u1.c))
            gamma0=1-(sum(f['c0'])+dv*(b.c+u0.c*u0.c-f['t0']))/H
            gamma1=1-(sum(f['c0'])+dv*(b.c+u1.c*u1.c-f['t0']))/H
            uncertainty=abs(dv)/H*(b.r+2*um*ur+ur*ur)+mp.mpf('1e-38')
            if min(gamma0,gamma1)<=uncertainty:raise Unsupported('geometry branch')
            norm_gamma=mp.sqrt(max(gamma0,gamma1)+uncertainty)
            bound+=S.upper()*4*(p1,p2)[d]/diam*H/M*(u1-u0).upper()*norm_gamma
        return bound

    def knots(self,d,q):
        H=self.cfg[4];knots={mp.mpf(0),H}
        for group in self.groups:
            self.pay();f=group[0]
            if f['t0']>=q:break
            for u in (mp.mpf(0),min(mp.mpf(1),(q-f['t0'])/(f['t1']-f['t0']))):
                C=(1-u)*f['c0'][d]+u*f['c1'][d]
                W=sum((1-u)*g['w0'][d]+u*g['w1'][d] for g in group)
                below=(1-u)*group[1]['c0'][d]+u*group[1]['c1'][d]
                if C<=0:raise Unsupported('absent selected node')
                knots.add(H*min(mp.mpf(1),max(mp.mpf(0),(W-below)/C)))
        return sorted(knots)

def run(mode='calibrated',day='4',work_limit=20000,panel_limit=256):
    mp.mp.dps=50
    work_limit=int(work_limit);panel_limit=int(panel_limit)
    assert 1<=work_limit<=20000 and 1<=panel_limit<=256
    src=RAW/'O0-result.json';r=json.loads(src.read_text());o=Enclosure(r['runs'][f'{mode}-8']['stdout'],work_limit);q=mp.mpf(day)
    # Rule construction is preparation, charged as one selected rule input.
    o.pay();nodes,weights=mp.gauss_quadrature(16,'legendre')
    H=o.cfg[4];sm=o.cfg[2];diam=o.cfg[5];M=o.cfg[8];rho=mp.mpf(4);serial=0;heap=[];attempts=0
    def panel(d,a,b,depth,template):
        nonlocal attempts,serial
        o.pay();attempts+=1;mid=(a+b)/2;width=b-a
        upper=len(o.groups)*sm*4*o.cfg[6+d]/diam*H/M*mp.sqrt(q-o.groups[0][0]['t0'])
        value=upper*width/(2*H);error=value;method='positive_range'
        try:
            # The Bernstein ellipse lies inside this complex disc.
            norm=o.modulus(d,mid,width/4*(rho+1/rho),q,template)
            bound=4*width/H*norm*rho**(-32)/(1-1/rho)
            sampled=mp.fsum(w*o.point(d,mid+width*x/2,q)[0] for x,w in zip(nodes,weights))*width/(2*H)
            bound+=mp.mpf('1e-35')*width/H*(1+abs(sampled))
            if bound<error:value=sampled;error=bound;method='analytic_gauss'
        except Unsupported:pass
        serial+=1
        return (-error,serial,dict(domain=d,left=a,right=b,depth=depth,value=value,error=error,method=method,template=template))
    failure=None
    try:
        for d in range(2):
            knots=o.knots(d,q)
            for a,b in zip(knots,knots[1:]):
                template=o.templates(d,(a+b)/2,q);heapq.heappush(heap,panel(d,a,b,0,template))
        while -sum(x[0] for x in heap)>mp.mpf('2e-15'):
            if len(heap)>=panel_limit:raise RuntimeError('panel limit')
            _,_,p=heapq.heappop(heap)
            if p['depth']>=64:raise RuntimeError('depth limit')
            mid=(p['left']+p['right'])/2
            children=[panel(p['domain'],a,b,p['depth']+1,p['template']) for a,b in ((p['left'],mid),(mid,p['right']))]
            for child in children:heapq.heappush(heap,child)
    except RuntimeError as e:failure=str(e)
    if failure:
        result=dict(status='REFUSED',reason=failure,work=o.work,panels=len(heap),attempts=attempts,seconds=time.monotonic()-o.started)
    else:
        value=sum(p[2]['value'] for p in heap);error=-sum(p[0] for p in heap)
        oracle=json.loads(json.loads((RAW/f'oracle-{mode}-{day}.json').read_text())['stdout'])
        difference=abs(value-mp.mpf(oracle['value']))
        assert difference<=error,(difference,error)
        result=dict(status='SELECTED_ANALYTIC_DISC_GAUSS_ENCLOSURE_PASS',work=o.work,panels=len(heap),attempts=attempts,
            seconds=time.monotonic()-o.started,value=str(value),allowance=str(error),independent_error=str(difference),
            range_tails=sum(p[2]['method']=='positive_range' for p in heap),maximum_depth=max(p[2]['depth'] for p in heap))
    result.update(mode=mode,day=day,work_limit=work_limit,panel_limit=panel_limit,native_record_sha256=sha(src),script_sha256=sha(__file__),rho=str(rho),gauss_points=16,dps=mp.mp.dps,
        arithmetic='Conditional high-precision complex-disc/Gauss contract. Not a formal IEEE/libm proof or native implementation.',
        current_native_rule_certified=False,production_changed=False,original_periods_launched=0,full_macro_goal_achieved=False)
    folder=RAW/'outer-enclosure';folder.mkdir(exist_ok=True)
    number=1
    while (folder/f'{mode}-{day}-{number:03d}.json').exists():number+=1
    (folder/f'{mode}-{day}-{number:03d}.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':run(*sys.argv[1:])
