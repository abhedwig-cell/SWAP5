"""Independent local/whole thermal calorics with explicit exterior/internal ports."""
import argparse,hashlib,json,math,struct,subprocess
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];EL=F(1,10**5);ML=F(1,10**12)
H=lambda b:hashlib.sha256(b).hexdigest()

def main(directory,output):
    def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
    actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    b=json.loads((directory/'BUILD.json').read_bytes())
    assert b['status']=='REAL_THERMAL_SURFACE71_EXECUTED_INDEPENDENT_READ_PENDING'
    assert b['compiled_closure_files']==15 and b['model_executions']==1 and b['new_water_model_executions']==0
    assert all(e['returncode']==0 for e in b['events'])
    for path,pin in b['model_source_sha256'].items():
        assert H(git('show',b['actual_source']+':'+path))==pin and H(git('show',actual+':'+path))==pin
    custody=json.loads((directory/'WATER_INPUT_CUSTODY.json').read_bytes())
    assert custody['data']=='aec3288487b246f50326fd9a215cd31c35a5a7a0' and H((directory/'ACTUAL_WATER_INPUT.txt').read_bytes())==custody['input_sha256']
    lines=iter((directory/'model.stdout').read_text().splitlines())
    assert next(lines)=='SCIENCE71_ACTUAL_WATER_FULL_THERMAL_SURFACE_V1'
    def row(label,count):
        words=next(lines).split();assert words.pop(0)==label and len(words)==count
        values=[struct.unpack('>d',bytes.fromhex(v))[0] for v in words];assert all(map(math.isfinite,values))
        return list(map(F,values))
    maxima={k:F(0) for k in ['local_energy','whole_energy','whole_energy_model_agreement','exterior_energy_agreement','local_water','whole_water','local_gas','whole_gas','conductive_interface','native_water_endpoint']}
    rows=[];runoff_counter=0;vapor_counter=0;internal_counter=0;late_calls=0
    for source in custody['rows']:
        n=source['nodes'];case=source['case'];assert next(lines).split()==['CASE',str(n),str(case)]
        dt,=row('DT',1);sat,rho_g,cp_g,cp_w=row('MATERIAL',4)
        assert [rho_g,cp_g,cp_w]==[F(1.2),F(1005),F(4180)]
        dz=row('DZ',n);theta0=row('THETA0',n);native_theta=row('THETA_NATIVE',n)
        pool0,pool1,rain,infil,bare,pondv,runoff=row('WATER',7)
        assert list(map(float,[pool0,pool1,rain,infil,bare,pondv,runoff]))==source['surface_mass'] and dt==F(source['dt_day'])
        face=row('NATIVE_FACE',n+1);t=row('TEMPERATURE',n);mass=row('MASS',n);theta=row('THETA',n)
        liquid,ice,poolt,skin=row('SURFACE',4);contact,=row('CONTACT',1)
        assert liquid==pool1 and ice==0 and 0<skin<=20 and all(0<v<=20 for v in t)
        assert poolt==(skin if pool1>0 else 0)
        sw,lw,duration,albedo,emiss,sigma,aircontact,airtemp=row('ATMOSPHERE',8)
        atmosphere=(1-albedo)*sw+emiss*lw-emiss*sigma*duration*(skin+F('273.15'))**4+aircontact*(airtemp-skin)
        conduction=row('SOIL_CONDUCTION',n+1);m0=row('SOIL_M0',3*n);m1=row('SOIL_M1',3*n)
        gin=row('GAS_SOURCE',n);gout=row('GAS_SINK',n)
        words=next(lines).split();assert words.pop(0)=='LEDGER' and len(words)==7
        ext,wmext,gmext,reported_energy,reported_water,reported_gas,interface=map(lambda x:F(Decimal(x)),words)
        assert interface<=EL/1024
        words=next(lines).split();assert words.pop(0)=='COST' and len(words)==6
        iterations,soilcalls,phasecalls,scalarcalls,badcalls,badstatus=map(int,words)
        assert 1<iterations<=64 and soilcalls>=iterations and badcalls>=1 and badstatus==6307;late_calls+=badcalls
        if pool0>0 or rain>0:assert phasecalls==iterations and scalarcalls>0
        else:assert phasecalls==0 and scalarcalls==0
        count=next(lines).split();assert count==['NATIVE_WORDS',str(52+9*n)]
        before=next(lines).split();accepted=next(lines).split()
        assert before.pop(0)=='BEFORE' and accepted.pop(0)=='ACCEPTED'
        assert len(before)==len(accepted)==52+9*n and before!=accepted
        assert before[0]==accepted[0]=='5335534745303633'
        # All local thermal stores are read separately; equal/opposite errors may
        # not disappear in a whole-column sum. Ice is outside this warm scope.
        local_u=[];local_m=[];local_g=[];gas_ext=[]
        def hl(x):return cp_w*x
        def hv(x):return 2501000+1819*x
        adv=[]
        for j,q in enumerate(face):
            donor=(skin if j==0 else t[j-1]) if q>=0 else (F(5) if j==n else t[j])
            adv.append(q*hl(donor))
        for j in range(n):
            l0,i0,g0=m0[3*j:3*j+3];l1,i1,g1=m1[3*j:3*j+3]
            assert i0==i1==0
            assert abs(l0-10*dz[j]*theta0[j])<=ML and abs(l1-mass[j])<=ML
            assert abs(l1-1000*(dz[j]/100)*theta[j])<=ML
            assert abs(g0-rho_g*(dz[j]/100)*(sat-theta0[j]))<=ML
            assert abs(g1-rho_g*(dz[j]/100)*(sat-theta[j]))<=ML
            solid=F(float(2e6*float(dz[j])/100))
            du=(solid+cp_w*l1+cp_g*g1)*t[j]-(solid+cp_w*l0+cp_g*g0)*5
            ge=gin[j]*cp_g*5-gout[j]*cp_g*t[j]
            local_u.append(du-adv[j]+adv[j+1]-conduction[j]+conduction[j+1]-ge)
            local_m.append(l1-l0-face[j]+face[j+1]);local_g.append(g1-g0-gin[j]+gout[j]);gas_ext.append(ge)
        conductive_error=max([abs(conduction[0]-contact),abs(conduction[-1])]+[abs(conduction[j]-dt*86400*(t[j-1]-t[j])) for j in range(1,n)])
        assert conductive_error<=EL/1024 and max(map(abs,local_u))<=EL and max(map(abs,local_m))<=ML and max(map(abs,local_g))<=ML
        full_energy=sum(local_u)+sum(conduction[j]-conduction[j+1]+adv[j]-adv[j+1]+gas_ext[j] for j in range(n))
        full_energy+=pool1*hl(poolt)-pool0*hl(F(10))
        expected_ext=atmosphere+rain*hl(F(10))-runoff*hl(skin)-(pondv+bare)*hv(skin)+sum(gas_ext)
        full_energy-=expected_ext
        whole_water=sum(m1[3*j]-m0[3*j] for j in range(n))+pool1-pool0-rain+runoff+pondv+bare
        whole_gas=sum(local_g)
        endpoint=max(abs(mass[j]-10*dz[j]*native_theta[j]) for j in range(n))
        assert abs(full_energy)<=EL and abs(full_energy-reported_energy)<=EL/64
        assert abs(expected_ext-ext)<=EL/1024 and abs(whole_water)<=ML and abs(whole_gas)<=ML and endpoint<=ML
        assert abs(wmext-(rain-bare-pondv-runoff))<=ML and abs(gmext-sum(gin)+sum(gout))<=ML
        counter=local_u.copy();counter[0]+=F(1,1000);counter[1]-=F(1,1000)
        assert sum(counter)==sum(local_u) and max(map(abs,counter))>EL
        if runoff>0:assert abs(full_energy+runoff*hl(skin))>EL;runoff_counter+=1
        if pondv+bare>0:assert abs(full_energy+(pondv+bare)*hv(skin))>EL;vapor_counter+=1
        if infil>0:assert abs(full_energy+infil*hl(skin)+contact)>EL;internal_counter+=1
        for key,value in [('local_energy',max(map(abs,local_u))),('whole_energy',full_energy),('whole_energy_model_agreement',full_energy-reported_energy),('exterior_energy_agreement',expected_ext-ext),('local_water',max(map(abs,local_m))),('whole_water',whole_water),('local_gas',max(map(abs,local_g))),('whole_gas',whole_gas),('conductive_interface',conductive_error),('native_water_endpoint',endpoint)]:maxima[key]=max(maxima[key],abs(value))
        rows.append(dict(nodes=n,case=case,local_energy_exact=list(map(str,local_u)),whole_energy_exact=str(full_energy),whole_water_exact=str(whole_water),iterations=iterations,actual_late_soil_calls=badcalls,native_words=52+9*n))
    assert next(lines).split()==['COMPLETE','12','12','12','12'] and next(lines,None) is None
    assert runoff_counter==2 and vapor_counter==4 and internal_counter==8
    result=dict(status='ACTUAL_WATER_FULL_THERMAL_SURFACE_LOCAL_EXTERIOR_AND_NATIVE_STATE_INDEPENDENTLY_READ',actual_producer=b['actual_source'],actual_reader=actual,positive_cases=12,actual_late_thermal_refusals=12,actual_late_soil_calls=late_calls,complete_own_thermal_beforeimage_checks=12,full_native_direct_retry_pairs=12,full_native_cold_reconstruction_pairs=12,full_native_stale_refusal_checks=12,local_equal_opposite_counterexamples=12,runoff_omission_counterexamples=runoff_counter,vapor_omission_counterexamples=vapor_counter,internal_interface_doublecount_counterexamples=internal_counter,maxima={k:float(v) for k,v in maxima.items()},rows=rows,local_thermal_surface_composition_qualified=True,full_joint_water_thermal_transaction_qualified=False,native_four_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',original_B1_heat_defect_established=False,universal_private_rollback_qualified=False,reader_compiler_executions=0,reader_model_executions=0,unchanged_water_model_executions=0,excluded_pair_actual_selections=0)
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='rows'}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory,a.output)
