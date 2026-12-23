"""Real original-module saturation counterexample; zero dynamic model days."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,subprocess,sys,time
from original_tillage_hydraulic37_discovery import driver
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'app/hybrid_water'))
import original_tillage_saturated_reference48 as corrected
SHA=lambda b:hashlib.sha256(b).hexdigest()

def diagnostic(raw):
    decl=b'   public :: DoTillage\r\n';anchor=b'   contains\r\n'
    extra=b'   public :: hybrid_tillage_hydraulic_cache_witness\r\n'
    body='''   subroutine hybrid_tillage_hydraulic_cache_witness(mode)
      use MOD_MvG, only: watcon
      integer,intent(in)::mode
      integer::i,role
      real(8)::before,after,old_sat,new_sat,thickness,old_pond,err
      character(len=16)::argument
      call get_command_argument(1,argument);read(argument,*)role
      if(mode/=1.or.(role/=1.and.role/=2))error stop 'Diagnostic role'
      MaxNumSoilCP=NumNod;MaxNumSoilHo=NumLay;i_n_model=1;iRedist=2
      if(allocated(Rho_last))deallocate(Rho_last)
      allocate(Rho_last(NumLay));Rho_last=Bdens(1:NumLay)
      pond=2d0;old_pond=pond
      h(1:NumNod)=10d0
      if(role==2)h(1:NumNod)=-100d0
      do i=1,NumNod
         theta(i)=watcon(i,h(i))
      end do
      before=pond+sum(theta(1:NumNod)*dz(1:NumNod))
      old_sat=ParamVG(2,1);thickness=0d0
      do i=1,NumNod
         if(layer(i)==1)thickness=thickness+dz(i)
      end do
      ! Declared synthetic component density increase, never field calibration.
      Bdens(1)=Bdens(1)+25d0
      call Change_MvGpars
      new_sat=ParamVG(2,1)
      call Adapt_WC_H(.false.)
      after=pond+sum(theta(1:NumNod)*dz(1:NumNod))
      err=0d0
      do i=1,NumNod
         err=max(err,abs(theta(i)-watcon(i,h(i))))
      end do
      write(*,'(a,10(1x,es26.17))')'SATURATED48_WITNESS', &
         before,after,old_pond,pond,old_sat,new_sat,thickness,sumDWC,sumAvail1,err
   end subroutine hybrid_tillage_hydraulic_cache_witness

'''.replace('\n','\r\n').encode('ascii')
    assert raw.count(decl)==raw.count(anchor)==1
    result=raw.replace(decl,decl+extra,1).replace(anchor,anchor+body,1)
    assert result.replace(decl+extra,decl,1).replace(anchor+body,anchor,1)==raw
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument('--provider',type=Path,required=True);p.add_argument('--build',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=('O0','O2'),required=True);a=p.parse_args()
    git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
    head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
    prepared_raw=(a.provider/'PREPARED.json').read_bytes();prepared=json.loads(prepared_raw)
    assert SHA(prepared_raw)=='a2f529bc5d69c9e15bdda4c7aeb643a48685b50e10c2c1fce9eb639faf8a2da5'
    for name,digest in prepared['provider_files'].items():assert SHA((a.provider/name).read_bytes())==digest
    compiler=Path(shutil.which('gfortran'));assert SHA(compiler.read_bytes())==prepared['toolchain']['gfortran']['sha256']
    original=(a.provider/'build/swap-selected/tillage.f90').read_bytes();assert SHA(original)==corrected.ORIGINAL_SHA
    inputs=prepared['inputs']['HYBRID_GRASSGROWTH_WATER'];case=a.provider/'distribution/SWAP_4.3.1/cases/2.grassgrowth'
    for name,digest in inputs.items():assert SHA((case/name).read_bytes())==digest
    assert a.build.is_dir() and not list(a.build.iterdir());a.output.mkdir()
    report=dict(status='RUNNING_ORIGINAL_SATURATION_COUNTEREXAMPLE',actual_source=head,original_source=corrected.ORIGINAL_SHA,previous_reference=corrected.previous.REFERENCE_SHA,corrected_reference=corrected.REFERENCE_SHA,provider_sha256=SHA(prepared_raw),compiler_sha256=SHA(compiler.read_bytes()),optimization=a.optimization,commands=[],contexts=[],physical_model_days=0,dynamic_SWAP_calls=0,synthetic_component_density_increment_kg_m3=25)
    save=lambda:(a.output/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n')
    def run(command,kind,cwd):
        started=time.perf_counter();q=subprocess.run(list(map(str,command)),cwd=cwd,capture_output=True,timeout=60)
        label='command-'+str(len(report['commands']));(a.output/(label+'.stdout')).write_bytes(q.stdout);(a.output/(label+'.stderr')).write_bytes(q.stderr)
        report['commands'].append(dict(command=list(map(str,command)),kind=kind,cwd=str(cwd),returncode=q.returncode,seconds=time.perf_counter()-started,stdout=label+'.stdout',stderr=label+'.stderr'));save();q.check_returncode();return q
    flags=['-'+a.optimization,'-fcheck=all','-ffree-line-length-none','-ffp-contract=off','-march=x86-64','-mtune=generic','-I.','-I'+str(a.provider/'build/swap-obj'),'-I'+str(a.provider/'build/ttutil-obj')]
    for role,production in [('previous38',corrected.previous.source(original)),('corrected48',corrected.source(original))]:
        build=a.build/role;build.mkdir();source=diagnostic(production);(build/'tillage.f90').write_bytes(source);(build/'driver.f90').write_text(driver(),newline='\n')
        for name in ('tillage.f90','driver.f90'):run([compiler,*flags,'-c',name],'compile',build)
        objects=[build/'tillage.o' if q.name=='tillage.o' else q for q in sorted((a.provider/'build/swap-obj').glob('*.o')) if q.name!='swap_main.o']
        exe=build/'saturated48.exe';run([compiler,'-fcheck=all','-o',exe,build/'driver.o',*objects,a.provider/'build/ttutil-obj/libttutil.a'],'link',build)
        for state in (1,2):
            work=build/('state-'+str(state));work.mkdir()
            for name in inputs:
                target=work/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((case/name).read_bytes())
            q=run([exe,str(state)],'original_initialization',work)
            assert b'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED' in q.stdout
            rows=[list(map(float,v.split()[1:])) for v in q.stdout.decode().splitlines() if v.startswith('SATURATED48_WITNESS ')];assert len(rows)==1
            before,after,old_pond,pond,old_sat,new_sat,thickness,excess,capacity,err=rows[0];assert err<1e-10
            if state==1:
                independent=(old_sat-new_sat)*thickness;assert independent>0 and capacity==0 and abs(excess-independent)<1e-12
                if role=='previous38':assert abs(before-after-independent)<1e-12 and pond==old_pond
                else:assert abs(before-after)<1e-12 and abs(pond-old_pond-independent)<1e-12
            else:assert capacity>0 and abs(before-after)<1e-12
            report['contexts'].append(dict(source_role=role,state=('SATURATED_ZERO_CAPACITY' if state==1 else 'UNSATURATED_NONZERO_CAPACITY'),actual_production_sha256=SHA(production),diagnostic_sha256=SHA(source),actual_executable_sha256=SHA(exe.read_bytes()),values=rows[0],independent_expelled_cm=((old_sat-new_sat)*thickness if state==1 else None),old_counterexample_expected=(role=='previous38' and state==1)));save()
    old,new=[v for v in report['contexts'] if v['state']=='UNSATURATED_NONZERO_CAPACITY'];assert old['values']==new['values'],'Nonzero-capacity physical observations changed'
    assert git('rev-parse','HEAD').decode().strip()==head
    report['status']='REAL_PREVIOUS_ZERO_CAPACITY_WATER_LOSS_CORRECTED_POND_TRANSFER_AND_EXACT_UNSATURATED_CONTROL_PASS';save();print(report['status'],a.optimization,head,flush=True)

if __name__=='__main__':main()
