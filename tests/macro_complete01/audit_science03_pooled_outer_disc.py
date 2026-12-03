"""Independent complex-contour controls of the selected analytic norm bound."""
import json,time
import mpmath as mp
from derive_science03_pooled_outer_enclosure import Enclosure,RAW,Disc
from run_science03 import sha

def run():
    mp.mp.dps=65;r=json.loads((RAW/'O0-result.json').read_text());o=Enclosure(r['runs']['calibrated-8']['stdout'])
    x,w=mp.gauss_quadrature(32,'legendre');q=mp.mpf(4);rows=[]
    ts,tr,sm,alpha,H,diam,p1,p2,M=o.cfg
    for d,mid,radius in ((0,mp.mpf('.6'),mp.mpf('.03')),(1,mp.mpf('.25'),mp.mpf('.02'))):
        template=o.templates(d,mid,q);bound=o.modulus(d,mid,radius,q,template)
        for j in (1,3,5,7):
            z=mid+radius*mp.exp(1j*mp.pi*j/4);total=mp.mpc(0)
            # Evaluate the fixed analytic extension along its actual complex
            # root-age contour. No real contact classification is sampled.
            for g,start,stop,(bg,birth),new in template:
                f=o.groups[g][0];bf=o.groups[bg][0]
                # The template lambdas accept scalars through Disc; use exact
                # complex evaluation via a zero-radius algebraic wrapper.
                class Complex:
                    def __init__(self,v):self.c=v
                    def __add__(self,y):return Complex(self.c+(y.c if hasattr(y,'c') else y))
                    __radd__=__add__
                    def __neg__(self):return Complex(-self.c)
                    def __sub__(self,y):return self+-ascomplex(y)
                    def __rsub__(self,y):return ascomplex(y)+-self
                    def __mul__(self,y):return Complex(self.c*(y.c if hasattr(y,'c') else y))
                    __rmul__=__mul__
                    def __truediv__(self,y):return Complex(self.c/(y.c if hasattr(y,'c') else y))
                    def __rtruediv__(self,y):return Complex((y.c if hasattr(y,'c') else y)/self.c)
                def ascomplex(y):return y if isinstance(y,Complex) else Complex(y.c if isinstance(y,Disc) else y)
                Z=Complex(z);b=birth(Z).c;s=start(Z).c;e=stop(Z).c
                theta=bf['th0']+(b-bf['t0'])/(bf['t1']-bf['t0'])*(bf['th1']-bf['th0'])
                S=sm*((ts-theta)/(ts-tr))**alpha
                u0=mp.mpf(0) if new else mp.sqrt(s-b);u1=mp.sqrt(e-b)
                slope=(sum(f['c1'])-sum(f['c0']))/(f['t1']-f['t0'])
                integral=mp.mpc(0)
                for a,weight in zip(x,w):
                    o.pay();u=u0+(u1-u0)*(a+1)/2
                    integral+=weight*mp.sqrt(1-(sum(f['c0'])+slope*(b+u*u-f['t0']))/H)
                total+=S*4*(p1,p2)[d]/diam*H/M*(u1-u0)*integral/2
            assert abs(total)<=bound
            rows.append(dict(domain=d+1,angle_pi_over4=j,bound=str(bound),complex_modulus=str(abs(total))))
    result=dict(status='SELECTED_COMPLEX_CONTOUR_NORM_CONTROLS_PASS',rows=rows,work=o.work,seconds=time.monotonic()-o.started,
        script_sha256=sha(__file__),contract_script_sha256=sha('tests/macro_complete01/derive_science03_pooled_outer_enclosure.py'),
        scope='Numerical controls of the analytic norm derivation, not proof by sampling.',full_macro_goal_achieved=False)
    (RAW/'outer-enclosure/complex-disc-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

if __name__=='__main__':run()
