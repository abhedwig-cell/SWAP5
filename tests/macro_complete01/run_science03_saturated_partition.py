"""Native physical-wall partition discriminator; no Richards or field periods."""
import json
import math
import sys
from decimal import Decimal as D, localcontext
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_fmr_material import RAW as PREVIOUS

RAW=PREVIOUS.parent/'saturated-partition-native';RAW.mkdir(exist_ok=True)
HERE=Path(__file__).parent


def closed_column_branch(law,n):
    # Independent algebraic branch test, not a native Richards or mixed-phase
    # solution. Strictly positive pivots and original residuals are retained.
    B=lambda x:D.from_float(float(x))
    H=D(2)/n;F=B(.95);E=D(12)/100;depth=B(.2);g=F/H
    kappa=D(24)/100 if law==0 else 1/(D(100)/8+depth**2+10*B(math.log(10))*depth/B(math.pi))
    diag=[];rhs=[];a=[];s=[]
    for i in range(1,n+1):
        hp=-depth+i*H;wet=max(D(0),min(H,hp));ai=E*(hp*wet-wet*wet/2);si=E*wet+kappa*(H-wet)
        assert si>0
        a.append(ai);s.append(si);diag.append(si+g*(1 if i in (1,n) else 2))
        rhs.append(ai+(-F if i==1 else F if i==n else 0))
    original_diag=diag[:];original_rhs=rhs[:]
    for i in range(1,n):
        assert diag[i-1]>0
        multiplier=-g/diag[i-1];diag[i]-=multiplier*(-g);rhs[i]-=multiplier*rhs[i-1]
    assert diag[-1]>0
    heads=[D(0)]*n;heads[-1]=rhs[-1]/diag[-1]
    for i in range(n-2,-1,-1):heads[i]=(rhs[i]+g*heads[i+1])/diag[i]
    residual=[original_diag[i]*heads[i]-original_rhs[i]-(g*heads[i-1] if i>0 else 0)-
        (g*heads[i+1] if i+1<n else 0) for i in range(n)]
    assert max(map(abs,residual))<D('1e-68')
    assert (min(heads)>=0)==(n<=4)
    return dict(law=law,cells=n,minimum_head=str(min(heads)),heads=list(map(str,heads)),
        positive_pivots=list(map(str,diag)),maximum_residual=str(max(map(abs,residual))),
        status='SAT_BRANCH_ADMISSIBLE' if min(heads)>=0 else 'SAT_BRANCH_INADMISSIBLE_MIXED_PHASE_REQUIRED')


def run(opt,mode='local'):
    assert mode in ('local','zone')
    folder=Path(RES[opt]['path'])/('worker-science03-saturated-partition-'+mode);folder.mkdir(exist_ok=True)
    sources=[REPO/'src/process/macropore/mod_macropore_signed_saturated_exchange.f90',
        REPO/'src/process/macropore/mod_ppa_wu05a6_saturated_exchange_rate.f90',HERE/'science03_saturated_partition_probe.f90']
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    exe=folder/'partition.exe';build=command([COMPILER,*flags,*sources,'-o',exe],folder)
    b=dict(recipe=build,executable=str(exe),source_sha256={p.relative_to(REPO).as_posix():sha(p) for p in sources},
        compiler_sha256=sha(COMPILER));assert build['returncode']==0,build
    b['executable_sha256']=sha(exe)
    (RAW/(opt+'-'+mode+'-build.json')).write_text(json.dumps(b,indent=2)+'\n')
    r=command([exe,mode],folder);assert r['returncode']==0,r
    with localcontext() as ctx:
        ctx.prec=75
        B=lambda x:D.from_float(float(x))
        rows=[];legacy=[];manufactured=[]
        for line in r['stdout'].splitlines():
            tok=line.split()
            if tok[0]=='PHYSICAL_ZONE_GUARDS_PASS':continue
            law,n=map(int,tok[1:3]);height=D(2)/n
            if tok[0]=='DRY_PARTITION':
                rate,total=map(B,tok[3:]);depth=D(2) if mode=='zone' else height
                independent=-(16*B(1.5)*D(2)/100 if law==0 else D(2)/(D(100)/8+depth*depth+10*B(math.log(10))*depth/B(math.pi)))*B(.3)
                assert abs(total-independent)<D('2e-15')
                rows.append(dict(law=law,cells=n,rate=str(rate),total=str(total),reference=str(independent)))
            elif tok[0]=='LEGACY_PARTITION':
                value=B(tok[3]);independent=-(16*B(1.5)*D(2)/100 if law==0 else D(2)/(D(100)/8+height*height+10*B(math.log(10))*height/B(math.pi)))*B(.3)
                assert abs(value-independent)<D('2e-15')
                legacy.append(dict(law=law,cells=n,total=str(value)))
            elif tok[0]=='MANUFACTURED_PARTITION':
                value,hydrostatic=map(B,tok[3:]);L=D(2);depth=B(.2);E=D(12)/100
                kappa=(D(24)/100 if law==0 else 1/(D(100)/8+depth*depth+10*B(math.log(10))*depth/B(math.pi)))
                # h(x)=.3+x, macro h_mp(x)=x-.2; exact wet difference=-.5.
                exact=-E*(B(.3)+depth)*(L-depth)-kappa*(B(.3)*depth+depth*depth/2)
                dry_in_front=depth-(depth//height)*height
                wet_in_front=height-dry_in_front
                prediction=(E-kappa)*dry_in_front*wet_in_front/2
                bound=abs(E-kappa)*height*height/8
                assert abs((value-exact)-prediction)<D('2e-15')
                assert abs(value-exact)<=bound+D('2e-15') and hydrostatic<D('2e-15')
                manufactured.append(dict(law=law,cells=n,total=str(value),continuum=str(exact),
                    error=str(value-exact),predicted_error=str(prediction),second_order_bound=str(bound),hydrostatic_max=str(hydrostatic)))
            else:raise AssertionError(tok)
        young=[row for row in rows if row['law']==0];ernst=[row for row in rows if row['law']==1]
        assert all(row['total']==young[0]['total'] for row in young)
        if mode=='local':assert abs(D(ernst[-1]['total']))>2*abs(D(ernst[0]['total']))
        else:
            assert all(row['total']==ernst[0]['total'] for row in ernst)
            assert len(manufactured)==10 and 'PHYSICAL_ZONE_GUARDS_PASS' in r['stdout']
        branches=[closed_column_branch(law,n) for law in (0,1) for n in (2,4,8,16)] if mode=='zone' else []
        result=dict(status=('EXPLICIT_PHYSICAL_ERNST_ZONE_PARTITION_AND_MANUFACTURED_SECOND_ORDER_SOURCE_PASS' if mode=='zone'
                else 'ACTUAL_NATIVE_AND_ORIGINAL_TYPED_LOCAL_ERNST_CELL_DEPTH_IS_NOT_PHYSICAL_PARTITION_INVARIANT'),
            native=r,rows=rows,legacy_rows=legacy,manufactured=manufactured,independent_closed_column_branches=branches,
            factor_16_to_1=str(D(ernst[-1]['total'])/D(ernst[0]['total'])),
            scope='Same2cm empty wall, uniform saturated matrix pressure.3cm, Kh1,d10,P1. Only subdivision changes.',
            original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(opt+'-'+mode+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,result['status'],result['factor_16_to_1'],flush=True)


if __name__=='__main__':run(*sys.argv[1:])
