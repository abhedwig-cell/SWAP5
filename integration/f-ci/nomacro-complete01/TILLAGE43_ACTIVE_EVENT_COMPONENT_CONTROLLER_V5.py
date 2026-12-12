"""Synthetic event/reconsolidation component, not a coupled SWAP model period.

Run the retained original initialization and corrected M38 tillage component.
Only the selected component is stepped, with explicitly synthetic rain pulses.
The original SDK object closure is linked unchanged; two new translation units
provide the corrected component and its driver. No original SDK is recompiled.
"""
from pathlib import Path
import argparse,hashlib,json,math,os,shutil,subprocess,sys,time
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
E=Path(__file__).parent
sys.path.insert(0,str(R/'app/hybrid_water'))
import original_tillage_texture_reference as reference
SHA=lambda b:hashlib.sha256(b).hexdigest()
DRIVER='''program synthetic_event_component
use MOD_tillage,only:DoTillage,hybrid_tillage_coupled_state, &
 hybrid_tillage_capture_coupled,hybrid_tillage_restore_coupled,hybrid_tillage_write_coupled
use MOD_arrays,only:fillen
use MOD_swap_base,only:swmacro,swtill
use MOD_texture_orgmat,only:bdens
use MOD_grid,only:NumNod,dz
use MOD_meteo,only:nraidt
use variables,only:t1900,pond,theta
use swap_exchange,only:swap_input,swap_output
implicit none
interface
subroutine SWAP(iCaller,iTask,tstart_in,tend_in,swp_file,outfile,toswap,fromswap)
use MOD_arrays,only:fillen
use swap_exchange,only:swap_input,swap_output
integer,intent(in)::iCaller,iTask
real(8),intent(inout)::tstart_in,tend_in
character(len=fillen),intent(in),optional::swp_file,outfile
type(swap_input),intent(in),optional::toswap
type(swap_output),intent(out),optional::fromswap
end subroutine
end interface
type(hybrid_tillage_coupled_state)::state,first_state
real(8)::first,last,base,before,after
integer::k,u
logical::ok
character(len=fillen)::filename
character(len=64)::binding
filename='swap.swp';binding=repeat('4',64)
first=0d0;last=0d0
call SWAP(0,1,first,last,swp_file=filename)
if(swmacro/=0.or.swtill/=1)error stop 'Active synthetic tillage input required'
base=t1900
do k=0,34
 t1900=base+dble(k)
 ! Explicit synthetic component stimulus: 0.1cm per calendar point.
 nraidt=0.1d0
 before=pond+sum(theta(1:NumNod)*dz(1:NumNod))
 call DoTillage(2)
 after=pond+sum(theta(1:NumNod)*dz(1:NumNod))
 if(abs(after-before)>1d-10)error stop 'Synthetic component water conservation'
 write(*,'(a,1x,i0,5(1x,es26.17))')'SYNTHETIC_TILLAGE_POINT',k,t1900,bdens(1),before,after,nraidt
 call hybrid_tillage_capture_coupled(binding,state,ok)
 if(.not.ok)error stop 'Synthetic active component capture refused'
 if(k==0)first_state=state
 if(k==1)then
  open(newunit=u,file='actual-day1.bin',access='stream',form='unformatted',status='replace')
  call hybrid_tillage_write_coupled(u,binding,state,ok);close(u)
  if(.not.ok)error stop 'Synthetic component original write'
  call hybrid_tillage_restore_coupled(first_state,binding,ok)
  if(.not.ok)error stop 'Synthetic component restore refused'
  t1900=base+1d0;nraidt=0.1d0
  call DoTillage(2)
  call hybrid_tillage_capture_coupled(binding,state,ok)
  if(.not.ok)error stop 'Synthetic component replay capture'
  open(newunit=u,file='replayed-day1.bin',access='stream',form='unformatted',status='replace')
  call hybrid_tillage_write_coupled(u,binding,state,ok);close(u)
  if(.not.ok)error stop 'Synthetic component replay write'
 end if
end do
write(*,'(a)')'SYNTHETIC_ACTIVE_COMPONENT_ONLY_NO_DYNAMIC_SWAP_MODEL_TASK'
end program
'''
def main():
 p=argparse.ArgumentParser();p.add_argument('--build',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--reuse-components-from',type=Path,required=True);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 assert head=='917126076a371ab8f4a0cf1ad89fa5c910dd0656'
 assert subprocess.check_output(['git','rev-parse',head+'^{tree}'],cwd=R)==subprocess.check_output(['git','rev-parse','3ee317057142a648005e846dbca439433231afe1^{tree}'],cwd=R)
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert a.build.is_dir() and not list(a.build.iterdir())
 provider=Path('C:/Users/Veldh012/swap5-coverage-evidence/J_windows_provider');sdk=provider/'build'
 assert SHA((provider/'PREPARED.json').read_bytes())=='a2f529bc5d69c9e15bdda4c7aeb643a48685b50e10c2c1fce9eb639faf8a2da5'
 compiler=Path(shutil.which('gfortran'));assert SHA(compiler.read_bytes())=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
 original=(sdk/'swap-selected/tillage.f90').read_bytes();source=reference.source(original)
 (a.build/'tillage.f90').write_bytes(source);(a.build/'driver.f90').write_text(DRIVER)
 objects=[a.build/'tillage.o' if q.name=='tillage.o' else q for q in sorted((sdk/'swap-obj').glob('*.o')) if q.name!='swap_main.o']
 out=E/('tillage43-active-event-component-'+a.optimization+'-v5');out.mkdir()
 report=dict(status='RUNNING_SYNTHETIC_ACTIVE_COMPONENT_NOT_HOST_QUALIFICATION',actual_source=head,controller_sha256=SHA(Path(__file__).read_bytes()),physical_reference_sha256=reference.REFERENCE_SHA,compiled_component_sha256=SHA(source),driver_sha256=SHA((a.build/'driver.f90').read_bytes()),original_linked_object_sha256={q.name:SHA(q.read_bytes()) for q in objects if q.parent!=a.build},commands=[],contexts=[],physical_model_days=0,dynamic_SWAP_model_calls=0)
 def save():(out/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n')
 def run(cmd,cwd):
  start=time.perf_counter();q=subprocess.run(list(map(str,cmd)),cwd=cwd,capture_output=True,timeout=60)
  n='command-'+str(len(report['commands']));(out/(n+'.stdout')).write_bytes(q.stdout);(out/(n+'.stderr')).write_bytes(q.stderr)
  report['commands'].append(dict(command=list(map(str,cmd)),returncode=q.returncode,stdout=n+'.stdout',stderr=n+'.stderr',seconds=time.perf_counter()-start));save();q.check_returncode();return q
 flags=['-'+a.optimization,'-fcheck=all','-ffree-line-length-none','-ffp-contract=off','-march=x86-64','-mtune=generic','-I.','-I'+str(sdk/'swap-obj'),'-I'+str(sdk/'ttutil-obj')]
 old=a.reuse_components_from
 assert (old/'tillage.f90').read_bytes()==(a.build/'tillage.f90').read_bytes()
 assert (old/'driver.f90').read_bytes()==(a.build/'driver.f90').read_bytes()
 exe=old/'synthetic-component.exe';assert exe.is_file()
 prior=json.loads((E/('tillage43-active-event-component-'+a.optimization+'-v3/RESULT.json')).read_bytes())
 assert prior['actual_source']=='3ee317057142a648005e846dbca439433231afe1' and prior['compiled_component_sha256']==SHA(source) and '-'+a.optimization in prior['commands'][0]['command']
 report.update(actual_reused_binary_source=prior['actual_source'],actual_reused_binary_path=str(exe),actual_reused_binary_sha256=SHA(exe.read_bytes()),previous_compile_commands=prior['commands'][:3],compiler_executions=0,reused_component_and_driver_bytes_exact=True)

 fixtures=E.parent/'tillage43-synthetic-inputs-v5';manifest=json.loads((fixtures/'SYNTHETIC_SOURCE.json').read_bytes())
 for item in manifest['contexts']:
  name=item['case'];work=a.build/name;work.mkdir()
  for rel,digest in item['inventory'].items():
   b=(fixtures/name/rel).read_bytes();assert SHA(b)==digest;target=work/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
  q=run([exe],work);rows=[v.split()[1:] for v in q.stdout.decode().splitlines() if v.startswith('SYNTHETIC_TILLAGE_POINT ')]
  assert len(rows)==35 and b'SYNTHETIC_ACTIVE_COMPONENT_ONLY_NO_DYNAMIC_SWAP_MODEL_TASK' in q.stdout
  rho=1300.0;errors=[];coeff=item['synthetic_coefficients']
  for k,row in enumerate(rows):
   index,clock,density,before,after,rain=map(float,row);assert index==k and rain==0.1
   if k in [0,14]:rho-=item['synthetic_events'][0][2]*(rho-coeff['Rho_tillage'])
   else:rho=1300.0-(1300.0-rho)*math.exp(-coeff['k_R']*rain*10)
   errors.append(abs(density-rho));assert errors[-1]<1e-10 and abs(after-before)<=1e-10
  native=(work/'actual-day1.bin').read_bytes();assert native==(work/'replayed-day1.bin').read_bytes()
  report['contexts'].append(dict(case=name,technical_calendar_points=35,maximum_independent_density_error=max(errors),replayed_coupled_native_exact=True,coupled_native_sha256=SHA(native),physical_model_days=0));save()
 report['status']='FIVE_ADDITIONAL_SYNTHETIC_ACTIVE_MODEL_REDISTRIBUTION_EVENT_AND_REPLAY_COMPONENTS_PASS_NOT_HOST_QUALIFICATION';save();print(report['status'],a.optimization,flush=True)
if __name__=='__main__':main()
