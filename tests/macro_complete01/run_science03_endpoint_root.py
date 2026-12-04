"""Small real native endpoint-expression closure, selected original16 factors."""
import json,sys,time
from fractions import Fraction as F
from pathlib import Path
import mpmath as mp
from derive_science03_pooled_root_factors import TimeMap,constant,polynomial,evaluate,factor,m
from audit_science03_pooled_stock_native import parse
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
from run_science03_pooled_geometry_integral import quad
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-native-endpoint-root';RAW.mkdir(exist_ok=True)

def cases():
    p=Path(json.loads((ROOT/'pooled-reference-publication/O0-result.json').read_text())['input'])
    data=parse(p.read_bytes());raw=[]
    for i in range(0,len(data['frames']),2):
        group=data['frames'][i:i+2];t0,t1=map(F.from_float,group[0]['time'][:2]);domains=[]
        for d in range(2):
            A=sum(F.from_float(f['water_begin'][d]) for f in group)-F.from_float(group[1]['capacity_begin'][d])
            end=sum(F.from_float(f['water_end'][d]) for f in group)-F.from_float(group[1]['capacity_end'][d])
            C=F.from_float(group[0]['capacity_begin'][d]);D=F.from_float(group[0]['capacity_end'][d])-C
            B=end-A;domains.append((A,B,C,D,TimeMap(t0*B-(t1-t0)*A,-t0*D+(t1-t0)*C,B,-D)))
        raw.append((t0,t1,domains))
    out=[]
    for kind,query in (('end',F(4)),('birth',raw[-1][2][1][-1].at(F.from_float(.1)))):
        for d in range(2):
            cuts={F(0),F(1)}
            for t0,t1,domains in raw:
                if t0>=query:break
                A,B,C,D,_=domains[d]
                for f in (F(0),(min(query,t1)-t0)/(t1-t0)):cuts.add(min(F(1),max(F(0),(A+f*B)/(C+f*D))))
            cuts=sorted(cuts)
            for lo,hi in zip(cuts,cuts[1:]):
                mid=(lo+hi)/2;last=None;birth=None
                for g,(t0,t1,domains) in enumerate(raw):
                    if t0>=query:break
                    A,B,C,D,root=domains[d];f=(min(query,t1)-t0)/(t1-t0)
                    g0=A-mid*C;g1=g0+f*(B-mid*D)
                    if max(g0,g1)<=0:continue
                    start=constant(t0) if g0>0 else root;stop=constant(min(query,t1)) if g1>0 else root
                    if stop.at(mid)<=start.at(mid):continue
                    if last is None or start.at(mid)!=last:birth=start
                    last=stop.at(mid)
                    for age,t in (('age0',start),('age1',stop)):
                        numerator=polynomial(t,birth)
                        if not any(numerator):continue
                        side='lo' if evaluate(numerator,lo)==0 else 'hi' if evaluate(numerator,hi)==0 else None
                        if side is None:continue
                        endpoint=lo if side=='lo' else hi;quotient=factor(numerator,endpoint);k=1
                        if evaluate(quotient,endpoint)==0:quotient=factor(quotient,endpoint);k=2
                        # Selected roots must be genuine finite shared-time roots.
                        assert t.d0+t.d1*endpoint!=0 and birth.d0+birth.d1*endpoint!=0
                        assert t.at(endpoint)==birth.at(endpoint)
                        out.append(dict(kind=kind,domain=d+1,strip=[str(lo),str(hi)],group=g+1,age=age,side=side,multiplicity=k,
                            numerator=list(map(str,numerator)),quotient=list(map(str,quotient)),denominator=[str(t.d0),str(t.d1),str(birth.d0),str(birth.d1)],
                            shared_endpoint_day=str(t.at(endpoint)),values=[lo,hi,F(3,100) if side=='lo' else F(97,100),F(4,100),*quotient[:2],t.d0,t.d1,birth.d0,birth.d1]))
    assert len(out)==16
    original=json.loads((ROOT/'pooled-transform-contract/root-factors.json').read_text())['cases']
    for a,b in zip(out,original):
        assert all(a[k]==b[k] for k in ('domain','strip','group','age','side','multiplicity','numerator','quotient'))
    return out,p

