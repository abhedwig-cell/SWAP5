"""Finite pond production closure, full independent matrix and input transactions."""
import argparse,copy,hashlib,importlib.util,json,math,os,shutil,subprocess,time
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('energy15_fixture_tools',ROOT/'tests/nomacro_energy15/run.py')
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
FIELDS=old.FIELDS
FORCING=old.FORCING+['pond0','pond1','pond_temperature0']
FLAGS=['forcing_available','rain_temperature_available','actual_water_fluxes','pond_inventory_available','initial_temperature_available','well_mixed_liquid_domain_declared']
SOURCES=old.SOURCES+['src/process/mod_pond_surface_energy17.f90']
H=lambda b:hashlib.sha256(b).hexdigest()

def cases():
    def c(v0=.2,v1=.2,temp=14.,**kw):
        q=old.packet();q.update({k:True for k in FLAGS});q.pop('bare_massless_domain_declared')
        q.update(pond0=v0,pond1=v1,pond_temperature0=temp,**kw)
        q['water_face'][0]=v0-v1+q['rain']-q['evaporation']-q['runoff'];return old.close_water(q)
    pos={
      'finite-heating':c(),
      'finite-cooling':c(temp=28.,radiation=-15.,air_temperature=8.),
      'closed-storage':c(radiation=0.,air_contact=0.),
      'formation':c(v0=0.,v1=.1,rain=.1),
      'infiltration-drying':c(v0=.1,v1=0.),
      'evaporation-drying':c(v0=.02,v1=0.,evaporation=.02,radiation=60.),
      'gross-rain-evap-runoff':c(v0=.2,v1=.21,rain=.08,evaporation=.01,runoff=.02),
      'upward-soil-donation':c(v0=.2,v1=.23),
      'warm-rain-storage':c(v0=.1,v1=.2,rain=.1,rain_temperature=37.),
      'storage-no-air-or-soil-contact':c(soil_contact=0.,air_contact=0.,radiation=2.),
    }
    q=c(v0=.2,v1=.22,rain=.1,evaporation=.01,runoff=.02,radiation=60.)
    q['water_face']=[.05,.02,-.01,-.02];q['water_in']=[.01,.02,0.];q['water_out']=[.02,0.,.01]
    q['heat_into'][1]=7.;pos['internal-and-bottom-exchange']=old.close_water(q)
    previous,_=old.cases()
    for name,q in previous.items():
        q=copy.deepcopy(q);q.pop('bare_massless_domain_declared');q.update(pond0=0.,pond1=0.,pond_temperature0=0.)
        q.update({k:True for k in FLAGS});pos['massless-'+name]=q
    neg={}
    for flag in FLAGS:
        q=copy.deepcopy(pos['finite-heating']);q[flag]=False
        if flag=='rain_temperature_available':q=copy.deepcopy(pos['warm-rain-storage']);q[flag]=False
        neg['missing-'+flag]=(q,171)
    for name,key,value,status in [
      ('surface-mass','pond1',.21,173),('cold-previous-pond','pond_temperature0',-1.,172),
      ('negative-depth','pond1',-.1,171),('nan-radiation','radiation',float('nan'),171),
      ('cold-produced-pond','radiation',-1000.,172)]:
        q=copy.deepcopy(pos['finite-heating']);q[key]=value
        if name=='cold-produced-pond':q.update(soil_contact=0.,air_contact=0.)
        neg[name]=(q,status)
    q=copy.deepcopy(pos['finite-heating']);q['water1'][1]+=.01;neg['soil-water-inventory']=(q,2)
    q=copy.deepcopy(pos['finite-heating']);q['heat_into'][0]=1.;neg['duplicate-top-heat']=(q,172)
    q=copy.deepcopy(pos['finite-heating']);q['gas_face'][0]=.01;neg['unowned-surface-gas']=(q,172)
    q=copy.deepcopy(pos['finite-heating']);q['phase_change_active']=True;neg['unsupported-phase']=(q,172)
    q=copy.deepcopy(pos['finite-heating']);q['shape_fault']='short-water1';neg['malformed-soil-shape']=(q,1)
    q=copy.deepcopy(pos['finite-heating']);q['shape_fault']='missing-material';neg['missing-material']=(q,171)
    q=c(v0=.1,v1=0.,runoff=.1,air_contact=0.,soil_contact=0.);q['radiation']=0.
    # Runoff carries the stored enthalpy: anchored even when final volume is0.
    pos['runoff-drying']=q
    q=c(v0=.1,v1=0.,rain=0.,air_contact=0.,soil_contact=0.);q['water_face'][0]=0.;old.close_water(q)
    # A true unanchored nonzero inventory must fail mass first: no unowned loss.
    neg['unanchored-inconsistent-inventory']=(q,173)
    return pos,neg

