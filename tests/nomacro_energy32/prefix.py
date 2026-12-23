"""Four genuine coupled steps, real fresh-process state restore and late retry.

The small test image is explicit caller state, not an application-native schema.
Only one new neutral caller is compiled; all seven actual parent units are reused.
"""
import argparse,hashlib,json,math,os,pathlib,shutil,struct,subprocess,sys,time
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy32.reference import request,read_result,observe,same,stock,phase_stock,exterior,EX
H=lambda b:hashlib.sha256(b).hexdigest()
BODY='''program prefix
 use iso_fortran_env,only:real64,int64,int32
 use ieee_arithmetic,only:ieee_value,ieee_quiet_nan
 use mod_phase_soil_contact32
 use mod_soil_energy08
 use mod_soil_energy08_packet
 use mod_pure_water_phase31
 use mod_linear_mixture_sensible_storage,only:initialize_linear_mixture_sensible_storage_parameters
 implicit none
 type(soil_energy08_request_t)::r,final_request
 type(pure_water31_properties_t)::p
 type(pure_water31_state_t)::s
 type(phase_soil32_result_t)::result,plain,failed,empty
 real(real64)::heat,k,water(3),temperature(3),change
 real(real64),parameter::heats(4)=[0d0,2d6,2d6,-4d6]
 integer::index,step,start,i,hknown=1,soil_unit,role_unit,phase_unit,ordinal=0,u,ios
 integer(int32)::nodes
 integer(int64),allocatable::before(:)
 character(32)::route
 character(2048)::image
 character(8)::tag
 character(1)::extra
 call get_command_argument(1,route);call get_command_argument(2,image)
 if(trim(route)/='hot'.and.trim(route)/='cold'.and.trim(route)/='retry')error stop 'TEST_ROUTE'
 open(newunit=soil_unit,file='SOIL_PARENT.txt',status='new',action='write')
 open(newunit=role_unit,file='PARENT_ROLES.txt',status='new',action='write')
 open(newunit=phase_unit,file='PHASE_PARENT.txt',status='new',action='write')
 p=pure_water31_properties_t(2100d0,-50d0,50d0,.true.,'LABELLED_CONTROL_NOT_HISTORICAL');k=.2d0
 call fixture(1,r);water=r%water0;temperature=r%temperature0;s=pure_water31_state_t(0d0,10d0,-5d0);start=1
 if(trim(route)/='hot')then
  open(newunit=u,file=trim(image),status='old',access='stream',form='unformatted',action='read')
  read(u,iostat=ios)tag,nodes,s%liquid,s%ice,s%temperature,water,temperature
  if(ios/=0.or.tag/='E32TEST1'.or.nodes/=3)error stop 'TEST_IMAGE_IDENTITY'
  read(u,iostat=ios)extra
  if(ios>=0)error stop 'TEST_IMAGE_TRAILING_OR_IO'
  close(u);start=3
 endif
 do step=start,4
  index=step;call fixture(1,r);r%water0=water;r%temperature0=temperature
  do i=1,3
   r%water1(i)=r%water0(i)+(r%water_face(i)-r%water_face(i+1)+r%water_in(i)-r%water_out(i))/r%dz(i)
   change=-r%dz(i)*(r%water1(i)-r%water0(i));r%gas_in(i)=max(change,0d0)+.002d0;r%gas_out(i)=max(-change,0d0)+.002d0
  enddo
  if(trim(route)=='retry'.and.step==3)then
   index=-3;heat=1d10;before=capture_input();call save_bits('REFUSED_INPUT_BEFORE.bin',before)
   call trial_phase_soil32(r,p,s,heat,.true.,k,failed,observe)
   call save_bits('REFUSED_INPUT_AFTER.bin',capture_input())
   if(any(before/=capture_input()))error stop 'PREFIX_REFUSAL_CHANGED_INPUT'
   if(failed%produced.or.failed%soil_calls<1)error stop 'PREFIX_REFUSAL_NOT_ACTUAL_POST_SOIL'
   empty=phase_soil32_result_t();empty%status=failed%status;empty%soil_calls=failed%soil_calls
   empty%phase_calls=failed%phase_calls;empty%scalar_iterations=failed%scalar_iterations
   empty%last_soil_status=failed%last_soil_status;empty%last_phase_status=failed%last_phase_status
   if(any(capture_result(failed)/=capture_result(empty)))error stop 'PREFIX_PARTIAL_PUBLICATION'
   call emit(failed);index=step
  endif
  heat=heats(step);before=capture_input()
  call trial_phase_soil32(r,p,s,heat,.true.,k,result,observe)
  if(any(before/=capture_input()))error stop 'PREFIX_CHANGED_INPUT'
  call trial_phase_soil32(r,p,s,heat,.true.,k,plain)
  if(any(before/=capture_input()))error stop 'PREFIX_UNOBSERVED_CHANGED_INPUT'
  if(any(capture_result(result)/=capture_result(plain)))error stop 'PREFIX_OBSERVER_NOT_NEUTRAL'
  call emit(result)
  if(.not.result%produced)error stop 'ACTUAL_PREFIX_STEP_REFUSED'
  block
   character(128)::filename
   write(filename,'(a,i0,a)')'result-step-',step,'.bin';call save_bits(trim(filename),capture_result(result))
   write(filename,'(a,i0,a)')'accepted-step-',step,'.bin'
   open(newunit=u,file=trim(filename),status='new',access='stream',form='unformatted',action='write')
   write(u)'E32TEST1',int(3,int32),result%phase%candidate%liquid,result%phase%candidate%ice, &
    result%phase%candidate%temperature,r%water1,result%soil%temperature
   close(u)
  end block
  s=result%phase%candidate;water=r%water1;temperature=result%soil%temperature
 enddo
 close(soil_unit);close(role_unit);close(phase_unit)
 contains
 subroutine save_bits(filename,values)
  character(*),intent(in)::filename
  integer(int64),intent(in)::values(:)
  integer::unit
  open(newunit=unit,file=filename,status='new',access='stream',form='unformatted',action='write')
  write(unit)int(size(values),int32),values;close(unit)
 end subroutine
 subroutine emit(v)
  type(phase_soil32_result_t),intent(in)::v
  write(*,'(a,8(1x,i0),2(1x,l1))')'CASE',index,1,v%status,v%soil_calls,v%phase_calls, &
   v%scalar_iterations,v%last_soil_status,v%last_phase_status,v%produced,v%whole_swap_energy_qualified
  write(*,'(a,3(1x,i0),9(1x,es26.17e3))')'PHASE_INPUT',1,1,1,p%ice_cp,p%tmin,p%tmax,s%liquid,s%ice,s%temperature,heat,k,0d0
  call write_energy08_request(6,r)
  if(v%produced)then
   write(*,'(a,12(1x,es26.17e3))')'JOINT',v%phase%candidate%liquid,v%phase%candidate%ice,v%phase%candidate%temperature, &
    v%contact_temperature_used,v%contact_into_phase_j_m2,v%contact_law_residual_j_m2,v%heat_rounding_residual_j_m2, &
    v%soil_inventory_change_j_m2,v%phase_inventory_change_j_m2,v%external_soil_energy_j_m2,v%external_phase_heat_j_m2,v%combined_residual_j_m2
   final_request=r;final_request%contact(1)=k;final_request%contact_t(1)=v%contact_temperature_used;final_request%contact_available(1)=.true.
   call write_energy08_request(6,final_request);call write_energy08_result(6,v%soil)
  endif
 end subroutine
'''
def render():
 text=(ROOT/'tests/nomacro_energy32/driver.f90').read_text();start=text.index(' subroutine fixture(');end=text.rindex('end program')
 helpers=text[start:end];assert helpers.count(' subroutine fixture(')==helpers.count(' subroutine observe(')==1
 return (BODY+helpers+'end program\n').encode(),dict(original_neutral_driver_sha256=H((ROOT/'tests/nomacro_energy32/driver.f90').read_bytes()),literal_helper_body_sha256=H(helpers.encode()),physical_kernel_copied=False)

