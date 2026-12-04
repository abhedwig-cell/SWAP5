"""Finite endpoint, exact cancellation and all 128 uncertain arithmetic corners."""
import itertools,json,time
from fractions import Fraction as F
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from qualify_science03_pooled_point_source import rows,scalars,formula
from run_science03_pooled_geometry_integral import quad
ROOT=PREVIOUS.parent;RAW=ROOT/'root-age-density'
def load(p):return json.loads(Path(p).read_text())
def fm(x):
    z=F(x);return mp.mpf(z.numerator)/z.denominator

def weighted(q,root,derivative):
    wall,sm,alpha,deficit,R,age,gap,parallel,shape,nominal,K,diam,head=q
    phi=wall*sm*(gap/R)**alpha*derivative
    darcy=2*root*derivative*8*shape*nominal*K/diam**2*(parallel+(1-parallel)*(1-(deficit/R)**alpha))*head
    return phi,darcy,max(phi,darcy)

def run():
    mp.mp.dps=85;variants={o:load(RAW/f'{o}-result.json') for o in ('O0','O2')};boxes=[];observations=[]
    for opt,r in variants.items():
        assert r['all198_sources_objects_unchanged']
        for e in r['fresh_objects']:assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source']) and sha(e['object'])==e['object_sha256']
        assert sha(r['source_owner'])==r['source_owner_sha256'];owner=load(r['source_owner'])
        for mode,trial in r['runs'].items():
            assert trial['returncode']==0 and trial['seconds']<20
            stem=mode.replace('-zero','');q=scalars(r['fixtures'][stem]['old_law']);assert sha(r['fixtures'][stem]['path'])==r['fixtures'][stem]['sha256']
            parameters=rows(trial['stdout'],'ROOT_PARAMETERS');densities=rows(trial['stdout'],'ROOT_DENSITY');assert len(parameters)==len(densities)==8
            for param,t in zip(parameters,densities):
                i,status,work,winner=map(int,t[1:5]);native=scalars(t[6:9]);bounds=list(map(quad,t[9:12]));root,fd=map(quad,param[2:4]);z=q.copy()
                assert work==1
                if mode.endswith('-zero') or i in (5,6,8):
                    assert status==(2 if mode.endswith('-zero') else 0) and t[5]=='F' and native==bounds==[0,0,0];continue
                assert status==1 and t[5]=='T'
                if i in (2,3,7):z[6]=z[3];z[12]=mp.mpf(float(.2))
                if i==7:z[3]=z[6]=0
                truth=weighted(z,root,fd);diff=[abs(a-b) for a,b in zip(native,truth)];assert all(a<=b for a,b in zip(diff,bounds))
                observations.append(dict(opt=opt,mode=mode,case=i,values=list(map(str,native)),errors=list(map(str,diff)),bounds=list(map(str,bounds))))
                if i==1:
                    jacobian=2*mp.sqrt(q[5])*fm(r['derivative_exact']);unweighted=formula(q)
                    equiv=weighted(q,mp.sqrt(q[5]),fm(r['derivative_exact']))
                    assert all(abs(a*jacobian-b)<mp.mpf('1e-70') for a,b in zip(unweighted,equiv))
                    assert all(abs(a-b)<=c for a,b,c in zip(native,equiv,bounds))
                    assert winner==(2 if stem=='darcy' else 1 if stem=='phi' else 0)
                if i==2:
                    assert root==0 and native[1]==bounds[1]==0 and winner==1
                    tip=weighted(z,mp.mpf(0),fm(r['derivative_tip_exact']))
                    assert all(abs(a-b)<=c for a,b,c in zip(native,tip,bounds))
                if i==3:assert 0<root<mp.mpf('1e-199') and native[0]>0
                if i==7:assert native==bounds==[0,0,0] and winner==0
                if i==4:
                    started=time.monotonic();maximum=[mp.mpf(0)]*3;count=0
                    sigmas=[mp.mpf('1e-17')]*3+[mp.mpf('1e-15'),mp.mpf('1e-16'),mp.mpf('1e-16'),mp.mpf('1e-16')]
                    for signs in itertools.product((-1,1),repeat=7):
                        count+=1;assert count<=20000 and time.monotonic()-started<20
                        zz=z.copy()
                        for index,sigma,sign in zip((0,3,4,6,12),sigmas[:5],signs[:5]):zz[index]+=sigma*sign
                        rr=root+sigmas[5]*signs[5];dd=fd+sigmas[6]*signs[6];v=weighted(zz,rr,dd)
                        for j in range(3):maximum[j]=max(maximum[j],abs(native[j]-v[j]));assert maximum[j]<=bounds[j]
                    boxes.append(dict(opt=opt,mode=stem,corners=count,seconds=time.monotonic()-started,maximum_errors=list(map(str,maximum))))
                    assert winner==(0 if stem=='switch' else 2 if stem=='darcy' else 1)
    assert all(variants['O0']['runs'][k]['stdout']==variants['O2']['runs'][k]['stdout'] for k in variants['O0']['runs'])
    result=dict(status='SELECTED_ROOT_AGE_WEIGHTED_DENSITY_FINITE_LIMIT_AND_EQUIVALENCE_PASS_O0_O2',variants=variants,observations=observations,independent_boxes=boxes,
        actual_original_point_inputs=True,actual_nonlocal_derivative_and_tip=True,point_visit_cost=1,
        units='day**(-3/2), integrate against root-age dr (sqrt(day)) to recover normalized point-density integral 1/day; not a water amount',
        finite_endpoint_without_age_floor=True,zero_age_Darcy_exact_zero=True,tiny_positive_root='1e-200',
        scope='Conditional real128 arithmetic component. Caller must separately certify the physical same-owner chart, birth, reference increment and hydraulic view. Tiny-root case is a finite arithmetic control, not a fully solved birth-history query.',
        formal_IEEE_proof=False,complete_flux_quadrature_qualified=False,whole_coupled_source_qualified=False,
        all198_sources_objects_unchanged=True,production_dispatch_changed=False,native_state_layout_changed=False,
        original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
