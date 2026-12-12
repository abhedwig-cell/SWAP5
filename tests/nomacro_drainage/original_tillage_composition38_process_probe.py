"""Authentic model2 texture-reader, density and unchanged weighted-water composition.

Each context starts with a fresh original Grassgrowth initialization. Density
values come from the original TEST branch. No dated management input or dynamic
model task is manufactured. The corrected module has its own native identities.
"""
from pathlib import Path
import argparse,hashlib,json,math,os,shutil,subprocess,sys,time
from original_tillage_hydraulic37_discovery import driver as original_driver
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'app/hybrid_water'))
import original_tillage_texture_reference as reference
SHA=lambda b:hashlib.sha256(b).hexdigest()


def diagnostic(raw):
    declaration=b'   public :: DoTillage\r\n';contains=b'   contains\r\n'
    added=b'   public :: hybrid_tillage_hydraulic_cache_witness\r\n'
    body=('\r\n'.join([
      '   subroutine hybrid_tillage_hydraulic_cache_witness(mode)',
      '      use MOD_MvG, only: watcon, moiscap, hconduc, iHWCKmodel, fl_use_tables, fl_use_kh_power',
      '      use MOD_swap_base, only: iun_min2,iun_max2,unit_err',
      '      use variables, only: thetar, thetas, thetsl, ksatfit',
      '      integer,intent(in)::mode',
      '      real(8)::cache_error,alias_error,head,water,capacity,conductivity',
      '      real(8)::before(10),old_density,density,fields(42),step',
      '      real(8)::water_before,water_after,head_error,bounds_error',
      '      integer::node,j,model,role,u,getun2',
      '      character(len=16)::argument',
      '      call get_command_argument(1,argument);read(argument,*)density',
      '      call get_command_argument(2,argument);read(argument,*)model',
      '      if(mode/=1.or.(model/=1.and.model/=2))error stop "diagnostic role"',
      '      if(density/=1000d0.and.density/=1250d0.and.density/=1325d0)error stop "original TEST density required"',
      '      if(any(iHWCKmodel(1:NumLay)/=1).or.fl_use_tables.or.fl_use_kh_power)error stop "analytic original input required"',
      '      MaxNumSoilCP=NumNod;MaxNumSoilHo=NumLay;i_n_model=model;iRedist=2',
      '      u=getun2(iun_min2,iun_max2,2);call RDinit(u,unit_err,swpfilnam)',
      '      call Read_Tillage_Model2_Texture;close(u)',
      '      if(allocated(Rho_last))deallocate(Rho_last)',
      '      allocate(Rho_last(NumLay));Rho_last=Bdens(1:NumLay)',
      '      before=ParamVG(1:10,1);old_density=Bdens(1)',
      '      do node=1,NumNod',
      '         theta(node)=watcon(node,h(node))',
      '      end do',
      '      water_before=pond+sum(theta(1:NumNod)*dz(1:NumNod))',
      '      if(model==2.and.pclay(1)<=0d0)error stop "actual positive clay required"',
      "      write(*,'(a,14(1x,es26.17))')'HYDRAULIC_BEFORE',before,old_density,density,psilt(1),pclay(1)",
      '      Bdens(1)=density',
      '      call Change_MvGpars',
      "      write(*,'(a,10(1x,es26.17))')'HYDRAULIC_AFTER',ParamVG(1:10,1)",
      '      cache_error=0d0;alias_error=0d0',
      '      do node=1,NumNod',
      '         cache_error=max(cache_error,abs(CofGen(25,node)-(CofGen(2,node)-CofGen(1,node))))',
      '         alias_error=max(alias_error,abs(thetar(node)-CofGen(1,node)),abs(thetas(node)-CofGen(2,node)))',
      '      end do',
      '      alias_error=max(alias_error,maxval(abs(thetsl(1:NumLay)-ParamVG(2,1:NumLay))),maxval(abs(ksatfit(1:NumLay)-ParamVG(3,1:NumLay))))',
      "      write(*,'(a,2(1x,es26.17))')'HYDRAULIC_ALIASES',cache_error,alias_error",
      '      if(cache_error/=0d0.or.alias_error/=0d0)error stop "stale cache or alias"',
      '      do role=1,3',
      '         head=-10d0**role;step=abs(head)*1d-5',
      '         water=watcon(1,head);capacity=moiscap(1,head)',
      '         conductivity=hconduc(1,head,water,1d0)',
      "         write(*,'(a,8(1x,es26.17))')'HYDRAULIC_FUNCTION',head,water,capacity,conductivity,step,watcon(1,head+step),watcon(1,head-step),CofGen(9,1)",
      '      end do',
      '      call Adapt_WC_H(.false.)',
      '      water_after=pond+sum(theta(1:NumNod)*dz(1:NumNod))',
      '      head_error=0d0;bounds_error=0d0',
      '      do node=1,NumNod',
      '         head_error=max(head_error,abs(theta(node)-watcon(node,h(node))))',
      '         bounds_error=max(bounds_error,theta(node)-CofGen(2,node),CofGen(1,node)-theta(node))',
      '      end do',
      "      write(*,'(a,5(1x,es26.17))')'HYDRAULIC_WATER_COMPOSITION',water_before,water_after,pond,head_error,bounds_error",
      '   end subroutine hybrid_tillage_hydraulic_cache_witness','',
    ])+'\r\n').encode('cp1252')
    assert raw.count(declaration)==raw.count(contains)==1
    result=raw.replace(declaration,declaration+added,1).replace(contains,contains+body,1)
    assert result.replace(declaration+added,declaration,1).replace(contains+body,contains,1)==raw
    return result


