"""Small real production closure and independent coupled surface/soil oracle."""
import argparse,copy,hashlib,json,math,os,shutil,subprocess,time
from decimal import Decimal as D, localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='1b78bb7c3b65dd79a2c6ce3259ecc1a34ddb830a'
SOURCES=['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90',
 'src/process/mod_soil_energy08.f90','src/process/mod_bare_surface_energy15.f90']
FIELDS=['dz','water0','water1','temperature0','conductance','water_face','gas_face','water_in','water_out',
 'gas_in','gas_out','water_source_t','gas_source_t','water_source_available','gas_source_available',
 'water_boundary_t','gas_boundary_t','water_boundary_available','gas_boundary_available',
 'heat_into','contact','contact_t','heat_available','contact_available']
FLAGS=['forcing_available','rain_temperature_available','actual_water_fluxes','bare_massless_domain_declared']
FORCING=['radiation','air_contact','air_temperature','soil_contact','rain','rain_temperature','evaporation','runoff']
def packet(n=3):
    c=dict(n=n,dz=[5.]*n,water0=[.25]*n,temperature0=[10.+i*2 for i in range(n)],
      conductance=[2.]*(n-1),water_face=[0.]*(n+1),gas_face=[0.]*(n+1),water_in=[0.]*n,water_out=[0.]*n,
      water_source_t=[25.]*n,gas_source_t=[10.]*n,water_boundary_t=[10.,10.],gas_boundary_t=[10.,10.],
      heat_into=[0.,0.],contact=[0.,1.],contact_t=[0.,15.],radiation=30.,air_contact=2.,
      air_temperature=20.,soil_contact=3.,rain=0.,rain_temperature=15.,evaporation=0.,runoff=0.)
    c.update({k:True for k in FLAGS});return c
def close_water(c):
    n=c['n'];change=[c['water_face'][i]-c['water_face'][i+1]+c['water_in'][i]-c['water_out'][i] for i in range(n)]
    c['water1']=[c['water0'][i]+change[i]/c['dz'][i] for i in range(n)]
    # Actual fill/displacement represented independently at every cell.
    actual=[c['dz'][i]*(c['water1'][i]-c['water0'][i]) for i in range(n)]
    c['gas_in']=[max(-x,0.) for x in actual];c['gas_out']=[max(x,0.) for x in actual]
    return c
def cases():
    positive={}
    for name,rain,evap,runoff in [('dry',0.,0.,0.),('rain',.1,0.,0.),('evaporation',0.,.01,0.),
      ('gross-rain-evap',.04,.01,0.),('runoff',.04,.01,.02)]:
        c=packet();c.update(rain=rain,evaporation=evap,runoff=runoff);c['water_face'][0]=rain-evap-runoff
        positive[name]=close_water(c)
    c=copy.deepcopy(positive['evaporation']);c.update(air_contact=0.,radiation=60.);positive['no-air-contact']=c
    c=packet(1);c.update(rain=.01,evaporation=.01,soil_contact=0.,radiation=40.);positive['no-soil-contact']=close_water(c)
    c=packet(1);c.update(air_contact=0.,radiation=0.);c['contact'][1]=0.;positive['closed-adiabatic']=close_water(c)
    c=packet();c.update(rain=.04,evaporation=.01,radiation=75.);c['water_face']=[.03,.02,-.01,-.02]
    c['water_in']=[.01,.02,0.];c['water_out']=[.02,0.,.01];c['heat_into'][1]=7.;positive['interior-counterflow-sources']=close_water(c)
    c=copy.deepcopy(positive['rain']);c['rain_temperature']=45.;positive['warm-rain']=c
    negative={}
    for name,key in [('missing-forcing','forcing_available'),('potential-not-actual','actual_water_fluxes'),
      ('undeclared-domain','bare_massless_domain_declared'),('missing-rain-donor','rain_temperature_available')]:
        c=copy.deepcopy(positive['rain']);c[key]=False;negative[name]=(c,101)
    c=copy.deepcopy(positive['rain']);c['rain']+=.01;negative['surface-mass']=(c,103)
    c=copy.deepcopy(positive['rain']);c['water1'][1]+=.01;negative['soil-mass']=(c,2)
    c=copy.deepcopy(positive['dry']);c['radiation']=-10000.;negative['cold-liquid-domain']=(c,6)
    c=copy.deepcopy(positive['dry']);c['phase_change_active']=True;negative['phase-not-enabled']=(c,102)
    c=copy.deepcopy(positive['dry']);c['heat_into'][0]=1.;negative['duplicate-top-heat']=(c,102)
    c=copy.deepcopy(positive['dry']);c.update(soil_contact=0.,air_contact=0.);negative['unanchored-skin']=(c,101)
    c=copy.deepcopy(positive['dry']);c['radiation']=float('nan');negative['nan-radiation']=(c,101)
    return positive,negative

