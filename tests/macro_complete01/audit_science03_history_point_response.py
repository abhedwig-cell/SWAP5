"""Independent Decimal100 checks of actual native reference-point inputs and outputs."""
import json,math,time
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from audit_science03_history_prefix_functional import B,rows,load

RAW=PREVIOUS.parent/'history-point-response'
EPS=D(2)**-52

def profile(r,n):
    started=time.monotonic();rec=r['runs'][str(n)];trial=rec['trial'];work=0
    def pay():
        nonlocal work
        work+=1;assert work<=20000
    with localcontext() as ctx:
        ctx.prec=100
        base,epoch,M,C,T0=map(B,rows(trial,'PREFIX_OWNER')[0])
        ts,tr,smax,alpha,height,diam,wall=map(B,rows(trial,'PREFIX_CONFIG')[0])
        h,theta,w0,wmin,wet=map(B,rows(trial,'POINT_COMMON_INPUT')[0]);gap=ts-theta
        frames=[list(map(B,x[3:])) for x in rows(trial,'PREFIX_FRAME')]
        inp=Path(trial['argv'][1]);assert sha(inp)==r['fixture_sha256']
        lines=inp.read_text().splitlines();quadrature=[tuple(map(B,l.split())) for l in lines[2:2+int(lines[1])]]
        gamma=4*wall/diam*(1-C/height).sqrt();A=gamma*smax/(ts-tr)**alpha
        dc=8*wall/diam**2*(B(.33)+(1-B(.33))*(1-(gap/(ts-tr))**alpha))
        initial=A*(ts-frames[0][2])**alpha*w0/M
        def clock(day):
            value=initial*(day-epoch).sqrt();pay()
            for f in frames:
                ta,tb,th0,th1,_,_,_,_,wa,wb=f;pay()
                if day<=ta:break
                if wb==wa:continue
                span=tb-ta;rfrac=min(D(1),(day-ta)/span);width=(wb-wa)*rfrac
                elapsed=min(day-ta,span)
                for x,w in quadrature:
                    pay();u=(x+1)/2;birthgap=ts-th0+(th0-th1)*rfrac*(1-u*u)
                    lag=day-min(day,tb)+elapsed*u*u
                    value+=A/M*width*w*u*birthgap**alpha*lag.sqrt()
            return value
        births={};birth_checks=[]
        for row in rows(trial,'POINT_BIRTH'):
            i=int(row[0]);z,b,tb,err=map(B,row[1:5]);paid=int(row[5]);pay()
            if z<=w0:
                exact=epoch;assert b==epoch and tb==err==0
            else:
                f=next(f for f in frames if f[9]>f[8] and f[8]<=z<=f[9])
                exact=f[0]+(f[1]-f[0])*(z-f[8])/(f[9]-f[8])
                assert abs(b-exact)<=2*B(math.ulp(float(b)))
                assert abs(tb-clock(b))<=err+D('1e-75')
            births[i]=(z,b,tb,err,abs(b-exact))
            birth_checks.append(dict(index=i,height=str(z),native_birth=str(b),affine_birth_rounding_days=str(abs(b-exact)),reference_allowance=str(err),native_cumulative_work=paid))
        result=[];previous_paid=int(rows(trial,'POINT_BUILD')[0][1]);cached={};sorption=darcy=0
        for row in rows(trial,'POINT_RESPONSE'):
            ti,pi=map(int,row[:2]);day,T,Te,pnative,dnative,qnative=map(B,row[2:8]);fee,paid,pwin,dwin=map(int,row[8:]);pay()
            assert fee==1 and previous_paid<paid<=20000;previous_paid=paid
            if ti not in cached:cached[ti]=clock(day)
            assert abs(T-cached[ti])<=Te+D('1e-75')
            z,b,tb,be,bd=births[pi];age=day-b;assert age>bd and gap+T-tb>0
            phi=A*(gap+T-tb)**alpha/(2*age.sqrt());Darc=dc*(wet-z-h)
            # Conditional binary64/libm guard, distinct from the source clock allowances.
            roundoff=128*EPS*(abs(phi)+abs(Darc))+A*alpha*gap**(alpha-1)*32*EPS*(abs(ts)+abs(theta)+abs(T)+abs(tb))/(2*age.sqrt())
            assert abs(pnative-phi)<=roundoff and abs(dnative-Darc)<=roundoff
            assert abs(qnative-max(phi,Darc))<=roundoff
            assert (pwin,dwin)==((1,0) if pnative>=dnative else (0,1));sorption+=pwin;darcy+=dwin
            low=A*max(D(0),gap+T-Te-tb-be)**alpha/(2*(age+bd).sqrt())
            high=A*(gap+T+Te-max(D(0),tb-be))**alpha/(2*(age-bd).sqrt())
            response_error=max(abs(phi-low),abs(high-phi))+roundoff
            result.append(dict(time_index=ti,point_index=pi,day=str(day),height=str(z),birth=str(b),birth_reference=str(tb),clock=str(T),
                sorptivity=str(phi),darcy=str(Darc),native_response=str(qnative),point_response_allowance=str(response_error),
                native_cumulative_work=paid,sorptivity_winner=pwin))
        assert sorption==4 and darcy==12
        assert previous_paid==int(rows(trial,'PREFIX_READ_ONLY_PASS')[0][0])
        assert 'POINT_NEGATIVE_CONTROLS_PASS' in trial['stdout']
        assert sha(Path(r['folder'])/str(n)/'roundtrip.bin')==rec['input_sha256']
        out=dict(steps=n,native_work=previous_paid,independent_operations=work,sorptivity_winners=sorption,darcy_winners=darcy,
            birth_checks=birth_checks,points=result,input_sha256=rec['input_sha256'],component_sha256=sha(Path(r['folder'])/str(n)/'component.bin'))
    assert time.monotonic()-started<20 and trial['seconds']<20
    return out

def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));assert r['all_native_roundtrips_exact'] and r['all_original_component_bytes_exact']
        profiles[opt]=[profile(r,n) for n in (16,32,64,128)]
    assert profiles['O0']==profiles['O2']
    result=dict(status='EXPLICIT_NATIVE_POINT_LAW_AND_ACTUAL_BIRTH_REFERENCE_CONTROLS_PASS_O0_O2',profiles=profiles,
        scope='Four native owners, four material coordinates, four future times. One-point full-height weight is normalized to point response; it does not approximate a wall integral. Common matrix input, frozen geometry, no new material or publication.',
        mathematical_scope='Decimal100 checks actual source quadrature and binary inputs. Clock allowances plus affine-birth rounding propagated into individual point bounds; conditional binary64/libm guard is not formal directed rounding.',
        whole_wall_response_bound_validated=False,current198_growing_runtime_flux_validated=False,
        scalar_temporal_metric_added=False,production_changed=False,model_period_invocations=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
    print([(p['steps'],p['native_work'],p['independent_operations']) for p in profiles['O0']])

if __name__=='__main__':run()