def check(stdout,model):
    lines=stdout.decode().splitlines()
    def rows(prefix):return [list(map(float,v.split()[1:])) for v in lines if v.startswith(prefix+' ')]
    before,=rows('HYDRAULIC_BEFORE');after,=rows('HYDRAULIC_AFTER');aliases,=rows('HYDRAULIC_ALIASES')
    assert len(before)==14 and len(after)==10 and aliases==[0,0]
    old,rho,target,silt,clay=before[:10],*before[10:]
    ratio=target/rho;expected=old.copy()
    expected[0]=old[0]*ratio
    expected[1]=old[1]*(2650-target)/(2650-rho)
    expected[2]=old[2]*(expected[1]/old[1])**3*ratio**(-3)
    expected[3]=old[3]*ratio**(-3.97)
    if model==2:expected[5]=1+(old[5]-1)*ratio**(-.97+1.28*silt/clay)
    expected[6]=1-1/expected[5]
    parameter_error=max(abs(a-b)/max(1,abs(b)) for a,b in zip(after,expected))
    assert parameter_error<2e-14
    r,s,k,alpha,lam,n,m=expected[:7]
    observed=[]
    for head,water,capacity,conductivity,step,plus,minus,entry in rows('HYDRAULIC_FUNCTION'):
        assert entry==0 and head<-.01 and 0<m<1 and n>1 and alpha>0
        x=abs(alpha*head);se=(1+x**n)**(-m)
        independent_water=r+(s-r)*se
        independent_capacity=(s-r)*m*n*alpha*x**(n-1)*(1+x**n)**(-m-1)
        independent_conductivity=k*se**lam*(1-(1-se**(1/m))**m)**2
        errors=[abs(water-independent_water),abs(capacity-independent_capacity),abs(conductivity-independent_conductivity)/max(1,abs(independent_conductivity))]
        assert max(errors)<2e-13
        fd=(plus-minus)/(2*step)
        assert abs(fd-capacity)<max(1e-14,abs(capacity)*2e-8)
        observed.append(dict(head=head,water=water,capacity=capacity,conductivity=conductivity,independent_errors=errors,independent_water_derivative_error=abs(fd-capacity)))
    assert len(observed)==3 and b'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED' in stdout
    composition,=rows('HYDRAULIC_WATER_COMPOSITION')
    water_before,water_after,pond,head_error,bounds_error=composition
    # Witness, not a waiver: retain each measured failure in its original role.
    conservative=abs(water_before-water_after)<1e-12
    consistent=pond>=0 and head_error<1e-12 and bounds_error<=0
    return dict(model=model,density=target,original_parameters=old,updated_parameters=after,independent_parameter_relative_error=parameter_error,cache_and_alias_residuals=aliases,constitutive_points=observed,unchanged_original_iRedist2_role=('BOUNDED_COMPONENT_PASS' if conservative and consistent else 'ORIGINAL_WEIGHTED_BRANCH_FAILURE_NOT_QUALIFIED'),density_water_composition=dict(weighted_water_before=water_before,weighted_water_after=water_after,pond_after=pond,constitutive_head_residual=head_error,hydraulic_bounds_excess=bounds_error))