def oracle(c,t,ts):
    """Independent full n+1 equations; no production elimination or closing residual."""
    with localcontext() as ctx:
        ctx.prec=100;ex=D.from_float;n=c['n'];cl=ex(4.18);cv=ex(1.819);cg=ex(.001212);latent=ex(2501.)
        a=[[D(0)]*(n+1) for _ in range(n+1)];b=[D(0)]*(n+1)
        for i in range(n):
            cap=lambda w:ex(1.5)+cl*ex(w)+cg*(ex(.45)-ex(w))
            a[i][i]=ex(c['dz'][i])*cap(c['water1'][i]);b[i]=ex(c['dz'][i])*cap(c['water0'][i])*ex(c['temperature0'][i])
            for cp,inc,out,st in [(cl,'water_in','water_out','water_source_t'),(cg,'gas_in','gas_out','gas_source_t')]:
                a[i][i]+=cp*ex(c[out][i]);b[i]+=cp*ex(c[inc][i])*ex(c[st][i])
        for i,k in enumerate(c['conductance']):
            k=ex(k);a[i][i]+=k;a[i+1][i+1]+=k;a[i][i+1]-=k;a[i+1][i]-=k
        for cp,face in [(cl,'water_face'),(cg,'gas_face')]:
            for i in range(1,n):
                f=cp*ex(c[face][i]);donor=i-1 if f>=0 else i
                a[i-1][donor]+=f;a[i][donor]-=f
        k=ex(c['soil_contact']);fd=max(ex(c['water_face'][0]),D(0));fu=max(-ex(c['water_face'][0]),D(0))
        a[0][0]+=k+cl*fu;a[0][n]-=k+cl*fd
        a[n][0]-=k+cl*fu
        a[n][n]=cl*ex(c['pond1'])+ex(c['air_contact'])+k+cl*(fd+ex(c['runoff']))+cv*ex(c['evaporation'])
        b[n]=cl*ex(c['pond0'])*ex(c['pond_temperature0'])+ex(c['radiation'])+ex(c['air_contact'])*ex(c['air_temperature'])+cl*ex(c['rain'])*ex(c['rain_temperature'])-latent*ex(c['evaporation'])
        a[n-1][n-1]+=ex(c['contact'][1]);b[n-1]+=ex(c['heat_into'][1])+ex(c['contact'][1])*ex(c['contact_t'][1])
        for cp,face,bt in [(cl,'water_face','water_boundary_t'),(cg,'gas_face','gas_boundary_t')]:
            f=cp*ex(c[face][-1])
            if f<0:b[n-1]-=f*ex(c[bt][1])
            else:a[n-1][n-1]+=f
        original=copy.deepcopy(a);rhs=b[:]
        for j in range(n+1):
            pivot=max(range(j,n+1),key=lambda i:abs(a[i][j]));a[j],a[pivot]=a[pivot],a[j];b[j],b[pivot]=b[pivot],b[j]
            assert a[j][j]!=0
            for i in range(j+1,n+1):
                ratio=a[i][j]/a[j][j]
                for k in range(j,n+1):a[i][k]-=ratio*a[j][k]
                b[i]-=ratio*b[j]
        answer=[D(0)]*(n+1)
        for i in range(n,-1,-1):answer[i]=(b[i]-sum(a[i][j]*answer[j] for j in range(i+1,n+1)))/a[i][i]
        observed=list(map(ex,[*t,ts]));res=[sum(original[i][j]*observed[j] for j in range(n+1))-rhs[i] for i in range(n+1)]
        # Summing the independent rows cancels only actual internal transport.
        combined=sum(res);maximum=max(map(abs,res));error=max(abs(x-y) for x,y in zip(observed,answer))
        assert maximum<=D('1e-9') and abs(combined)<=D('1e-9'),(maximum,combined)
        assert error<=D('1e-10'),error
        delta=cl*(ex(c['pond1'])*ex(ts)-ex(c['pond0'])*ex(c['pond_temperature0']))
        return dict(maximum_local_J_cm2=str(maximum),pond_residual_J_cm2=str(res[-1]),combined_J_cm2=str(combined),maximum_temperature_error_C=str(error),pond_storage_change_J_cm2=str(delta),full_matrix_nodes=n+1)

