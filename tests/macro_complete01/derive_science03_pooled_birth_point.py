"""Independent same-prefix clipped production, preserving every actual birth."""
import json,sys,time
from fractions import Fraction as F
from pathlib import Path
import mpmath as mp
from audit_science03_pooled_reference import Oracle
from audit_science03_pooled_stock_native import parse
from qualify_science03_pooled_enclosure import actual
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-birth-point-source';RAW.mkdir(exist_ok=True)
class Window(Oracle):
    def clipped(self,d,z,begin,q,wrong_reset=False):
        ts,tr,sm,alpha,H,diam,p1,p2,M=self.cfg
        total=mp.mpf(0);last=None;birth=None
        for group in self.groups:
            self.work+=1;assert self.work<=20000 and time.monotonic()-self.started<20
            f=group[0];span=f['t1']-f['t0']
            if q<=f['t0']:break
            end=min(mp.mpf(1),(q-f['t0'])/span)
            A=sum(g['w0'][d] for g in group)-group[1]['c0'][d]-z/H*f['c0'][d]
            B=sum(g['w1'][d]-g['w0'][d] for g in group)-(group[1]['c1'][d]-group[1]['c0'][d])-z/H*(f['c1'][d]-f['c0'][d])
            if max(A,A+end*B)<=0:continue
            start=f['t0']+span*(0 if A>0 else -A/B)
            stop=f['t0']+span*(end if A+end*B>0 else -A/B)
            if stop<=start:continue
            if last is None or start!=last:
                birth=start;theta=f['th0']+(birth-f['t0'])/span*(f['th1']-f['th0'])
                S=sm*((ts-theta)/(ts-tr))**alpha
            last=stop
            start=max(start,begin)
            if stop<=start:continue
            b=start if wrong_reset else birth
            dv=(sum(f['c1'])-sum(f['c0']))/span
            aa=1-(sum(f['c0'])+dv*(b-f['t0']))/H;bb=-dv/H
            def primitive(u):
                if bb==0:return mp.sqrt(aa)*u
                root=mp.sqrt(aa+bb*u*u)
                if bb>0:return (u*root+aa/mp.sqrt(bb)*mp.asinh(u*mp.sqrt(bb/aa)))/2
                return (u*root+aa/mp.sqrt(-bb)*mp.asin(u*mp.sqrt(-bb/aa)))/2
            total+=S*4*(p1,p2)[d]/diam*H/M*(primitive(mp.sqrt(stop-b))-primitive(mp.sqrt(start-b)))
        return total
    def full_window(self,begin,q):
        H=self.cfg[4];total=mp.mpf(0);error=mp.mpf(0)
        for d in range(2):
            knots={mp.mpf(0),H}
            for group in self.groups:
                f=group[0]
                if f['t0']>=q:break
                times=[f['t0'],min(q,f['t1'])]
                if f['t0']<begin<min(q,f['t1']):times.append(begin)
                for t in times:
                    u=(t-f['t0'])/(f['t1']-f['t0'])
                    C=(1-u)*f['c0'][d]+u*f['c1'][d]
                    W=sum((1-u)*g['w0'][d]+u*g['w1'][d] for g in group)
                    below=(1-u)*group[1]['c0'][d]+u*group[1]['c1'][d]
                    knots.add(H*min(mp.mpf(1),max(mp.mpf(0),(W-below)/C)))
            knots=sorted(knots)
            for a,b in zip(knots,knots[1:]):
                v,e=mp.quad(lambda z:self.clipped(d,z,begin,q),[a,b],method='tanh-sinh',error=True,maxdegree=6)
                total+=v/H;error+=e/H
        return total,error
def run(height='.3',domain='2'):
    mp.mp.dps=60;height=float(height);assert height in (.3,)
    previous=json.loads(actual('SCIENCE03_POOLED_NATIVE_FACTORED_EVIDENCE.zip','qualification.json'))
    owner=ROOT/'pooled-reference-publication/O0-result.json';input=Path(json.loads(owner.read_text())['input']);data=parse(input.read_bytes());group=data['frames'][-2:]
    t0,t1=map(F.from_float,group[0]['time'][:2]);d=int(domain)-1;x=F.from_float(height)
    A=sum(F.from_float(f['water_begin'][d]) for f in group)-F.from_float(group[1]['capacity_begin'][d])
    E=sum(F.from_float(f['water_end'][d]) for f in group)-F.from_float(group[1]['capacity_end'][d])
    C=F.from_float(group[0]['capacity_begin'][d]);D=F.from_float(group[0]['capacity_end'][d])-C;B=E-A
    exact=t0+(t1-t0)*(x*C-A)/(B-x*D);begin=mp.mpf(exact.numerator)/exact.denominator;q=mp.mpf(4)
    record=ROOT/'pooled-reference/O0-result.json';text=json.loads(record.read_text())['runs']['calibrated-8']['stdout'];o=Window(text)
    value,estimate=o.full_window(begin,q)
    at_begin,begin_estimate=o.full(begin);at_end=mp.mpf(previous['oracles']['end']['value'])
    difference=abs(value-(at_end-at_begin));assert difference<mp.mpf('1e-45'),difference
    direct=o.clipped(0,mp.mpf(float(.1)),begin,q);wrong=o.clipped(0,mp.mpf(float(.1)),begin,q,True)
    assert abs(wrong-direct)>mp.mpf('1e-3')
    result=dict(status='SELECTED_SAME_PREFIX_POSITIVE_TIME_WINDOW_IDENTITY_PASS',height=height,domain=int(domain),window_begin_exact=str(exact),
        value=str(value),estimated_error=str(estimate),absolute_end=str(at_end),absolute_begin=str(at_begin),begin_estimate=str(begin_estimate),
        identity_error=str(difference),wrong_clock_reset_error=str(abs(wrong-direct)),work=o.work,seconds=time.monotonic()-o.started,
        source_sha256=sha(__file__),input_sha256=sha(input),record_sha256=sha(record),
        scope='Independent analytic age primitive/tanh-sinh selected identity, not a certified spatial/native rule. Same true birth and S0 retained before window clipping.',
        native_window_qualified=False,production_changed=False,original_periods_launched=0,full_macro_goal_achieved=False)
    assert result['work']<=20000 and result['seconds']<20
    name='identity-d'+str(domain)+'-'+str(height).replace('.','p');i=1
    while (RAW/f'{name}-{i:03d}.json').exists():i+=1
    (RAW/f'{name}-{i:03d}.json').write_text(json.dumps(result,indent=2)+'\n')
    (RAW/('source-'+sha(__file__)+'.py')).write_bytes(Path(__file__).read_bytes());print(json.dumps(result,indent=2))
if __name__=='__main__':run(*sys.argv[1:])