def main():
    p=argparse.ArgumentParser();p.add_argument('--provider',type=Path,required=True);p.add_argument('--build',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=('O0','O2'),required=True);a=p.parse_args()
    git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
    head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
    prepared_raw=(a.provider/'PREPARED.json').read_bytes();prepared=json.loads(prepared_raw)
    expected='a2f529bc5d69c9e15bdda4c7aeb643a48685b50e10c2c1fce9eb639faf8a2da5' if os.name=='nt' else {'O0':'0b1fa95b0a69410a7f8f0d5f57529008cbcaa7ffa438b51885d39c223d8d7912','O2':'0fd5720c4b481c295895006186120782c6804aa2996f1454c5a776d0b8d16cbb'}[a.optimization]
    assert SHA(prepared_raw)==expected
    for name,digest in prepared['provider_files'].items():assert SHA((a.provider/name).read_bytes())==digest
    compiler=Path(shutil.which('gfortran'));assert SHA(compiler.read_bytes())==prepared['toolchain']['gfortran']['sha256']
    original=(a.provider/'build/swap-selected/tillage.f90').read_bytes();production=reference.source(original);source=diagnostic(production)
    inputs=prepared['inputs']['HYBRID_GRASSGROWTH_WATER'];case=a.provider/'distribution/SWAP_4.3.1/cases/2.grassgrowth'
    for name,digest in inputs.items():
        raw=(case/name).read_bytes();assert SHA(raw)==digest
        assert raw.replace(b'\r\n',b'\n')==(R/'reference/swap-4.3.1/projects/2.grassgrowth'/name).read_bytes().replace(b'\r\n',b'\n')
    assert a.build.is_dir() and not list(a.build.iterdir());a.output.mkdir()
    build=a.build/'build';build.mkdir();(build/'tillage.f90').write_bytes(source);(build/'driver.f90').write_text(original_driver(),encoding='utf8',newline='\n')
    report=dict(status='RUNNING_HYDRAULIC_REFERENCE_COMPONENTS',actual_source=head,physical_source_sha256=reference.REFERENCE_SHA,compiled_diagnostic_source_sha256=SHA(source),diagnostic_exact_inverse=True,controller_sha256=SHA(Path(__file__).read_bytes()),provider_sha256=SHA(prepared_raw),compiler_sha256=SHA(compiler.read_bytes()),authentic_inputs=inputs,optimization=a.optimization,commands=[],contexts=[],compiler_executions=0,link_executions=0,dynamic_SWAP_calls=0,physical_model_days=0)
    save=lambda:(a.output/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8',newline='\n')
    def run(command,kind,cwd):
        started=time.perf_counter();child=subprocess.run(list(map(str,command)),cwd=cwd,capture_output=True,timeout=60)
        stem='command-'+str(len(report['commands']));(a.output/(stem+'.stdout')).write_bytes(child.stdout);(a.output/(stem+'.stderr')).write_bytes(child.stderr)
        report['commands'].append(dict(command=list(map(str,command)),cwd=str(cwd),kind=kind,returncode=child.returncode,seconds=time.perf_counter()-started,stdout=stem+'.stdout',stderr=stem+'.stderr'))
        report[kind+'_executions']=report.get(kind+'_executions',0)+1;save();child.check_returncode();return child
    flags=['-'+a.optimization,'-fcheck=all','-ffree-line-length-none','-ffp-contract=off','-march=x86-64','-mtune=generic','-I.','-I'+str(a.provider/'build/swap-obj'),'-I'+str(a.provider/'build/ttutil-obj')]
    for name in ('tillage.f90','driver.f90'):run([compiler,*flags,'-c',name],'compiler',build)
    objects=[build/'tillage.o' if q.name=='tillage.o' else q for q in sorted((a.provider/'build/swap-obj').glob('*.o')) if q.name!='swap_main.o']
    exe=build/('hydraulic-reference.exe' if os.name=='nt' else 'hydraulic-reference');run([compiler,'-fcheck=all','-o',exe,build/'driver.o',*objects,a.provider/'build/ttutil-obj/libttutil.a'],'link',build)
    for density in (1000,1250,1325):
        for model in (1,2):
            work=a.build/('density-'+str(density)+'-model-'+str(model));work.mkdir()
            for name in inputs:
                target=work/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((case/name).read_bytes())
            child=run([exe,str(density),str(model)],'original_initialization',work)
            observed=check(child.stdout,model);report['contexts'].append(observed);save();assert observed['unchanged_original_iRedist2_role']=='BOUNDED_COMPONENT_PASS'
    (build/'BUILD.json').write_text(json.dumps(dict(actual_source=head,executable_sha256=SHA(exe.read_bytes()),commands=report['commands'],original_linked_objects={q.name:SHA(q.read_bytes()) for q in objects if q.parent!=build}),indent=2)+'\n',encoding='utf8',newline='\n')
    report['status']='MODEL2_TEXTURE_READER_DENSITY_HYDRAULIC_ORIGINAL_WEIGHTED_WATER_COMPONENT_PASS_NO_MANAGEMENT_QUALIFICATION';save();print(report['status'],a.optimization,head,flush=True)


if __name__=='__main__':main()