def scan(folder):
 rows=iter((folder/'STDOUT.txt').read_text().splitlines());records=[]
 for line in rows:
  h=line.split();assert h[0]=='CASE';rid=int(h[1]);phase=next(rows).split();values=list(map(float,phase[4:]));p=dict(zip(['cp','tmin','tmax','liquid','ice','t','q','k','reserved'],values));original=request(rows)
  item=dict(id=rid,phase_input=p,original=original,status=int(h[3]),produced=h[9]=='T')
  if item['produced']:
   line=next(rows).split();assert line[0]=='JOINT';item['joint']=list(map(float,line[1:]));item['final']=request(rows);item['soil']=read_result(rows,3)
  records.append(item)
 return records

def qualify(output,write_reports=True):
 groups={name:scan(output/name) for name in ['hot','cold','retry']};assert [r['id'] for r in groups['hot']]==[1,2,3,4]
 assert [r['id'] for r in groups['cold']]==[3,4] and [r['id'] for r in groups['retry']]==[-3,3,4]
 heats=[0.,2e6,2e6,-4e6];by_hot={r['id']:r for r in groups['hot']};reports={}
 for route,rows in groups.items():
  cases=[]
  for row in rows:
   rid=row['id'];step=abs(rid)
   expected_phase=[0.,10.,-5.] if step==1 else by_hot[step-1]['joint'][:3]
   assert [row['phase_input'][k] for k in ['liquid','ice','t']]==expected_phase
   assert row['original']['water0']==([.25]*3 if step==1 else by_hot[step-1]['final']['water1'])
   assert row['original']['temperature0']==([15.,10.,8.] if step==1 else by_hot[step-1]['soil']['temperature'])
   assert row['phase_input']['q']==(1e10 if rid<0 else heats[step-1])
   p=dict(mode=1,cp=2100.,tmin=-50.,tmax=50.,known=1,owner=1,liquid=expected_phase[0],ice=expected_phase[1],t=expected_phase[2],q=1e10 if rid<0 else heats[step-1],hknown=1,k=.2)
   cases.append(dict(name=route+'-step-'+str(rid),record_id=rid,input=p,expected_status=3204 if rid<0 else 0,requires_actual_produced_soil_before_refusal=rid<0))
  reports[route]=observe(output/route,cases)
  if write_reports:(output/route/'INDEPENDENT.json').write_text(json.dumps(reports[route],indent=2)+'\n')
  else:assert reports[route]==json.loads((output/route/'INDEPENDENT.json').read_bytes())
 for route in ['cold','retry']:
  for step in [3,4]:
   for stem in ['result-step-','accepted-step-']:
    assert (output/'hot'/(stem+str(step)+'.bin')).read_bytes()==(output/route/(stem+str(step)+'.bin')).read_bytes()
 assert (output/'retry/REFUSED_INPUT_BEFORE.bin').read_bytes()==(output/'retry/REFUSED_INPUT_AFTER.bin').read_bytes()
 image=(output/'hot/accepted-step-2.bin').read_bytes();assert len(image)==84
 tag,n,*values=struct.unpack('<8si9d',image);assert tag==b'E32TEST1' and n==3
 assert values==by_hot[2]['joint'][:3]+by_hot[2]['final']['water1']+by_hot[2]['soil']['temperature']
 prefixes={}
 with localcontext() as ctx:
  ctx.prec=100;origin=by_hot[1];p=origin['phase_input'];initial=D(10000)*stock(origin['original'],origin['original']['water0'],origin['original']['temperature0'])+phase_stock(EX(p['liquid']),EX(p['ice']),EX(p['t']),EX(p['cp']))
  for route in ['hot','cold','retry']:
   rows=groups['hot'] if route=='hot' else groups['hot'][:2]+[r for r in groups[route] if r['id']>0]
   external=D(0);residuals=[]
   for row in rows:
    c=row['final'];t=row['soil']['temperature'];liquid,ice,tp=map(EX,row['joint'][:3]);p=row['phase_input']
    external+=D(10000)*exterior(c,t)+EX(p['q']);final=D(10000)*stock(c,c['water1'],t)+phase_stock(liquid,ice,tp,EX(p['cp']))
    residual=final-initial-external;assert abs(residual)<=D('1e-5');residuals.append(str(residual))
   prefixes[route]=residuals
  maximum=max(abs(D(v)) for rows in prefixes.values() for v in rows)
 return dict(status='ACTUAL_FOUR_STEP_ACTIVE_WATER_GAS_PHASE_CONTACT_FULL_ORIGIN_PREFIX_AND_FRESH_PROCESS_RESTORE_RETRY_PASS',full_prefix_residuals_J_m2=prefixes,maximum_prefix_residual_J_m2=str(maximum),complete_hot_cold_and_retry_result_and_physical_state_bytes_exact=True,actual_post_soil_refusal_input_bytes_exact=True,restored_cut=2,restored_liquid_kg_m2=by_hot[2]['joint'][0],restored_ice_kg_m2=by_hot[2]['joint'][1],restored_temperature_C=by_hot[2]['joint'][2],test_explicit_state_image_sha256=H(image),application_native_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)

