"""Independent actual multistep local/exterior calorics, water and native cold read."""
import argparse,json,math,struct,sys
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
import mpmath as mp
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import H,git,blobs
EL=F(1,10**5);ML=F(1,10**12)

def main(directory,output):
    actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    b=json.loads((directory/'BUILD.json').read_bytes())
    assert b['status']=='ACTUAL_JOINT_SURFACE71_HOT_AND_PROCESS_COLD_TRAJECTORY_EXECUTED_INDEPENDENT_READ_PENDING'
    assert b['compiled_closure_files']==38 and b['actual_OS_processes']==4 and all(e['returncode']==0 for e in b['events'])
    paths=list(b['model_source_sha256']);producer=blobs(b['actual_source'],paths);current=blobs(actual,paths)
    for path,pin in b['model_source_sha256'].items():assert H(producer[path])==pin and H(current[path])==pin
    keys=['local_energy','joint_energy','joint_energy_model_agreement','exterior_energy_agreement','local_water','pool_water','joint_water','joint_water_model_agreement','local_gas','joint_gas','conductive_interface','Darcy_face_water','constitutive_water','origin_energy','origin_water','origin_gas']
    maximum={k:F(0) for k in keys};reports=[];native_pairs=0;total_calls=0
    water_refusals=0;heat_refusals=0;stale_refusals=0;omissions=dict(runoff=0,vapor=0,internal_doublecount=0,local_equal_opposite=0)
    hot_frames={};hot_rows={}
    for n in [2,4]:
        for mode,start,end in [('hot',1,8),('cold',3,8)]:
            lines=iter((directory/f'model_{mode}_N{n}.stdout').read_text().splitlines())
            assert next(lines)=='SCIENCE71_ACTUAL_JOINT_SURFACE_TRAJECTORY_V1'
            assert next(lines).split()==['SELECTION',mode,str(n),str(start)]
            def row(label,count):
                words=next(lines).split();assert words.pop(0)==label and len(words)==count
                values=[struct.unpack('>d',bytes.fromhex(v))[0] for v in words];assert all(map(math.isfinite,values))
                return list(map(F,values))
            coeff=row('HYDRAULIC',7);dz=row('DZ',n);distance=row('DISTANCE',n)
            sat=coeff[1];rho_g=F(1.2);cp_g=F(1005);cp_w=F(4180)
            def hl(t):return cp_w*t
            def hv(t):return 2501000+1819*t
            previous=None;features=dict(pool=False,runoff=False,pond_vapor=False,bare_vapor=False,incoming_lower=False,outgoing_lower=False,irrigation=False,root=False,drainage=False)
            for step in range(start,end+1):
                assert next(lines).split()==['STEP',str(step)]
                dt,clock=row('INTERVAL',2);h0=row('HEAD0',n);h1=row('HEAD1',n)
                theta0=row('THETA0',n);theta1=row('THETA1',n);t0=row('TEMPERATURE0',n);t1=row('TEMPERATURE1',n)
                poolmass0,ice0,poolt0=row('SURFACE0',3);poolmass1,ice1,poolt1,skin=row('SURFACE1',4)
                assert ice0==ice1==0 and min(t0+t1)>0 and 0<skin<=20
                p0,p1,qtop,qbot,rain_rate,bare_rate,pond_rate,runoff_depth=row('NATIVE_SURFACE',8)
                pool0,pool1,rain,infil,bare,pondv,runoff=row('SURFACE_MASS',7)
                assert min(pool0,pool1,rain,infil,bare,pondv,runoff)>=0
                assert abs(poolmass0-pool0)<=ML and abs(poolmass1-pool1)<=ML
                assert (poolmass0>0 and poolt0>0) or (poolmass0==0 and poolt0==0)
                assert (poolmass1>0 and poolt1==skin) or (poolmass1==0 and poolt1==0)
                expected=[10*p0,10*p1,10*dt*rain_rate,10*dt*(bare_rate-qtop),10*dt*bare_rate,10*dt*pond_rate,10*runoff_depth]
                assert all(abs(v-e)<=ML for v,e in zip([pool0,pool1,rain,infil,bare,pondv,runoff],expected))
                face=row('FACE',n+1);k=row('KMEAN',n+1);gradient=row('GRADIENT',n-1)
                source=row('SOURCE',n);sink=row('SINK',n);root=row('ROOT',n)
                assert min(source+sink+root+k)>=0 and all(r<=s+ML for r,s in zip(root,sink))
                contact,bottom_heat,bottom_temperature=row('BOUNDARY_HEAT',3)
                sw,lw,duration,albedo,emiss,sigma,aircontact,airtemp=row('ATMOSPHERE',8)
                atmosphere=(1-albedo)*sw+emiss*lw-emiss*sigma*duration*(skin+F('273.15'))**4+aircontact*(airtemp-skin)
                conduction=row('CONDUCTION',n+1);m0=row('SOIL_M0',3*n);m1=row('SOIL_M1',3*n)
                gin=row('GAS_SOURCE',n);gout=row('GAS_SINK',n)
                words=next(lines).split();assert words.pop(0)=='LEDGER' and len(words)==12
                measured=list(map(lambda x:F(Decimal(x)),words));interval,origin,exterior,thermal_exterior=[measured[j:j+3] for j in [0,3,6,9]]
                assert max(abs(interval[0]),abs(origin[0]))<=EL and max(map(abs,interval[1:]+origin[1:]))<=ML
                assert max(abs(exterior[0]-thermal_exterior[0]),abs(exterior[1]-thermal_exterior[1]),abs(exterior[2]-thermal_exterior[2]))<=F(1,10**25)
                words=next(lines).split();assert words.pop(0)=='COST' and len(words)==5
                calls,iterations,soil_calls,phase_calls,scalar_calls=map(int,words)
                assert calls>=1 and 1<=iterations<=64 and soil_calls>=iterations
                before=next(lines).split();after=next(lines).split()
                assert before.pop(0)=='BEFORE' and after.pop(0)=='ACCEPTED'
                assert len(before)==len(after)==80+11*n and before[0]==after[0]=='53354A5745303731'
                assert int(before[12],16)==step-1 and int(after[12],16)==step
                def native_float(words,index):return F(struct.unpack('>d',bytes.fromhex(words[index]))[0])
                assert [native_float(before,14+j) for j in range(n)]==h0 and [native_float(after,14+j) for j in range(n)]==h1
                assert [native_float(before,14+n+j) for j in range(n)]==theta0 and [native_float(after,14+n+j) for j in range(n)]==theta1
                assert [native_float(before,80+2*n+9*j) for j in range(n)]==t0 and [native_float(after,80+2*n+9*j) for j in range(n)]==t1
                assert native_float(after,13)==clock and native_float(before,14+2*n)==p0 and native_float(after,14+2*n)==p1
                if previous is not None:assert before==previous
                if mode=='cold':
                    assert before==hot_frames[(n,step-1)] and after==hot_frames[(n,step)];native_pairs+=1
                else:hot_frames[(n,step)]=after
                previous=after
                if mode=='hot' and step==2:
                    raw=(directory/f'checkpoint_N{n}.bin').read_bytes();assert len(raw)==8*len(after)
                    choices=[order for order in ['<','>'] if struct.unpack(order+'Q',raw[:8])[0]==int(after[0],16)];assert len(choices)==1
                    assert list(struct.unpack(choices[0]+'Q'*len(after),raw))==list(map(lambda x:int(x,16),after))
                assert abs(face[0]+10*dt*qtop)<=ML and abs(face[-1]+10*dt*qbot)<=ML
                darcy=F(0)
                for j in range(1,n):
                    expected_gradient=(h1[j-1]-h1[j])/distance[j]+1
                    assert abs(expected_gradient-gradient[j-1])<=F(1,10**12)
                    error=face[j]-10*dt*k[j]*expected_gradient;assert abs(error)<=ML;darcy=max(darcy,abs(error))
                constitutive=F(0)
                with mp.workdps(80):
                    def m(x):return mp.mpf(x.numerator)/x.denominator
                    for heads,thetas in [(h0,theta0),(h1,theta1)]:
                        for j in range(n):
                            expected_theta=m(coeff[0])+(m(coeff[1])-m(coeff[0]))/(1+abs(m(heads[j])*m(coeff[3]))**m(coeff[5]))**m(coeff[6])
                            error=abs((m(thetas[j])-expected_theta)*10*m(dz[j]));assert error<mp.mpf('1e-12')
                            constitutive=max(constitutive,F(str(error)))
                if step==4:
                    assert qbot==-25 and bottom_heat==100 and source[1]>0 and sink[0]>0 and root[1]>0
                    assert abs(source[1]-10*dt*F(1e-3))<=ML and abs(sink[0]-10*dt*F(2e-4))<=ML and abs(root[1]-10*dt*F(3e-4))<=ML
                else:assert all(v==0 for v in source+sink+root)
                if step==5:assert qbot==25 and bottom_heat==-100
                if step not in [4,5]:assert qbot==0 and bottom_heat==0
                expected_rain_rate=100 if step==1 else 0;assert rain_rate==expected_rain_rate
                local_m=[10*dz[j]*(theta1[j]-theta0[j])-face[j]+face[j+1]-source[j]+sink[j] for j in range(n)]
                pool_res=10*(p1-p0)-10*dt*(rain_rate-bare_rate-pond_rate+qtop)+10*runoff_depth
                assert max(map(abs,local_m))<=ML and abs(pool_res)<=ML
                local_u=[];local_g=[];gas_ext=[];native_u0=F(0);native_u1=F(0);native_g0=F(0);native_g1=F(0)
                adv=[]
                for j,q in enumerate(face):
                    donor=(skin if j==0 else t1[j-1]) if q>=0 else (bottom_temperature if j==n else t1[j])
                    adv.append(q*hl(donor))
                for j in range(n):
                    l0,i0,g0=m0[3*j:3*j+3];l1,i1,g1=m1[3*j:3*j+3];assert i0==i1==0
                    w0=10*dz[j]*theta0[j];w1=10*dz[j]*theta1[j]
                    ng0=rho_g*(dz[j]/100)*(sat-theta0[j]);ng1=rho_g*(dz[j]/100)*(sat-theta1[j])
                    assert abs(l0-w0)<=ML and abs(l1-w1)<=ML and abs(g0-ng0)<=ML and abs(g1-ng1)<=ML
                    solid=F(float(2e6*float(dz[j])/100))
                    du=(solid+cp_w*l1+cp_g*g1)*t1[j]-(solid+cp_w*l0+cp_g*g0)*t0[j]
                    ge=gin[j]*cp_g*5-gout[j]*cp_g*t1[j]
                    local_u.append(du-adv[j]+adv[j+1]-conduction[j]+conduction[j+1]-source[j]*hl(F(8))+sink[j]*hl(t1[j])-ge)
                    local_g.append(g1-g0-gin[j]+gout[j]);gas_ext.append(ge)
                    native_u0+=(solid+cp_w*w0+cp_g*ng0)*t0[j];native_u1+=(solid+cp_w*w1+cp_g*ng1)*t1[j]
                    native_g0+=ng0;native_g1+=ng1
                assert max(map(abs,local_u))<=EL and max(map(abs,local_g))<=ML
                conductive=max([abs(conduction[0]-contact),abs(conduction[-1]+bottom_heat)]+[abs(conduction[j]-dt*86400*(t1[j-1]-t1[j])) for j in range(1,n)])
                assert conductive<=EL/1024
                expected_ext=atmosphere+rain*hl(F(10))-runoff*hl(skin)-(pondv+bare)*hv(skin)+bottom_heat-adv[-1]
                expected_ext+=sum(source[j]*hl(F(8))-sink[j]*hl(t1[j])+gas_ext[j] for j in range(n))
                whole_energy=native_u1-native_u0+10*p1*hl(poolt1)-10*p0*hl(poolt0)-expected_ext
                whole_water=sum(10*dz[j]*(theta1[j]-theta0[j]) for j in range(n))+10*(p1-p0)-rain+runoff+pondv+bare+face[-1]-sum(source)+sum(sink)
                whole_gas=native_g1-native_g0-sum(gin)+sum(gout)
                assert abs(whole_energy)<=EL and abs(whole_water)<=ML and abs(whole_gas)<=ML
                assert abs(whole_energy-interval[0])<=EL/64 and abs(expected_ext-exterior[0])<=EL/1024
                assert abs(whole_water-interval[1])<=F(1,10**25) and abs(whole_gas-interval[2])<=F(1,10**25)
                assert abs(exterior[1]-(rain-runoff-pondv-bare-face[-1]+sum(source)-sum(sink)))<=ML
                assert abs(exterior[2]-sum(gin)+sum(gout))<=ML
                counter=local_u.copy();counter[0]+=F(1,1000);counter[1]-=F(1,1000)
                assert sum(counter)==sum(local_u) and max(map(abs,counter))>EL;omissions['local_equal_opposite']+=1
                if runoff>0:assert abs(whole_energy+runoff*hl(skin))>EL;omissions['runoff']+=1
                if pondv+bare>0:assert abs(whole_energy+(pondv+bare)*hv(skin))>EL;omissions['vapor']+=1
                if infil>0:assert abs(whole_energy+infil*hl(skin)+contact)>EL;omissions['internal_doublecount']+=1
                features['pool']|=p1>0;features['runoff']|=runoff>0;features['pond_vapor']|=pondv>0;features['bare_vapor']|=bare>0
                features['incoming_lower']|=face[-1]<0;features['outgoing_lower']|=face[-1]>0
                features['irrigation']|=any(x>0 for x in source);features['root']|=any(x>0 for x in root);features['drainage']|=any(s>r for s,r in zip(sink,root))
                values=dict(local_energy=max(map(abs,local_u)),joint_energy=whole_energy,joint_energy_model_agreement=whole_energy-interval[0],exterior_energy_agreement=expected_ext-exterior[0],local_water=max(map(abs,local_m)),pool_water=pool_res,joint_water=whole_water,joint_water_model_agreement=whole_water-interval[1],local_gas=max(map(abs,local_g)),joint_gas=whole_gas,conductive_interface=conductive,Darcy_face_water=darcy,constitutive_water=constitutive,origin_energy=origin[0],origin_water=origin[1],origin_gas=origin[2])
                for key,value in values.items():maximum[key]=max(maximum[key],abs(value))
                r=dict(nodes=n,mode=mode,step=step,energy_exact=str(whole_energy),water_exact=str(whole_water),local_energy_exact=list(map(str,local_u)),actual_water_calls=calls,heat_iterations=iterations,native_words=len(after))
                if mode=='hot':hot_rows[n,step]=r
                else:assert {k:v for k,v in r.items() if k!='mode'}=={k:v for k,v in hot_rows[n,step].items() if k!='mode'}
                reports.append(r)
            words=next(lines).split();assert words.pop(0)=='COMPLETE' and len(words)==5 and next(lines,None) is None
            accepted,wr,hr,sr,calls=map(int,words);assert accepted==end-start+1 and hr==sr==1
            assert wr==(1 if mode=='hot' else 0) and calls==accepted+wr+hr+1
            water_refusals+=wr;heat_refusals+=hr;stale_refusals+=sr;total_calls+=calls
            if mode=='hot':assert all(features.values()),features
            else:assert features['bare_vapor'] and features['incoming_lower'] and features['outgoing_lower'] and features['irrigation'] and features['root'] and features['drainage']
    assert native_pairs==12 and len(reports)==28 and total_calls==38
    result=dict(status='ACTUAL_JOINT_SURFACE_MULTISTEP_LOCAL_EXTERIOR_AND_GENUINE_PROCESS_COLD_INDEPENDENTLY_READ',actual_producer=b['actual_source'],actual_reader=actual,actual_accepted_steps=28,distinct_hot_steps=16,actual_headcalc_calls=total_calls,actual_OS_processes=4,actual_water_refusals=water_refusals,actual_late_thermal_refusals=heat_refusals,actual_full_joint_stale_refusals=stale_refusals,complete_own_joint_beforeimages_preserved=True,actual_full_native_direct_retry_pairs=4,actual_full_native_hot_process_cold_pairs=native_pairs,all_required_actual_physical_features_observed=True,counterexamples=omissions,maxima={k:float(v) for k,v in maximum.items()},rows=reports,local_joint_multistep_process_cold_qualified=True,native_four_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',original_B1_heat_defect_established=False,universal_private_rollback_qualified=False,reader_compiler_executions=0,reader_model_executions=0,excluded_pair_actual_selections=0)
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='rows'}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory,a.output)