def run(opt):
    assert opt in ('O0','O2');mp.mp.dps=90;selected,input=cases();number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-endpoint-root-{number:03d}';worker.mkdir()
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(worker),'-J'+str(worker)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    r=dict(folder=str(dest),fresh_objects=[],flags=flags,compiler_sha256=sha(COMPILER),input=str(input),input_sha256=sha(input));objects=[]
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    for label in ('src/process/macropore/mod_macropore_reference_disc.f90','src/process/macropore/mod_macropore_reference_endpoint_root.f90','tests/macro_complete01/science03_endpoint_root_probe.f90'):
        p=REPO/label;s=worker/p.name;s.write_bytes(p.read_bytes());obj=worker/(p.stem+'.o');cr=command([COMPILER,*flags,'-c',s,'-o',obj],worker)
        row=dict(source=str(s),source_sha256=sha(s),compile=cr);r['fresh_objects'].append(row);persist();assert cr['returncode']==0,cr
        row.update(object=str(obj),object_sha256=sha(obj),modules={str(p):sha(p) for p in worker.glob('*.mod')});objects.append(obj)
    exe=worker/'endpoint.exe';r['link']=command([COMPILER,*flags,*objects,'-o',exe],worker);persist();assert r['link']['returncode']==0,r['link']
    r.update(executable=str(exe),executable_sha256=sha(exe));file=dest/'cases.txt'
    file.write_text('16\n'+'\n'.join(' '.join([str(int(c['side']=='hi')),str(c['multiplicity']),*[mp.nstr(m(v),80) for v in c['values']]]) for c in selected)+'\n')
    r['trial']=command([exe,file],worker);persist();assert r['trial']['returncode']==0,r['trial']
    started=time.monotonic();work=0;audits=[]
    for line in r['trial']['stdout'].splitlines():
        t=line.split()
        if t[0]!='ENDPOINT_ROOT':continue
        i=int(t[1]);centre,radius=map(quad,t[2:]);c=selected[i-1]
        lo,hi,uc,ur,*_=map(m,c['values']);q0,q1=map(lambda x:m(F(x)),c['quotient'][:2]);a,b,e,f=map(lambda x:m(F(x)),c['denominator'])
        maximum=mp.mpf(0);identity_error=mp.mpf(0);p0,p1,p2=map(lambda x:m(F(x)),c['numerator']);k=c['multiplicity']
        for j in range(32):
            work+=1;assert work<=20000 and time.monotonic()-started<20
            u=uc+ur*mp.exp(1j*mp.pi*j/16);v=u if c['side']=='lo' else 1-u
            x=lo+(hi-lo)*u**4*(35+u*(-84+u*(70-20*u)))
            den=(a+b*x)*(e+f*x);rest=(q0+q1*x)/den*((-1)**k if c['side']=='hi' else 1)*(hi-lo)**k
            rest*=(35+v*(-84+v*(70-20*v)))**k;truth=v**(2*k)*mp.sqrt(rest)
            err=abs(truth**2-(p0+x*(p1+x*p2))/den);assert err<mp.mpf('1e-75')*max(1,abs(truth)**2)
            identity_error=max(identity_error,err);maximum=max(maximum,abs(truth-centre));assert abs(truth-centre)<=radius,(i,maximum,radius)
        c.pop('values');audits.append(dict(case=c,centre=str(centre),radius=str(radius),maximum=str(maximum),identity_error=str(identity_error)))
    assert len(audits)==16 and 'ENDPOINT_ROOT_INVALID_MULTIPLICITY_AND_POLE_REFUSED' in r['trial']['stdout']
    r['audit']=dict(cases=audits,work=work,seconds=time.monotonic()-started,mpmath_version=mp.__version__,
        physical_factor_eligibility_implemented=False,complete_native_integral_qualified=False,production_changed=False,original_periods_launched=0,full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/f'{opt}-result.json'):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'SELECTED_NATIVE_ENDPOINT_ROOT_EXPRESSION_PASS',work)
if __name__=='__main__':run(sys.argv[1])
