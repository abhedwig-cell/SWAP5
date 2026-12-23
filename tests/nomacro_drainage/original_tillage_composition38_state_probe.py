"""Fresh changed-hydraulics coupled state/native/rollback controls; no model periods."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,struct,subprocess,sys,time
from contextlib import ExitStack
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'app/hybrid_water'))
import original_tillage_texture_reference as coupled
import original_tillage_initial_checkpoint as initial
import original_tillage_checkpoint as post
from original_tillage_coupled36_discovery import driver as initialization_driver
SHA=lambda b:hashlib.sha256(b).hexdigest()


def driver():
 text=initialization_driver()
 text=text.replace('use MOD_tillage, only: hybrid_tillage_pond_preservation_witness',
 '''use MOD_tillage
use MOD_grid, only: NumLay,NumNod
use MOD_texture_orgmat, only: BDENS
use MOD_MvG, only: ParamVG,CofGen
use variables, only: theta,h,pond,thetar,thetas,thetsl,ksatfit
use,intrinsic::iso_fortran_env,only:int8
use,intrinsic::ieee_arithmetic,only:ieee_value,ieee_quiet_nan''')
 text=text.replace('integer::mode', '''integer::phase,model,unit,i,index
logical::ok
character(len=16)::mode,argument
character(len=1024)::native
character(len=64)::binding
character(len=6),parameter::keys='abcdef'
type(hybrid_tillage_initial_state)::a
type(hybrid_tillage_post_event_state)::event
type(hybrid_tillage_coupled_state)::expected,observed,bad''')
 old="do mode=1,3\ncall hybrid_tillage_pond_preservation_witness(mode)\nend do"
 assert text.count(old)==1
 lines=[
 'call hybrid_tillage_texture_native_setup',
 'call get_command_argument(1,argument);read(argument,*)phase',
 'call get_command_argument(2,argument);read(argument,*)model',
 'call get_command_argument(3,mode);call get_command_argument(4,native)',
 'if(phase<1.or.phase>2.or.model<1.or.model>3)error stop "role"',
 'index=(phase-1)*3+model;binding=repeat(keys(index:index),64)',
 'swtill=1 ! Technical private-state control; input file remains SWTILL0.',
 'a%Ntill=2;a%iTill=1;a%Ntypes=2;a%i_n_model=model;a%iRedist=1',
 'a%MaxNumSoilHo=2;a%MaxNumSoilCP=2;a%Max_Z_tillage=2d0']
 for name in initial.INTEGER_ARRAYS:lines.append('a%'+name+'=[1,2]')
 for name,size in initial.REAL_ARRAYS.items():lines.append('a%'+name+'=[(dble(i),i=1,a%'+size+')]')
 lines.append('if(model==3)then')
 for name,size in initial.MATCH_ARRAYS.items():lines.append('a%'+name+'=[(dble(i),i=1,a%'+size+')]')
 lines += ['end if','if(phase==1)then',
 'call hybrid_tillage_restore_initial(a,ok)',
 'else']
 for name in post.INTEGERS+('Max_Z_tillage',):lines.append('event%'+name+'=a%'+name)
 lines.append('event%iTill=2')
 for name in {**post.INTEGER_ARRAYS,**post.REAL_ARRAYS}:
  lines.append('event%'+name+('=a%'+name if name in {**initial.INTEGER_ARRAYS,**initial.REAL_ARRAYS} else '=[1d0,2d0]'))
 lines.append('if(model==3)then')
 for name in post.MATCH_ARRAYS:lines.append('event%'+name+('=a%'+name if name in initial.MATCH_ARRAYS else '=[1d0,2d0]'))
 lines += ['end if','call hybrid_tillage_restore_post_event(event,ok)','end if',
 'if(.not.ok)error stop "private setup"',
 'call hybrid_tillage_capture_coupled(binding,expected,ok)',
 'if(.not.ok)error stop "authentic host plus technical private capture"',
 "if(trim(mode)=='cold_reject')then",
 "open(newunit=unit,file=trim(native),access='stream',form='unformatted',status='old')",
 'call hybrid_tillage_read_coupled(unit,binding,bad,ok);close(unit)',
 'if(ok)error stop "corrupt coupled native accepted"',
 'call check_current(expected)',
 "write(*,'(a)')'COUPLED_NATIVE_REFUSAL_NO_HOST_OR_PRIVATE_MUTATION'",'stop','end if',
 "if(trim(mode)=='cold')then",
 'call wreck_owned_state(expected)',
 "open(newunit=unit,file=trim(native),access='stream',form='unformatted',status='old')",
 'call hybrid_tillage_read_coupled(unit,binding,observed,ok);close(unit)',
 'if(.not.ok)error stop "fresh coupled native read"',
 'call hybrid_tillage_restore_coupled(observed,binding,ok)',
 'if(.not.ok)error stop "fresh coupled native restore"',
 'call check_current(expected)',
 "call write_native(trim(native)//'.cold.bin',observed)",
 "write(*,'(a)')'COUPLED_FRESH_NATIVE_ALL_HOST_PRIVATE_FIELDS_EXACT'",'stop','end if',
 "if(trim(mode)/='warm')error stop 'mode'",
 'call write_native(trim(native),expected)',
 'call wreck_owned_state(expected)',
 'call hybrid_tillage_restore_coupled(expected,binding,ok)',
 'if(.not.ok)error stop "atomic coupled rollback"',
 'call check_current(expected)',
 'bad=expected;bad%schema=2;call refuse(bad,expected)',
 "bad=expected;bad%binding=repeat('0',64);call refuse(bad,expected)",
 'bad=expected;bad%grid_dz(1)=bad%grid_dz(1)+1d0;call refuse(bad,expected)',
 'bad=expected;bad%water=bad%water(1:1);call refuse(bad,expected)',
 'bad=expected;bad%water(1)=ieee_value(0d0,ieee_quiet_nan);call refuse(bad,expected)',
 'bad=expected;bad%parameters(1,1)=ieee_value(0d0,ieee_quiet_nan);call refuse(bad,expected)',
 'bad=expected',
 'if(phase==1)then','bad%after_event%Ntill=1','else','bad%before_event%Ntill=1','end if',
 'call refuse(bad,expected)',
 'swtill=0;call hybrid_tillage_restore_coupled(expected,binding,ok)',
 'if(ok)error stop "inactive coupled restore accepted"',
 'swtill=1;call check_current(expected)',
 "write(*,'(a)')'COUPLED_ALL_FIELDS_ROLLBACK_8_RESTORE_REFUSALS_PASS'",
 'contains',
 'subroutine write_native(path,s)',
 'character(len=*),intent(in)::path',
 'type(hybrid_tillage_coupled_state),intent(in)::s',
 'integer::u','logical::accepted',
 "open(newunit=u,file=path,access='stream',form='unformatted',status='replace')",
 'call hybrid_tillage_write_coupled(u,binding,s,accepted);close(u)',
 'if(.not.accepted)error stop "coupled write"',
 'end subroutine','',
 'subroutine refuse(s,baseline)',
 'type(hybrid_tillage_coupled_state),intent(in)::s,baseline',
 'logical::accepted',
 'call hybrid_tillage_restore_coupled(s,binding,accepted)',
 'if(accepted)error stop "invalid restore accepted"',
 'call check_current(baseline)',
 'end subroutine','',
 'subroutine wreck_owned_state(baseline)',
 'type(hybrid_tillage_coupled_state),intent(in)::baseline',
 'type(hybrid_tillage_coupled_state)::changed','logical::accepted',
 'changed=baseline',
 'if(phase==1)then','changed%before_event%I_tillage(1)=0.25d0',
 'else','changed%after_event%I_tillage(1)=0.25d0','end if',
 'call hybrid_tillage_restore_coupled(changed,binding,accepted)',
 'if(.not.accepted)error stop "private overwrite control"',
 'BDENS(1:NumLay)=BDENS(1:NumLay)+11d0',
 'ParamVG(:,1:NumLay)=ParamVG(:,1:NumLay)+11d0',
 'CofGen(:,1:NumNod)=CofGen(:,1:NumNod)+11d0',
 'theta(1:NumNod)=theta(1:NumNod)+11d0;h(1:NumNod)=h(1:NumNod)-11d0',
 'thetar(1:NumNod)=thetar(1:NumNod)+11d0;thetas(1:NumNod)=thetas(1:NumNod)+11d0',
 'thetsl(1:NumLay)=thetsl(1:NumLay)+11d0;ksatfit(1:NumLay)=ksatfit(1:NumLay)+11d0',
 'pond=pond+11d0','end subroutine','',
 'subroutine check_current(baseline)',
 'type(hybrid_tillage_coupled_state),intent(in)::baseline',
 'type(hybrid_tillage_coupled_state)::now','logical::accepted',
 'integer::u1,u2,n,io','integer(int8),allocatable::x(:),y(:)',
 'call hybrid_tillage_capture_coupled(binding,now,accepted)',
 'if(.not.accepted)error stop "recapture coupled"',
 'if(now%phase/=baseline%phase.or.now%surface_water/=baseline%surface_water)error stop "scalar carry"']
 # An explicit independent inventory catches omissions from the native writer.
 for name in ['density','parameters','hydraulics','water','pressure','residual','saturated','layer_saturated','layer_conductivity']:
  lines.append('if(any(transfer(now%'+name+',[0_int8])/=transfer(baseline%'+name+',[0_int8])))error stop "'+name+' carry"')
 lines += [
 "open(newunit=u1,status='scratch',access='stream',form='unformatted')",
 "open(newunit=u2,status='scratch',access='stream',form='unformatted')",
 'call hybrid_tillage_write_coupled(u1,binding,baseline,accepted)',
 'if(.not.accepted)error stop "baseline serialize"',
 'call hybrid_tillage_write_coupled(u2,binding,now,accepted)',
 'if(.not.accepted)error stop "recapture serialize"',
 'inquire(unit=u1,size=n);allocate(x(n));rewind(u1);read(u1)x',
 'inquire(unit=u2,size=io);if(io/=n)error stop "native size carry"',
 'allocate(y(n));rewind(u2);read(u2)y;close(u1);close(u2)',
 'if(any(x/=y))error stop "complete private and physical native carry"',
 'end subroutine']
 # The dynamic marker precedes CONTAINS, keeping the initialization provenance.
 body='\n'.join(lines)
 text=text.replace(old,body)
 text=text.replace("write(*,'(a)')'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED'\nend program",'end program')
 text=text.replace('contains\nsubroutine write_native',"write(*,'(a)')'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED'\ncontains\nsubroutine write_native",1)
 return text


def setup_source(raw):
 declaration=b'   public :: DoTillage\r\n';contains=b'   contains\r\n'
 added=b'   public :: hybrid_tillage_texture_native_setup\r\n'
 body=('\r\n'.join([
 '   subroutine hybrid_tillage_texture_native_setup',
 '      MaxNumSoilCP=NumNod;MaxNumSoilHo=NumLay;i_n_model=1',
 '      if(allocated(Rho_last))deallocate(Rho_last)',
 '      allocate(Rho_last(NumLay));Rho_last=BDENS(1:NumLay)',
 '      BDENS(1)=1000d0 ! First original TEST density, not management data.',
 '      call Change_MvGpars',
 '   end subroutine hybrid_tillage_texture_native_setup',''])+'\r\n').encode('cp1252')
 assert raw.count(declaration)==raw.count(contains)==1
 result=raw.replace(declaration,declaration+added,1).replace(contains,contains+body,1)
 assert result.replace(declaration+added,declaration,1).replace(contains+body,contains,1)==raw
 return result


def crc64(raw):
 value=0
 for byte in raw:
  value^=byte<<56
  for _ in range(8):value=((value<<1)^(0x42F0E1EBA9EA3693 if value&(1<<63) else 0))&((1<<64)-1)
 return value


def main():
 p=argparse.ArgumentParser();p.add_argument('--provider',type=Path,required=True);p.add_argument('--build-O0',type=Path);p.add_argument('--build-O2',type=Path);p.add_argument('--output',type=Path,required=True)
 p.add_argument('--optimization',nargs='+',choices=['O0','O2'],default=['O0','O2']);a=p.parse_args()
 assert len(a.optimization)==len(set(a.optimization))
 assert all(getattr(a,'build_'+opt) is not None for opt in a.optimization)
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 prepared=json.loads((a.provider/'PREPARED.json').read_bytes())
 accepted='a2f529bc5d69c9e15bdda4c7aeb643a48685b50e10c2c1fce9eb639faf8a2da5'
 if os.name=='posix':
  assert len(a.optimization)==1
  accepted={'O0':'0b1fa95b0a69410a7f8f0d5f57529008cbcaa7ffa438b51885d39c223d8d7912','O2':'0fd5720c4b481c295895006186120782c6804aa2996f1454c5a776d0b8d16cbb'}[a.optimization[0]]
 else:assert os.name=='nt'
 assert SHA((a.provider/'PREPARED.json').read_bytes())==accepted
 for name,digest in prepared['provider_files'].items():assert SHA((a.provider/name).read_bytes())==digest
 compiler=Path(shutil.which('gfortran'));assert SHA(compiler.read_bytes())==prepared['toolchain']['gfortran']['sha256']
 original=(a.provider/'build/swap-selected/tillage.f90').read_bytes();generated=setup_source(coupled.source(original))
 with ExitStack() as stack:
  prior=Archive(GitArchiveSource(R,'28ea1dee6ed89f2dbb95ff00ce9d5a639c03a9e6'),'TILLAGE_HYDRAULIC37_WINDOWS_RAW_V1',stack)
  previous={str(phase)+'-'+str(model):prior.get('builds/tillage-hydraulic37-native-O0-v1/build/'+str(phase)+'-'+str(model)+'.bin') for phase in [1,2] for model in [1,2,3]}
 case=a.provider/'distribution/SWAP_4.3.1/cases/2.grassgrowth';inputs=prepared['inputs']['HYBRID_GRASSGROWTH_WATER']
 for name,digest in inputs.items():assert SHA((case/name).read_bytes())==digest
 a.output.mkdir();report=dict(status='RUNNING_COUPLED_COMPONENT_NOT_MANAGEMENT_QUALIFICATION',actual_source=head,selected_optimizations=a.optimization,original_provider_record_sha256=SHA((a.provider/'PREPARED.json').read_bytes()),actual_compiler_sha256=SHA(compiler.read_bytes()),original_physical_source_sha256=SHA(original),texture_reference_source_sha256=coupled.REFERENCE_SHA,generated_sha256=SHA(generated),controller_sha256=SHA(Path(__file__).read_bytes()),compiler_executions=0,link_executions=0,original_initialization_calls=0,dynamic_SWAP_calls=0,physical_model_days=0,authentic_inputs=inputs,technical_private_states_not_management_tables=True,contexts=[])
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8');save()
 for opt in a.optimization:
  root=getattr(a,'build_'+opt);assert root.is_dir() and not list(root.iterdir())
  build=root/'build';build.mkdir();(build/'tillage.f90').write_bytes(generated);(build/'driver.f90').write_text(driver(),encoding='utf8',newline='\n');commands=[]
  def run(command,kind,cwd=build):
   started=time.perf_counter();stem='command-'+str(len(commands))
   report[kind+'_executions']=report.get(kind+'_executions',0)+1
   if kind in ['warm','cold','native_negative']:report['original_initialization_calls']+=1
   save()
   try:child=subprocess.run(list(map(str,command)),cwd=cwd,capture_output=True,timeout=60)
   except subprocess.TimeoutExpired as error:
    (build/(stem+'.stdout')).write_bytes(error.stdout or b'');(build/(stem+'.stderr')).write_bytes(error.stderr or b'')
    commands.append(dict(command=list(map(str,command)),kind=kind,cwd=str(cwd),returncode=None,seconds=time.perf_counter()-started,stdout=stem+'.stdout',stderr=stem+'.stderr',role='CENSORED_TECHNICAL_TIMEOUT_NOT_A_PASS'))
    report['status']='CENSORED_TECHNICAL_TIMEOUT_NOT_A_PASS';save()
    (build/'CENSORED_COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n',encoding='utf8')
    raise
   (build/(stem+'.stdout')).write_bytes(child.stdout);(build/(stem+'.stderr')).write_bytes(child.stderr)
   commands.append(dict(command=list(map(str,command)),kind=kind,cwd=str(cwd),returncode=child.returncode,seconds=time.perf_counter()-started,stdout=stem+'.stdout',stderr=stem+'.stderr'))
   save();child.check_returncode();return child
  flags=['-'+opt,'-fcheck=all','-ffree-line-length-none','-ffp-contract=off','-march=x86-64','-mtune=generic','-I.','-I'+str(a.provider/'build/swap-obj'),'-I'+str(a.provider/'build/ttutil-obj')]
  run([compiler,*flags,'-c','tillage.f90'],'compiler');run([compiler,*flags,'-c','driver.f90'],'compiler')
  objects=[build/'tillage.o' if v.name=='tillage.o' else v for v in sorted((a.provider/'build/swap-obj').glob('*.o')) if v.name!='swap_main.o'];exe=build/('coupled-state.exe' if os.name=='nt' else 'coupled-state')
  run([compiler,'-fcheck=all','-o',exe,build/'driver.o',*objects,a.provider/'build/ttutil-obj/libttutil.a'],'link')
  def execute(phase,model,mode,path,label):
   work=root/'contexts'/label;work.mkdir(parents=True)
   for name in inputs:
    target=work/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((case/name).read_bytes())
   return run([exe,str(phase),str(model),mode,path],{'warm':'warm','cold':'cold','cold_reject':'native_negative'}[mode],work)
  for phase in [1,2]:
   for model in [1,2,3]:
    label=str(phase)+'-'+str(model);native=build/(label+'.bin')
    warm=execute(phase,model,'warm',native,label+'-warm');assert b'COUPLED_ALL_FIELDS_ROLLBACK_8_RESTORE_REFUSALS_PASS' in warm.stdout
    raw=native.read_bytes();assert raw[:8]==b'S5TXJ001' and raw[8:72]==coupled.REFERENCE_SHA.encode()
    assert crc64(raw[136:-8])==struct.unpack('<Q',raw[-8:])[0]
    cold=execute(phase,model,'cold',native,label+'-cold');assert b'COUPLED_FRESH_NATIVE_ALL_HOST_PRIVATE_FIELDS_EXACT' in cold.stdout and Path(str(native)+'.cold.bin').read_bytes()==raw
    nl,nn=struct.unpack('<ii',raw[144:152])
    finite=bytearray(raw);finite[164+28*nn+4*nl]^=1
    nan_pond=raw[:156]+struct.pack('<d',float('nan'))+raw[164:]
    poisons={'magic':b'X'+raw[1:],'source':raw[:8]+b'0'+raw[9:],'binding':raw[:72]+b'0'+raw[73:],'schema':raw[:136]+struct.pack('<i',2)+raw[140:],'nodes':raw[:148]+struct.pack('<i',2147483647)+raw[152:],'nan_pond':nan_pond,'nan_pond_valid_crc':nan_pond[:-8]+struct.pack('<Q',crc64(nan_pond[136:-8])),'finite_density_byte_crc':bytes(finite),'truncated':raw[:-1],'trailer':raw+b'X','crc':raw[:-1]+bytes([raw[-1]^1])}
    for role,poison in poisons.items():
     path=build/(label+'-'+role+'.bin');path.write_bytes(poison);child=execute(phase,model,'cold_reject',path,label+'-'+role);assert b'COUPLED_NATIVE_REFUSAL_NO_HOST_OR_PRIVATE_MUTATION' in child.stdout
    foreign=build/(label+'-previous-reference.bin');foreign.write_bytes(previous[label]);child=execute(phase,model,'cold_reject',foreign,label+'-previous-reference');assert b'COUPLED_NATIVE_REFUSAL_NO_HOST_OR_PRIVATE_MUTATION' in child.stdout
    report['contexts'].append(dict(foreign_previous_reference_sha256=SHA(previous[label]),foreign_previous_reference_actual_source='89cac208f116b64ec26135f8cfd70c780eea75d9',foreign_previous_reference_refusals=1,optimization=opt,phase=phase,model=model,actual_source=head,native_bytes=len(raw),native_sha256=SHA(raw),fresh_cold_exact=True,all_owned_fields_overwritten_then_restored=True,restore_refusals=8,native_refusals={k:SHA(v) for k,v in poisons.items()},independent_crc64_exact=True));save()
  (build/'BUILD.json').write_text(json.dumps(dict(actual_source=head,generated_sha256=SHA(generated),executable_sha256=SHA(exe.read_bytes()),commands=commands,original_linked_objects={v.name:SHA(v.read_bytes()) for v in objects if v.parent!=build}),indent=2)+'\n',encoding='utf8')
  print(opt,'COUPLED_STATE_BOTH_PHASES_THREE_MODELS_FRESH_NATIVE_AND_ROLLBACK_PASS',flush=True)
 report['status']='TEXTURE_COUPLED_ALL_ACTIVE_FIELDS_NATIVE_COLD_CRC_AND_GENUINE_PREVIOUS_REFERENCE_REFUSALS_PASS_NOT_MANAGEMENT_QUALIFICATION';save()


if __name__=='__main__':main()