def oracle(c,t,ts):
    """100-digit full n+1 matrix, no Schur complement or production residual."""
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
        for i in range(1,n):
            f=cl*ex(c['water_face'][i]);donor=i-1 if f>=0 else i
            a[i-1][donor]+=f;a[i][donor]-=f
        k=ex(c['soil_contact']);fd=max(ex(c['water_face'][0]),D(0));fu=max(-ex(c['water_face'][0]),D(0))
        a[0][0]+=k+cl*fu;a[0][n]-=k+cl*fd
        a[n][0]-=k+cl*fu
        a[n][n]=ex(c['air_contact'])+k+cl*(fd+ex(c['runoff']))+cv*ex(c['evaporation'])
        b[n]=ex(c['radiation'])+ex(c['air_contact'])*ex(c['air_temperature'])+cl*ex(c['rain'])*ex(c['rain_temperature'])-latent*ex(c['evaporation'])
        a[n-1][n-1]+=ex(c['contact'][1]);b[n-1]+=ex(c['heat_into'][1])+ex(c['contact'][1])*ex(c['contact_t'][1])
        for cp,face,bt in [(cl,'water_face','water_boundary_t'),(cg,'gas_face','gas_boundary_t')]:
            f=cp*ex(c[face][-1])
            if f<0:b[n-1]-=f*ex(c[bt][1])
            else:a[n-1][n-1]+=f
        original=copy.deepcopy(a);rhs=b[:]
        for j in range(n+1):
            p=max(range(j,n+1),key=lambda i:abs(a[i][j]));a[j],a[p]=a[p],a[j];b[j],b[p]=b[p],b[j]
            for i in range(j+1,n+1):
                ratio=a[i][j]/a[j][j]
                for k in range(j,n+1):a[i][k]-=ratio*a[j][k]
                b[i]-=ratio*b[j]
        x=[D(0)]*(n+1)
        for i in range(n,-1,-1):x[i]=(b[i]-sum(a[i][j]*x[j] for j in range(i+1,n+1)))/a[i][i]
        observed=list(map(ex,t))+[ex(ts)]
        residual=[sum(original[i][j]*observed[j] for j in range(n+1))-rhs[i] for i in range(n+1)]
        error=max(abs(x[i]-observed[i]) for i in range(n+1))
        assert error<D('1e-10'),error
        assert max(map(abs,residual))<D('1e-9'),residual
        assert abs(sum(residual))<D('1e-9'),residual
        return dict(max_temperature_error_c=str(error),local_residual_j_cm2=list(map(str,residual)),combined_residual_j_cm2=str(sum(residual)))

def literal(x):
    if isinstance(x,bool):return '.true.' if x else '.false.'
    if math.isnan(x):return 'ieee_value(0d0,ieee_quiet_nan)'
    s=format(x,'.17g');return s.replace('e','d') if 'e' in s else s+'d0'
