"""Independent pooled-stock sign windows and analytic age integral, no native calls.

Each selected full-wall oracle is a separate <=20s/20000-piece route. The
mpmath spatial quadrature estimate is not a universal spatial certificate.
"""
import json,re,sys,time
from pathlib import Path
import mpmath as mp
from run_science03 import command,sha
from run_science03_cold_material import PREVIOUS

RAW=PREVIOUS.parent/'pooled-reference'
def binary(text):return mp.mpf(float(text))
def number(text):
    # Fortran omits E for a three-digit exponent.
    return mp.mpf(re.sub(r'(?<=\d)([+-]\d{3})$',r'E\1',text))

class Oracle:
    def __init__(self,text):
        self.frames=[];self.work=0;self.started=time.monotonic()
        for line in text.splitlines():
            t=line.split()
            if t and t[0]=='REFERENCE_CONFIG':self.cfg=list(map(binary,t[1:]))
            if t and t[0]=='REFERENCE_FRAME':
                v=list(map(binary,t[3:]));self.frames.append(dict(node=int(t[2]),t0=v[0],t1=v[1],th0=v[2],th1=v[3],c0=v[4:6],c1=v[6:8],w0=v[8:10],w1=v[10:12]))
        self.groups=[self.frames[i:i+2] for i in range(0,len(self.frames),2)]

    def point(self,d,z,q):
        ts,tr,sm,alpha,H,diam,p1,p2,M=self.cfg
        total=mp.mpf(0);last=None;birth=mp.mpf(0);events=0;active=False
        for group in self.groups:
            self.work+=1
            assert self.work<=20000,'independent oracle work cap'
            assert time.monotonic()-self.started<20,'independent oracle time cap'
            f=group[0];span=f['t1']-f['t0']
            if q<=f['t0']:break
            end=min(mp.mpf(1),(q-f['t0'])/span)
            # Independent column equation, before clamping a cell's water.
            W0=sum(g['w0'][d] for g in group);W1=sum(g['w1'][d] for g in group)
            below0=group[1]['c0'][d];below1=group[1]['c1'][d]
            g0=W0-below0-z/H*f['c0'][d]
            slope=(W1-W0)-(below1-below0)-z/H*(f['c1'][d]-f['c0'][d])
            gend=g0+slope*end
            if max(g0,gend)<=0:continue
            a=mp.mpf(0) if g0>0 else -g0/slope
            b=end if gend>0 else -g0/slope
            if b<=a:continue
            start=f['t0']+span*a;stop=f['t0']+span*b
            if last is None or start!=last:
                birth=start;theta=f['th0']+a*(f['th1']-f['th0'])
                S=sm*((ts-theta)/(ts-tr))**alpha;events+=1
            last=stop
            V0=sum(f['c0']);V1=sum(f['c1']);dv=(V1-V0)/span
            # In root-age u, void fraction is A+B*u^2. Exact analytic
            # primitive, separate from the source's bounded Gauss16 rule.
            A=1-(V0+dv*(birth-f['t0']))/H;B=-dv/H
            assert A>0,'selected analytic primitive domain'
            def primitive(u):
                if B==0:return mp.sqrt(A)*u
                root=mp.sqrt(max(mp.mpf(0),A+B*u*u))
                if B>0:return (u*root+A/mp.sqrt(B)*mp.asinh(u*mp.sqrt(B/A)))/2
                return (u*root+A/mp.sqrt(-B)*mp.asin(u*mp.sqrt(-B/A)))/2
            total+=S*4*(p1,p2)[d]/diam*H/M*(primitive(mp.sqrt(stop-birth))-primitive(mp.sqrt(start-birth)))
        # Current wet flag is independent of historical accumulation.
        for group in self.groups:
            f=group[0]
            if not f['t0']<=q<=f['t1']:continue
            u=(q-f['t0'])/(f['t1']-f['t0'])
            C=(1-u)*f['c0'][d]+u*f['c1'][d]
            W=sum((1-u)*g['w0'][d]+u*g['w1'][d] for g in group)
            below=(1-u)*group[1]['c0'][d]+u*group[1]['c1'][d]
            active=W-below-z/H*C>0;break
        return total,birth,events,active

    def full(self,q):
        H=self.cfg[4];total=mp.mpf(0);est=mp.mpf(0)
        for d in range(2):
            knots={mp.mpf(0),H}
            for group in self.groups:
                f=group[0]
                if f['t0']>=q:break
                for u in (mp.mpf(0),min(mp.mpf(1),(q-f['t0'])/(f['t1']-f['t0']))):
                    C=(1-u)*f['c0'][d]+u*f['c1'][d]
                    W=sum((1-u)*g['w0'][d]+u*g['w1'][d] for g in group)
                    below=(1-u)*group[1]['c0'][d]+u*group[1]['c1'][d]
                    knots.add(H*min(mp.mpf(1),max(mp.mpf(0),(W-below)/C)))
            knots=sorted(knots)
            for a,b in zip(knots,knots[1:]):
                value,error=mp.quad(lambda z:self.point(d,z,q)[0], [a,b], method='tanh-sinh',error=True,maxdegree=6)
                total+=value/H;est+=error/H
        return total,est