def driver(scenarios):
    snapshot=[]
    fixed=FIELDS[FIELDS.index('water_boundary_t'):]
    for field in FIELDS:
        if field in fixed:snapshot.append(f'write(u)r%{field}')
        else:snapshot.extend([f'write(u)allocated(r%{field})',f'if(allocated(r%{field}))then',f'write(u)size(r%{field}),r%{field}','endif'])
    snapshot+=['write(u)allocated(r%material)','if(allocated(r%material))then','write(u)size(r%material)']
    for k in ['theta_sat','solid_heat_capacity_j_cm3_k','liquid_heat_capacity_j_cm3_k','gas_heat_capacity_j_cm3_k','reference_temperature_c','initialized']:snapshot.append(f'write(u)r%material%{k}')
    snapshot+=['endif','write(u)r%phase_change_active,r%vapor_active,r%snow_active,r%macro_active,r%mechanical_active']
    snapshot += [f'write(u)f%{k}' for k in FORCING+FLAGS]
    lines=['program driver','use iso_fortran_env,only:int64','use ieee_arithmetic','use mod_soil_energy08','use mod_bare_surface_energy15','use mod_pond_surface_energy17','implicit none','type(soil_energy08_request_t)::r','type(pond_surface17_forcing_t)::f','type(pond_surface17_result_t)::out','type(bare_surface15_forcing_t)::bare','type(bare_surface15_result_t)::prior','character(len=:),allocatable::before,after']
    literal=old.literal
    for index,(name,c) in enumerate(scenarios):
        n=c['n'];lines+=['r=soil_energy08_request_t()','f=pond_surface17_forcing_t()',f'allocate(r%material({n}))']
        lines += ['r%material%theta_sat=.45d0','r%material%solid_heat_capacity_j_cm3_k=1.5d0','r%material%liquid_heat_capacity_j_cm3_k=4.18d0','r%material%gas_heat_capacity_j_cm3_k=.001212d0','r%material%reference_temperature_c=0d0','r%material%initialized=.true.']
        for k in FIELDS:
            if k in c:value=c[k]
            elif k in ['water_source_available','gas_source_available']:value=[True]*n
            elif k in ['water_boundary_available','gas_boundary_available','heat_available','contact_available']:value=[True]*2
            else:raise KeyError(k)
            lines.append(f'r%{k}='+('['+','.join(map(literal,value))+']' if value else '[real(8)::]'))
        if c.get('phase_change_active'):lines.append('r%phase_change_active=.true.')
        if c.get('shape_fault')=='short-water1':lines.append(f'r%water1=r%water1(:{n-1})')
        if c.get('shape_fault')=='missing-material':lines.append('deallocate(r%material)')
        for k in FORCING+FLAGS:lines.append(f'f%{k}={literal(c[k])}')
        lines+=['before=capture()','call trial_pond_surface17(r,f,out)','after=capture()',"if(before/=after)error stop 'INPUT_MUTATION'",f"write(*,*)'CASE',{index},out%status,out%produced",'if(out%produced)then',"write(*,'(*(es26.17e3,1x))') out%surface_temperature,out%pond_storage_change,out%surface_mass_residual,out%surface_energy_residual,out%combined_energy_residual","write(*,'(*(es26.17e3,1x))') out%soil%temperature",'else',"if(allocated(out%soil%temperature).or.out%complete_for_pond_contract.or.out%full_swap_energy_complete)error stop 'REFUSAL_PUBLISHED_RESULT'",'endif']
        if c['pond0']==c['pond1']==0:
            lines+=['bare=bare_surface15_forcing_t()']+[f'bare%{k}=f%{k}' for k in old.FORCING+['forcing_available','rain_temperature_available','actual_water_fluxes']]+['bare%bare_massless_domain_declared=.true.','call trial_bare_surface15(r,bare,prior)',"if(out%status/=prior%status.or.(out%produced.neqv.prior%produced))error stop 'MASSLESS_STATUS_CHANGED'",'if(out%produced)then']
            for field in ['temperature','conductive_energy','water_energy','gas_energy','cell_storage_change','cell_external_energy','cell_residual']:
                lines.append(f"if(any(transfer(out%soil%{field},[0_int64],size(out%soil%{field}))/=transfer(prior%soil%{field},[0_int64],size(prior%soil%{field}))))error stop 'MASSLESS_SOIL_CHANGED'")
            for field in ['surface_temperature','air_energy','rain_energy','vapor_energy','runoff_energy','surface_mass_residual','surface_energy_residual','combined_energy_residual']:
                lines.append(f"if(transfer(out%{field},0_int64)/=transfer(prior%{field},0_int64))error stop 'MASSLESS_SURFACE_CHANGED'")
            lines+=['endif']
    lines+=['contains','function capture()result(bytes)','character(len=:),allocatable::bytes','integer::u,nbytes',"open(newunit=u,status='scratch',access='stream',form='unformatted',action='readwrite')",*snapshot,'inquire(unit=u,size=nbytes)','allocate(character(len=nbytes)::bytes)','read(u,pos=1)bytes','close(u)','end function','end program']
    return '\n'.join(lines)+'\n'