def driver(scenarios):
    logical_fields=[k for k in FIELDS if k.endswith('_available')]
    real_fields=[k for k in FIELDS if k not in logical_fields]
    snapshot=[f'transfer(r%{k},[0_int64],size(r%{k}))' for k in real_fields]
    snapshot += [f'int(merge(1,0,r%{k}),int64)' for k in logical_fields]
    snapshot += [f'transfer(r%material%{k},[0_int64],size(r%material))' for k in
      ['theta_sat','solid_heat_capacity_j_cm3_k','liquid_heat_capacity_j_cm3_k','gas_heat_capacity_j_cm3_k','reference_temperature_c']]
    snapshot += ['int(merge(1,0,r%material%initialized),int64)','int(merge(1,0,r%phase_change_active),int64)']
    snapshot += [f'transfer(f%{k},0_int64)' for k in FORCING]
    snapshot += [f'int(merge(1,0,f%{k}),int64)' for k in FLAGS]
    snapshot='['+','.join(snapshot)+']'
    lines=['program driver','use iso_fortran_env,only:int64','use ieee_arithmetic',
      'use mod_soil_energy08','use mod_bare_surface_energy15',
      'use mod_energy15_parent,only:parent_request=>soil_energy08_request_t,parent_result=>soil_energy08_result_t,parent_trial=>trial_soil_energy08',
      'implicit none','type(soil_energy08_request_t)::r','type(parent_request)::p',
      'type(soil_energy08_result_t)::plain','type(parent_result)::old','type(bare_surface15_forcing_t)::f',
      'type(bare_surface15_result_t)::out','integer::i','integer(int64),allocatable::before(:),after(:)']
    for index,(name,c) in enumerate(scenarios):
        n=c['n'];lines+=['r=soil_energy08_request_t()','f=bare_surface15_forcing_t()',f'allocate(r%material({n}))']
        lines += ['r%material%theta_sat=.45d0','r%material%solid_heat_capacity_j_cm3_k=1.5d0',
          'r%material%liquid_heat_capacity_j_cm3_k=4.18d0','r%material%gas_heat_capacity_j_cm3_k=.001212d0',
          'r%material%reference_temperature_c=0d0','r%material%initialized=.true.']
        for k in FIELDS:
            if k in c:value=c[k]
            elif k in ['water_source_available','gas_source_available']:value=[True]*n
            elif k in ['water_boundary_available','gas_boundary_available','heat_available','contact_available']:value=[True]*2
            else:raise KeyError(k)
            # Zero-sized conductance requires an explicitly typed constructor.
            arr='['+','.join(map(literal,value))+']' if value else '[real(8)::]'
            lines.append(f'r%{k}={arr}')
        if c.get('phase_change_active'):lines.append('r%phase_change_active=.true.')
        for k in FLAGS+FORCING:lines.append(f'f%{k}={literal(c[k])}')
        lines += ['before='+snapshot,'call trial_bare_surface15(r,f,out)','after='+snapshot,
          "if(any(before/=after))error stop 'INPUT_MUTATION'",f"write(*,*) 'CASE', {index},out%status,out%produced",
          "if(out%produced)then", "write(*,*) out%surface_temperature,out%surface_energy_residual,out%combined_energy_residual",
          'write(*,*) out%soil%temperature','endif']
        # Exact absent-option preservation against the actual admitted E08 body.
        lines+=['p=parent_request()','p%material=r%material']
        lines += [f'p%{k}=r%{k}' for k in FIELDS+['phase_change_active']]
        lines+=['call trial_soil_energy08(r,plain)','call parent_trial(p,old)',
          "write(*,*) 'PRESERVE',plain%status,old%status,plain%produced,old%produced",'if(plain%produced)then']
        for obj in ['plain','old']:
            for k in ['temperature','conductive_energy','water_energy','gas_energy','cell_storage_change','cell_external_energy','cell_residual']:
                lines.append(f"write(*,'(*(z16.16,1x))') transfer({obj}%{k},[0_int64],size({obj}%{k}))")
            lines.append(f"write(*,'(*(z16.16,1x))') transfer([{obj}%storage_change,{obj}%external_energy,{obj}%residual],[0_int64],3)")
        lines+=['endif']
    return '\n'.join(lines+['end program'])+'\n'

