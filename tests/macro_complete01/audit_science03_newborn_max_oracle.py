"""Independent hyperbolic references/Gauss28 on accepted source support.

The partition and analytic norm certificate are explicitly imported proof
inputs. This verifies values with a different reference evaluator/rule; it is
not a fresh native full-source cost claim or a proof from order comparison.
"""
import json,time
from pathlib import Path
import mpmath as mp
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from science03_hyperbolic_window_context import HyperbolicWindow,m
from audit_science03_pooled_stock_native import parse
RAW=PREVIOUS.parent/'newborn-max'
def run():
    mp.mp.dps=75;started=time.monotonic();native=json.loads((PREVIOUS.parent/'cached-positive-profile/O0-result.json').read_text());input=Path(native['input']);data=parse(input.read_bytes())
    record=PREVIOUS.parent/'pooled-reference/O0-result.json';text=json.loads(record.read_text())['runs']['calibrated-8']['stdout'];ctx=HyperbolicWindow(input.read_bytes(),text);o=ctx.o
    owner=json.loads((RAW/'max-006.json').read_text());ts,tr,sm,alpha,H,diam,p1,p2,M=o.cfg;t0,q,domains=ctx.raw[-1];span=m(q-t0);t0=m(t0);q=m(q)
    deficit=ts-mp.mpf(data['frames'][-2]['time'][3]);gamma=mp.sqrt(1-sum(o.groups[-1][0]['c1'])/H);walls=[4*p/diam*gamma for p in (p1,p2)]
    moisture=mp.mpf(float(.33))+(1-mp.mpf(float(.33)))*(1-(deficit/(ts-tr))**alpha);bulk=[8*mp.mpf(float(.15))*p/diam**2*moisture*100 for p in (p1,p2)];heads=[]
    for _ in range(12):o.pay()
    for d in range(2):
        rem=sum(data['water'][d::2]);gwl=0.
        for j in (1,0):
            c=data['capacity'][2*j+d]
            if rem>=c:rem-=c;gwl+=1.
            else:gwl+=rem/c;break
        heads.append(mp.mpf(gwl-1))
    o.pay();nodes,weights=mp.gauss_quadrature(28,'legendre');values=[mp.mpf(0),mp.mpf(0)];errors=[mp.mpf(0),mp.mpf(0)];points=[]
    for panel in owner['panels']:
        o.pay();chart=owner['charts'][panel['chart']];lo,hi=map(mp.mpf,(chart['lo'],chart['hi']));a,b=map(mp.mpf,(panel['left'],panel['right']));width=b-a
        for x,w in zip(nodes,weights):
            v=(a+b)/2+width*x/2;R=lo+(hi-lo)*v;born=q-R*R;before=o.work;reference,error=ctx.evaluate(born);parts=[]
            for d in chart['active']:
                o.pay();A,B,C,D=map(m,domains[d]);f=(born-t0)/span;Fd=(B*C-A*D)/(span*(C+f*D)**2);gap=deficit+reference
                phi=walls[d]*sm*(gap/(ts-tr))**alpha*Fd*H*(hi-lo)
                pe=walls[d]*sm/(ts-tr)**alpha*alpha*(gap-error)**(alpha-1)*error*Fd*H*(hi-lo)+mp.mpf('1e-35')
                values[d]+=w*phi*width/2;errors[d]+=w*pe*width/2;parts.append(dict(domain=d+1,value=str(phi),allowance=str(pe)))
            points.append(dict(root=str(R),birth=str(born),reference=str(reference),reference_error=str(error),work=o.work-before,parts=parts))
        for d in range(2):errors[d]+=4*width*mp.mpf(panel['proof']['domain_moduli'][d])*mp.mpf(4)**(-56)/(1-mp.mpf('.25'))
    # Recompute Darcy by an independent two-point positive Gauss integral
    # in physical HEIGHT, using complements of the imported chosen-phi set.
    for d in range(2):
        A,B,C,D=map(m,domains[d]);E=t0 if A>=0 else t0-span*A/B;rmax=mp.sqrt(q-E)
        chosen=[list(map(mp.mpf,p)) for p in owner['chosen_phi'][d]];cursor=mp.mpf(0);complement=[]
        for a,b in chosen:
            if cursor<a:complement.append((cursor,a))
            cursor=b
        if cursor<rmax:complement.append((cursor,rmax))
        for a,b in complement:
            o.pay()
            def height(R):
                f=(q-R*R-t0)/span;return H*(A+f*B)/(C+f*D)
            za,zb=height(a),height(b);mean=(za+zb)/2;half=(za-zb)/2
            for x in (-1/mp.sqrt(3),1/mp.sqrt(3)):
                o.pay();z=mean+half*x;values[d]+=half*bulk[d]*(heads[d]-z-mp.mpf(float(-.2)))
            errors[d]+=mp.mpf('1e-30')
        errors[d]+=mp.mpf(owner['max_excess_bounds'][d])
        # The old-wall winning branch comes from the explicit imported
        # history certificate; recompute its physical-height integral.
        for old in owner['old_max_proof']:
            if old['domain']!=d+1:continue
            o.pay();height=mp.mpf(old['height']);half=height/2
            for x in (-1/mp.sqrt(3),1/mp.sqrt(3)):
                o.pay();z=half+half*x;values[d]+=half*bulk[d]*(heads[d]-z-mp.mpf(float(-.2)))
            errors[d]+=mp.mpf('1e-30')

    differences=[abs(values[d]-mp.mpf(owner['domain_values'][d])) for d in range(2)]
    assert all(v<=errors[d]+mp.mpf(owner['domain_allowances'][d]) for d,v in enumerate(differences))
    result=dict(status='INDEPENDENT_HYPERBOLIC_GAUSS28_HEIGHT_DARCY_CROSSCHECK_PASS',work=o.work,seconds=time.monotonic()-started,
        values=list(map(str,values)),allowances=list(map(str,errors)),differences=list(map(str,differences)),points=points,
        imported_proof_roles=['Current chosen-phi support and positive max excess','Analytic source moduli, applicable to idealGauss28','Old-wall history/dominance certificate; Darcy integral recomputed'],
        fresh_full_source_budget_qualified=False,input_sha256=sha(input),record_sha256=sha(record),source_sha256=sha(__file__),original_periods_launched=0,full_macro_goal_achieved=False)
    assert result['work']<=20000 and result['seconds']<20
    i=1
    while (RAW/f'oracle-{i:03d}.json').exists():i+=1
    (RAW/f'oracle-{i:03d}.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],result['work'],result['seconds'],result['differences'])
if __name__=='__main__':run()
