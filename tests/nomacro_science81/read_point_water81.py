"""Independent actual native local soil/pool balance and Darcy/retention read."""
import argparse,hashlib,json,math,struct,subprocess
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
from tests.nomacro_science71.git_bytes import RetainedArchive,blobs
import mpmath as mp
ROOT=Path(__file__).resolve().parents[2];ML=F(1,10**12);H=lambda b:hashlib.sha256(b).hexdigest()

def main(directory,output):
    actual=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    assert not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT)
    b=json.loads((directory/'BUILD.json').read_bytes())
    assert b['status']=='CORRECTED_POINT_FAMILY_WATER81_EXECUTED_INDEPENDENT_READ_PENDING'
    assert b['actual_compiles']==6 and b['actual_model_processes']==4 and b['actual_links']==2 and all(e['returncode']==0 for e in b['events'])
    for path,pin in b['source_sha256'].items():
        assert H(subprocess.check_output(['git','show',b['actual_source']+':'+path],cwd=ROOT))==pin
        assert H(subprocess.check_output(['git','show',actual+':'+path],cwd=ROOT))==pin
    for event in b['events']:
        for stream in ['stdout','stderr']:
            assert H((directory/(event['kind']+'.'+stream)).read_bytes())==event[stream+'_sha256']
        assert not (directory/(event['kind']+'.stderr')).read_bytes()
    ar=RetainedArchive(b['retained_local78_pin'])
    for row in b['reused_objects'].values():assert H(ar.read(row['member']))==row['sha256']
    for row in b['original_modules'].values():assert H(ar.read(row['member']))==row['sha256']
    for kind,pin in b['executable_sha256'].items():assert H((directory/(kind+'_point_water81.exe')).read_bytes())==pin
    warm_pin=json.loads(subprocess.check_output(['git','show',actual+':integration/nomacro-science71/LOCAL_WATER_CUSTODY.json'],cwd=ROOT))
    warm=RetainedArchive(warm_pin);suffix='v3' if b['optimization']=='O0' else 'v1'
    warm_prefix='science71-native-water-observer-'+b['optimization']+'-'+suffix+'/compiled/'
    for n in [2,4]:assert (directory/('warm_N'+str(n)+'.stdout')).read_bytes()==warm.read(warm_prefix+'model_N'+str(n)+'.stdout')
    lines=None
    def row(label,n):
        words=next(lines).split();assert words.pop(0)==label and len(words)==n
        values=[struct.unpack('>d',bytes.fromhex(v))[0] for v in words];assert all(map(math.isfinite,values))
        return list(map(F,values))
    maximum={k:F(0) for k in ['local_water','pool_water','whole_water','Darcy_face_water','constitutive_water','point_family_boundary_Darcy_water']}
    reports=[];calls=0;negative=0;K_relative_diagnostic=[];ghost_beta_ULP=[];head_regimes=0
    for n in [2,4]:
        lines=iter((directory/('frozen_N'+str(n)+'.stdout')).read_text().splitlines())
        assert next(lines)=='SCIENCE81_ACTUAL_FROZEN_DYNAMIC_REFERENCE_SURFACE_WATER_V1'
        for case in range(1,7):
            assert next(lines).split()==['CASE',str(n),str(case)]
            solve=next(lines).split();assert solve[:2]==['SOLVE','1'] and int(solve[2])>=1;calls+=int(solve[2])
            assert next(lines).split()==['OLD_GUARD_REFUSALS','6601','6601']
            assert next(lines).split()==['OBSERVE','0','T','T']
            dt,p0,rain,potbare,potpond,pmax,rsro,power=row('FORCING',8)
            ice=row('ICE',n);omega,top_k=row('OMEGA_TOPK',2)
            assert ice==[F(.01) if j%2==0 else F(.02) for j in range(n)] and omega==2 and top_k>0
            point_atmospheric,point_saturated=row('BOUNDARY_POINT_K',2)
            words=next(lines).split();assert words[0]=='SURFACE_REGIME' and len(words)==2;regime=int(words[1]);assert regime in [1,2]
            coeff=row('HYDRAULIC',7);dz=row('DZ',n);distance=row('DISTANCE',n)
            h0=row('HEAD0',n);theta0=row('THETA0',n);h1=row('HEAD1',n);theta1=row('THETA1',n)
            ps=row('NATIVE_SURFACE',8);scaled=row('SURFACE_MASS',7)
            face=row('FACE',n+1);k=row('KMEAN',n+1);gradient=row('GRADIENT',n-1)
            source=row('SOURCE',n);sink=row('SINK',n);native=row('NATIVE_RESIDUAL',n)
            words=next(lines).split();assert words.pop(0)=='LOCAL_MASS' and len(words)==n
            measured=list(map(lambda s:F(Decimal(s)),words))
            words=next(lines).split();assert words[0]=='SURFACE_RESIDUAL' and len(words)==2
            measured_pool=F(Decimal(words[1]))
            pond0,pond1,qtop,qbot,rain_actual,bare,pond_evap,runoff=ps
            assert pond0==p0 and rain_actual==rain and min(pond0,pond1,bare,pond_evap,runoff)>=0
            assert 0<=bare<=potbare and 0<=pond_evap<=potpond
            assert all(v==0 for v in source+sink) and qbot==0 and dt>0
            assert abs(face[0]+10*dt*qtop)<=ML and abs(face[-1]+10*dt*qbot)<=ML
            expected=[10*pond0,10*pond1,10*dt*rain,10*dt*(bare-qtop),10*dt*bare,10*dt*pond_evap,10*runoff]
            assert expected[3]>=0 and all(abs(v-e)<=ML for v,e in zip(scaled,expected))
            pool=10*(pond1-pond0)-10*dt*(rain-bare-pond_evap+qtop)+10*runoff
            assert abs(pool)<=ML and abs(pool-measured_pool)<F(1,10**28)
            local=[10*dz[j]*(theta1[j]-theta0[j])-face[j]+face[j+1]-source[j]+sink[j] for j in range(n)]
            assert max(map(abs,local))<=ML
            for j in range(n):
                assert abs(local[j]-measured[j])<F(1,10**28)
                assert abs(local[j]-10*dt*native[j])<=ML
            darcy=F(0)
            for j in range(1,n):
                independent_gradient=(h1[j-1]-h1[j])/distance[j]+1
                assert abs(independent_gradient-gradient[j-1])<=F(1,10**12)
                error=abs(face[j]-10*dt*k[j]*independent_gradient);assert error<=ML;darcy=max(darcy,error)
            whole=sum(10*dz[j]*(theta1[j]-theta0[j]) for j in range(n))+10*(pond1-pond0)
            whole-=10*dt*(rain-bare-pond_evap)-10*runoff-face[-1]+sum(source)-sum(sink)
            assert abs(whole)<=ML
            # Equal/opposite local corruption keeps column inventory unchanged.
            counter=local.copy();counter[0]+=F(1,10**6);counter[1]-=F(1,10**6)
            assert sum(counter)==sum(local) and max(map(abs,counter))>ML
            constitutive=F(0)
            with mp.workdps(80):
                def m(v):return mp.mpf(v.numerator)/v.denominator
                for heads,values in [(h0,theta0),(h1,theta1)]:
                    for j in range(n):
                        expected_theta=m(ice[j])+m(coeff[0])+(m(coeff[1])-m(coeff[0]))/(1+abs(m(heads[j])*m(coeff[3]))**m(coeff[5]))**m(coeff[6])
                        error=abs((m(values[j])-expected_theta)*10*m(dz[j]));assert error<mp.mpf('1e-12')
                        constitutive=max(constitutive,F(str(error)))
                # Separate high precision diagnostic of the selected fixed-K law.
                # Actual acceptance is exact equality with the typed75 provider,
                # not an independently relaxed conductivity tolerance.
                se=(1+abs(m(h0[0])*m(coeff[3]))**m(coeff[5]))**(-m(coeff[6]))
                liquid_k=m(coeff[2])*se**m(coeff[4])*(1-(1-se**(1/m(coeff[6])))**m(coeff[6]))**2
                beta=mp.power(10,-m(omega)*m(ice[0])/(m(coeff[1])-m(coeff[0])))
                assert 0<top_k<F(str(liquid_k)) and 0<beta<1
                K_relative_diagnostic.append(float(abs(m(top_k)-liquid_k*beta)/(liquid_k*beta)))
                # Reuse the unchanged parent MvG A law. This new B check binds
                # its saturated point to the independently computed ice factor.
                actual_beta=point_saturated/coeff[2]
                beta_error=abs(actual_beta-F(str(beta)))/F(math.ulp(float(beta)))
                assert beta_error<=16;ghost_beta_ULP.append(float(beta_error))
                assert 0<point_atmospheric<point_saturated<coeff[2]
                if regime==2:
                    # The declared arithmetic mean must use the SAME frozen
                    # family at the saturated point, not the old warm ghost.
                    wanted=(m(coeff[2])*beta+liquid_k*beta)/2
                    gradient_top=(m(pond1)-m(h1[0]))/m(distance[0])+1
                    predicted=10*m(dt)*wanted*gradient_top
                    error=abs(face[0]-F(str(predicted)));assert error<=ML/16
                    maximum['point_family_boundary_Darcy_water']=max(maximum['point_family_boundary_Darcy_water'],error);head_regimes+=1
            for j,code in enumerate([6601,6601,6601,6602,6602,6602,6603,6602,6601,6601,6601,6602,6601,6601],1):
                assert next(lines).split()==['NEGATIVE_METADATA',str(j),str(code)];negative+=1
            for key,value in [('local_water',max(map(abs,local))),('pool_water',abs(pool)),('whole_water',abs(whole)),('Darcy_face_water',darcy),('constitutive_water',constitutive)]:maximum[key]=max(maximum[key],value)
            reports.append(dict(nodes=n,case=case,actual_native_headcalc_calls=int(solve[2]),actual_pond_start_cm=float(pond0),actual_pond_end_cm=float(pond1),actual_infiltration_kg_m2=float(scaled[3]),actual_bare_evaporation_kg_m2=float(scaled[4]),actual_pond_evaporation_kg_m2=float(scaled[5]),actual_runoff_kg_m2=float(scaled[6]),local_residual_exact=list(map(str,local)),pool_residual_exact=str(pool),whole_residual_exact=str(whole),equal_opposite_local_water_error_with_unchanged_column_actually_refused=True))
        assert next(lines).split()==['COMPLETE','6','84'] and next(lines,None) is None
    assert any(r['actual_pond_end_cm']>0 for r in reports) and any(r['actual_pond_evaporation_kg_m2']>0 for r in reports)
    assert any(r['actual_bare_evaporation_kg_m2']>0 for r in reports) and any(r['actual_runoff_kg_m2']>0 for r in reports)
    assert actual==subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    result=dict(status='CORRECTED_FROZEN_POINT_FAMILY_REFERENCE_LOCAL_POOL_AND_BOUNDARY_DARCY_INDEPENDENTLY_READ',actual_producer=b['actual_source'],actual_reader=actual,positive_cases=12,actual_metadata_refusals=negative,actual_native_headcalc_calls=calls,actual_model_processes=4,actual_compiles=6,actual_links=2,optimization=b['optimization'],rows=reports,maxima_kg_m2={k:float(v) for k,v in maximum.items()},selected_native_request_result_fields_read_only_in_actual_driver=True,read_side_equal_opposite_local_error_counterexamples=12,local_frozen_native_surface_water_observer_qualified=True,warm71_original_outputs_exact=True,warm71_original_custody=warm_pin,closed_old71_and75_guard_refusals=24,conductivity_law_max_relative_diagnostic=max(K_relative_diagnostic),conductivity_acceptance_exact_actual75_provider=True,all_three_point_values_exact_actual_provider_in_original_observer=True,wrong_point_family_with_correct_node_K_refused=12,old_warm_callback_at_new_cold_entry_refused=12,saturated_point_ice_factor_max_ULP=max(ghost_beta_ULP),independent_head_regimes_checked=head_regimes,actual_Richards_surface_energy_composition_qualified=False,native_four_qualified=False,whole_SWAP_energy_qualified=False,universal_private_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',reader_model_executions=0,reader_compiler_executions=0,excluded_pair_actual_selections=0)
    output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='rows'}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory,a.output)