def run(output,opt):
    output.mkdir(parents=True,exist_ok=True);start=time.monotonic();compiler=Path(shutil.which('gfortran'))
    pos,neg=cases();scenarios=list(pos.items())+[(name,c) for name,(c,status) in neg.items()]+[('retry-'+name,c) for name,c in pos.items()]
    (output/'CASES.json').write_text(json.dumps(dict(scenarios=scenarios,negative_status={n:s for n,(c,s) in neg.items()}),indent=2)+'\n')
    src=driver(scenarios);(output/'driver.f90').write_text(src)
    old=subprocess.check_output(['git','cat-file','blob',BASE+':src/process/mod_soil_energy08.f90'],cwd=ROOT)
    renamed=old.replace(b'module mod_soil_energy08',b'module mod_energy15_parent',1)
    assert renamed.replace(b'module mod_energy15_parent',b'module mod_soil_energy08',1)==old
    (output/'parent.f90').write_bytes(renamed)
    flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
    for path in [*[ROOT/p for p in SOURCES],output/'parent.f90',output/'driver.f90']:
        # Production and exact parent use the selected O0/O2. The generated
        # observation harness has no physics; optimizing its many literal
        # fixtures duplicates large allocatable snapshots at substantial cost.
        unit_flags=flags if path.name!='driver.f90' else ['-O0',*flags[1:]]
        cmd=[str(compiler),*unit_flags,'-I',str(output),'-J',str(output),'-c',str(path)];commands.append(cmd)
        r=subprocess.run(cmd,cwd=output,capture_output=True,timeout=45)
        (output/(path.stem+'.compile.stdout')).write_bytes(r.stdout);(output/(path.stem+'.compile.stderr')).write_bytes(r.stderr)
        assert r.returncode==0,(path,r.stderr.decode(errors='replace'))
    compile_seconds=time.monotonic()-start
    binary=output/('driver.exe' if os.name=='nt' else 'driver');cmd=[str(compiler),*flags,*map(str,sorted(output.glob('*.o'))),'-o',str(binary)];commands.append(cmd)
    r=subprocess.run(cmd,cwd=output,capture_output=True,timeout=45);(output/'link.stderr').write_bytes(r.stderr);assert r.returncode==0,r.stderr
    linked=time.monotonic();r=subprocess.run([str(binary)],cwd=output,capture_output=True,timeout=45)
    (output/'run.stdout').write_bytes(r.stdout);(output/'run.stderr').write_bytes(r.stderr);assert r.returncode==0,r.stderr
    observations=r.stdout.decode().splitlines();at=0;reports={};direct={}
    for index,(name,c) in enumerate(scenarios):
        row=observations[at].split();at+=1;assert row[:2]==['CASE',str(index)],row
        status=int(row[2]);produced=row[3]=='T'
        expected=neg[name][1] if name in neg else 0;assert status==expected,(name,status,expected)
        if produced:
            ts,skin,combined=map(float,observations[at].split());at+=1;t=list(map(float,observations[at].split()));at+=1
            obs=oracle(c,t,ts);assert abs(skin)<=1e-9 and abs(combined)<=1e-9
            obs.update(surface_temperature_c=ts,temperature_c=t,production_skin_residual_j_cm2=skin,production_combined_residual_j_cm2=combined)
            if name.startswith('retry-'):assert observations[at-2:at]==direct[name.removeprefix('retry-')]
            else:direct[name]=observations[at-2:at]
        else:obs=dict(refused=True)
        row=observations[at].split();at+=1;assert row[0]=='PRESERVE' and row[1]==row[2] and row[3]==row[4],row
        if row[3]=='T':
            assert observations[at:at+8]==observations[at+8:at+16],name;at+=16
        obs.update(status=status,absent_option_exact_parent=True,input_bytes_unchanged=True);reports[name]=obs
    assert at==len(observations)
    result=dict(status='PASS_LOCAL_COUPLED_BARE_SOIL_CONTROL_NOT_GLOBAL_QUALIFICATION',
      actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),optimization=opt,
      working_tree_status=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT).decode(),
      compiler_sha256=hashlib.sha256(compiler.read_bytes()).hexdigest(),compiler_version=subprocess.check_output([str(compiler),'--version']).decode().splitlines()[0],
      source_sha256={s:hashlib.sha256((ROOT/s).read_bytes()).hexdigest() for s in SOURCES},
      parent_source=BASE,parent_sha256=hashlib.sha256(old).hexdigest(),commands=commands,compile_seconds=compile_seconds,
      observation_driver_optimization='O0',production_and_parent_optimization=opt,
      link_seconds=linked-start-compile_seconds,native_seconds=time.monotonic()-linked,
      compiled_production_units=4,legacy_compiles=0,historical_model_periods=0,excluded_pair_actual_selections=0,
      positive_controls=len(pos),negative_controls=len(neg),same_process_retries=len(pos),observations=reports,
      full_swap_energy_complete=False,historical_scientific_equivalence='NOT_QUALIFIED')
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['observations','commands','source_sha256']}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True)
    a=p.parse_args();run(a.output.resolve(),a.opt)