def run(output,opt):
    output.mkdir(parents=True,exist_ok=True);start=time.monotonic();compiler=Path(shutil.which('gfortran'))
    pos,neg=cases();scenarios=list(pos.items())+[(name,q) for name,(q,status) in neg.items()]+[('retry-'+name,q) for name,q in pos.items()]
    (output/'CASES.json').write_text(json.dumps(dict(scenarios=scenarios,negative_status={n:s for n,(q,s) in neg.items()}),indent=2)+'\n',encoding='utf8')
    (output/'driver.f90').write_text(driver(scenarios),encoding='utf8');flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
    for path in [*[ROOT/p for p in SOURCES],output/'driver.f90']:
        unit_flags=flags if path.name!='driver.f90' else ['-O0',*flags[1:]]
        cmd=[str(compiler),*unit_flags,'-I',str(output),'-J',str(output),'-c',str(path)];commands.append(cmd)
        q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60)
        (output/(path.stem+'.compile.stdout')).write_bytes(q.stdout);(output/(path.stem+'.compile.stderr')).write_bytes(q.stderr)
        assert q.returncode==0,(path,q.stderr.decode(errors='replace'))
    compile_seconds=time.monotonic()-start;binary=output/('driver.exe' if os.name=='nt' else 'driver')
    cmd=[str(compiler),*flags,*map(str,sorted(output.glob('*.o'))),'-o',str(binary)];commands.append(cmd)
    q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=45);(output/'link.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr
    q=subprocess.run([str(binary)],cwd=output,capture_output=True,timeout=60);(output/'run.stdout').write_bytes(q.stdout);(output/'run.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr
    rows=q.stdout.decode().splitlines();at=0;reports={};direct={}
    for index,(name,c) in enumerate(scenarios):
        row=rows[at].split();at+=1;assert row[:2]==['CASE',str(index)],row
        status=int(row[2]);produced=row[3]=='T';expected=neg[name][1] if name in neg else 0;assert status==expected,(name,status,expected)
        if produced:
            values=list(map(float,rows[at].split()));t=list(map(float,rows[at+1].split()));packet=rows[at:at+2];at+=2
            ts,storage,mass,pond,combined=values;report=oracle(c,t,ts)
            assert abs(pond)<=1e-9 and abs(combined)<=1e-9
            assert abs(D.from_float(storage)-D(report['pond_storage_change_J_cm2']))<D('1e-10')
            report.update(surface_temperature_C=ts,soil_temperature_C=t,production_storage_J_cm2=storage,production_pond_residual_J_cm2=pond,production_combined_J_cm2=combined)
            if name.startswith('retry-'):assert packet==direct[name.removeprefix('retry-')]
            else:direct[name]=packet
        else:report=dict(refused=True)
        report.update(status=status,input_bytes_and_shapes_unchanged=True,zero_storage_exact_E15=c['pond0']==c['pond1']==0);reports[name]=report
    assert at==len(rows)
    result=dict(status='LOCAL_FINITE_POND_COMPONENT_AND_COMPLETE_SOIL_SURFACE_ENERGY_PASS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),optimization=opt,working_tree_status=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT).decode(),compiler_sha256=H(compiler.read_bytes()),compiler_version=subprocess.check_output([str(compiler),'--version']).decode().splitlines()[0],source_sha256={s:H((ROOT/s).read_bytes()) for s in SOURCES},commands=commands,compiled_production_units=len(SOURCES),legacy_compiles=0,old_model_periods_repeated=0,excluded_pair_actual_selections=0,positive_controls=len(pos),negative_controls=len(neg),same_process_retries=len(pos),observations=reports,compile_seconds=compile_seconds,wall_seconds=time.monotonic()-start,native_pond_route_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k not in ('observations','commands','source_sha256')}));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