def run(parent,output,opt):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 old=json.loads((parent/'BUILD.json').read_bytes());compiler=pathlib.Path(shutil.which('gfortran'));assert H(compiler.read_bytes())==old['compiler_sha256'] and old['optimization']==opt
 imported={}
 for i,(name,pin) in enumerate(old['sources'].items()):
  assert H((ROOT/name).read_bytes())==pin
  if i<7:
   p=parent/(str(i)+'.o');assert H(p.read_bytes())==old['objects'][p.name];imported[p.name]=p
 assert len(imported)==7
 modules={p.name:H(p.read_bytes()) for p in parent.glob('*.mod')};assert modules
 output.mkdir(exist_ok=False,parents=True);source,identity=render();(output/'caller.f90').write_bytes(source);flags=old['flags'];calls=[];started=time.perf_counter()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip()
 (output/'BUILD_ATTEMPT.json').write_text(json.dumps(dict(actual_new_caller_source=head,parent_original_actual_source=old['actual_source'],parent_BUILD_sha256=H((parent/'BUILD.json').read_bytes()),compiler_sha256=old['compiler_sha256'],optimization=opt,flags=flags,render_identity=identity,generated_caller_sha256=H(source)),indent=2)+'\n')
 def invoke(args,label):
  p=subprocess.run(args,cwd=output,capture_output=True);(output/(label+'.stdout')).write_bytes(p.stdout);(output/(label+'.stderr')).write_bytes(p.stderr);calls.append(dict(argv=args,returncode=p.returncode));assert p.returncode==0,p.stderr.decode(errors='replace')
 invoke([str(compiler),*flags,'-J'+str(output),'-I'+str(parent),'-c',str(output/'caller.f90'),'-o',str(output/'caller.o')],'compile')
 exe=output/('prefix32.exe' if os.name=='nt' else 'prefix32');invoke([str(compiler),*flags,*map(str,imported.values()),str(output/'caller.o'),'-o',str(exe)],'link')
 for name,pin in modules.items():assert H((parent/name).read_bytes())==pin
 build=dict(actual_new_caller_source=head,parent_original_actual_source=old['actual_source'],parent_BUILD=old,parent_BUILD_sha256=H((parent/'BUILD.json').read_bytes()),compiler_sha256=old['compiler_sha256'],optimization=opt,flags=flags,render_identity=identity,generated_caller_sha256=H(source),method_sources={n:H((ROOT/n).read_bytes()) for n in ['tests/nomacro_energy32/prefix.py','tests/nomacro_energy32/reference.py','reference/soil-energy08/oracle.py']},actual_imported_objects={name:H(p.read_bytes()) for name,p in imported.items()},actual_imported_modules=modules,new_caller_object_sha256=H((output/'caller.o').read_bytes()),executable_sha256=H(exe.read_bytes()),invocations=calls,compile_link_seconds=time.perf_counter()-started,original_B1_units_compiled=0,old_model_periods_repeated=0)
 (output/'BUILD.json').write_text(json.dumps(build,indent=2)+'\n')
 for route in ['hot','cold','retry']:
  folder=output/route;folder.mkdir();args=[str(exe),route]
  if route!='hot':
   image=(output/'hot/accepted-step-2.bin').read_bytes();(folder/'IMPORTED_TEST_STATE.bin').write_bytes(image);args.append(str(folder/'IMPORTED_TEST_STATE.bin'))
  started=time.perf_counter();p=subprocess.run(args,cwd=folder,capture_output=True);(folder/'STDOUT.txt').write_bytes(p.stdout);(folder/'STDERR.txt').write_bytes(p.stderr)
  (folder/'EXECUTION.json').write_text(json.dumps(dict(argv=args,returncode=p.returncode,seconds=time.perf_counter()-started,executable_sha256=build['executable_sha256'],role='TEST_EXPLICIT_CALLER_STATE_NOT_APPLICATION_NATIVE'),indent=2)+'\n');assert p.returncode==0,p.stderr.decode(errors='replace')
 result=qualify(output);result.update(actual_new_caller_source=head,parent_original_actual_source=old['actual_source'],compiler_sha256=old['compiler_sha256'],optimization=opt,new_driver_compile_link_invocations=2,unchanged_actual_numerical_objects_reused=7,old_model_periods_repeated=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--parent',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.parent.resolve(),a.output.resolve(),a.opt)