def child(mode,q):
    mp.mp.dps=45
    native=json.loads((RAW/'O0-result.json').read_text());o=Oracle(native['runs'][f'{mode}-8']['stdout'])
    value,error=o.full(mp.mpf(q))
    print(json.dumps(dict(value=str(value),estimated_error=str(error),work=o.work,seconds=time.monotonic()-o.started,dps=mp.mp.dps,spatial_certificate=False)))

def run():
    mp.mp.dps=65
    variants={o:json.loads((RAW/f'{o}-result.json').read_text()) for o in ('O0','O2')}
    assert variants['O0']['runs'].keys()==variants['O2']['runs'].keys()
    points=[];full=[]
    for mode in ('base','cycle','calibrated'):
        o=Oracle(variants['O0']['runs'][f'{mode}-8']['stdout']);heights=[.1,.8,.1,.3]
        for line in variants['O0']['runs'][f'{mode}-8']['stdout'].splitlines():
            t=line.split()
            if not t or t[0]!='REFERENCE_POINT':continue
            query,domain,i=map(int,t[1:4]);q=binary(t[4]);v=binary(t[5]);allow=mp.mpf(float(number(t[6])));born=number(t[7])
            expected,birth,events,active=o.point(domain-1,mp.mpf(heights[i-1]),q)
            err=abs(expected-v)
            assert t[-2]=='T' and int(t[8])==1
            assert err<=allow, (mode,t,err,allow)
            assert abs(birth-born)<mp.mpf('1e-31') and events==int(t[11]) and active==(t[-1]=='T')
            points.append(dict(mode=mode,query=query,domain=domain,height=heights[i-1],error=str(err),allowance=str(allow),events=events,active=active))
        for q in ([2] if mode=='base' else [2,4]):
            trial=command([sys.executable,'-B',Path(__file__).resolve(),'child',mode,str(q)],RAW)
            p=RAW/f'oracle-{mode}-{q}.json';p.write_text(json.dumps(trial,indent=2)+'\n')
            assert trial['returncode']==0,trial
            oracle=json.loads(trial['stdout']);v=mp.mpf(oracle['value'])
            errors={}
            for key,r in variants['O0']['runs'].items():
                if not key.startswith(mode+'-'):continue
                assert r['stdout']==variants['O2']['runs'][key]['stdout'],key
                row=next(l.split() for l in r['stdout'].splitlines() if l.startswith('REFERENCE_FULL') and int(l.split()[2])==q)
                assert row[-2:]==['T','F'] and int(row[5])==6 and int(row[7])<=20000
                errors[key]=str(abs(binary(row[3])-v))
            full.append(dict(mode=mode,day=q,oracle=oracle,native_errors=errors,route=str(p),route_sha256=sha(p)))
    out=dict(points=points,full=full,mpmath_version=mp.__version__,native_variant_stdout_exact=True,
        input_records={o:dict(path=str(RAW/f'{o}-result.json'),sha256=sha(RAW/f'{o}-result.json')) for o in variants},
        point_allowances_contain_independent_error=True,outer_spatial_error_qualified=False,full_macro_goal_achieved=False)
    (RAW/'independent-audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(points=len(points),full=full),indent=2))

if __name__=='__main__':
    if len(sys.argv)>1:child(sys.argv[2],sys.argv[3])
    else:run()
