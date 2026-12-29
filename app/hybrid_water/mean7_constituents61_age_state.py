"""Bounded AGE61 roundoff caches on the existing physical Agemsy owner."""
from pathlib import Path
import hashlib,math,struct
import mean7_constituents61_age_numeric as provider
H=lambda b:hashlib.sha256(b).hexdigest()
PARENT='6445d0ad8ce2d52dd840abbf18c585d1f71a2e812f65a52c45be6993734dfbb1'
TAG=b'S5ARC061'
GROUNDWATER_PARENT='ee86799f0079a0ae2fccd954f26c586f5c9cddd81a14ee9d8dfa188de4f0a142'


def parent_sha(text):
 actual=H(text.encode('cp1252'))
 if actual==PARENT:return actual
 if actual!=GROUNDWATER_PARENT:raise ValueError('Foreign complete AGE61 numerical adapter parent')
 # Preserve the existing groundwater calendar's stronger private reset witness.
 # Only these two exact additions distinguish its entire solute parent.
 before='   use hybrid_age_output_state,only:output_assert_age_clock\n'
 after='   use hybrid_age_output_state,only:output_assert_age_clock,pending_header\n'
 added="      if(transfer(age_saved_cumulative_reset,0)/=pending_header(13).or. &\n         transfer(age_saved_interval_reset,0)/=pending_header(14)) &\n         error stop 'Inconsistent original AGE private reset flags and calendar'\n\n"
 assert text.count(after)==text.count(added)==1
 inverse=text.replace(after,before,1).replace(added,'',1)
 if H(inverse.encode('cp1252'))!=PARENT:raise ValueError('Changed AGE groundwater parent beyond exact stronger private-calendar witnesses')
 return actual


def enabled(project):
 from mean7_constituents61_native import enabled as selected
 return project.age and selected(project)


def helpers():
 return '''
subroutine age61_add(value,carry,increment)
 real(8),intent(inout)::value,carry
 real(8),intent(in)::increment
 real(8)::adjusted,running
 adjusted=increment-carry;running=value+adjusted
 carry=(running-value)-adjusted;value=running
end subroutine
subroutine age61_add_vector(value,carry,increment)
 real(8),intent(inout)::value(:),carry(:)
 real(8),intent(in)::increment(:)
 integer::i
 if(size(value)/=size(carry).or.size(value)/=size(increment))error stop 'Foreign AGE61 counter shape'
 do i=1,size(value)
  call age61_add(value(i),carry(i),increment(i))
 end do
end subroutine
subroutine age61_numeric_checkpoint(unit,restoring)
 use iso_fortran_env,only:int64
 use ieee_arithmetic,only:ieee_is_finite
 use MOD_grid,only:numnod,dz
 integer,intent(in)::unit
 logical,intent(in)::restoring
 integer::header(4),mirror(4),ios
 character(8)::tag
 real(8)::loaded(numnod+24),shadow(numnod+24),bounds(numnod+24)
 if(.not.allocated(age_roundoff61))error stop 'Missing AGE61 numerical cache'
 if(size(age_roundoff61)/=numnod)error stop 'Foreign AGE61 numerical cache size'
 if(restoring)then
  read(unit,iostat=ios)tag,header,mirror
  if(ios/=0)error stop 'Incomplete AGE61 numerical cache header'
  if(tag/='S5ARC061'.or.any(header/=[1,numnod,8,16]).or.any(mirror/=header)) &
   error stop 'Foreign AGE61 numerical cache header'
  read(unit,iostat=ios)loaded
  if(ios/=0)error stop 'Incomplete AGE61 numerical cache'
  read(unit,iostat=ios)shadow
  if(ios/=0)error stop 'Incomplete AGE61 numerical cache shadow'
  if(any(transfer(loaded,[0_int64],size(loaded))/=transfer(shadow,[0_int64],size(shadow)))) &
   error stop 'Foreign AGE61 numerical cache copies'
 else
  loaded=[age_roundoff61,age_cumulative_roundoff61,age_export_roundoff61]
 end if
 bounds=256d0*epsilon(1d0)*[max(1d0,abs(Agemsy*dz(1:numnod))), &
  max(1d0,abs(age_cumulative)),max(1d0,abs(age_export_water)),max(1d0,abs(age_export_amount))]
 if(.not.all(ieee_is_finite(loaded)).or.any(abs(loaded)>bounds))error stop 'Invalid AGE61 numerical cache'
 if(restoring)then
  age_roundoff61=loaded(1:numnod)
  age_cumulative_roundoff61=loaded(numnod+1:numnod+8)
  age_export_roundoff61=loaded(numnod+9:numnod+24)
 else
  write(unit)'S5ARC061',[1,numnod,8,16],[1,numnod,8,16]
  write(unit)loaded
  write(unit)loaded
 end if
end subroutine
'''


def changes():
 declaration='      real(8),save::age_pond_stock=0d0,age_cumulative(8)=0d0\n'
 local='      logical::age_first_microstep,age_reset_now,age_interval_reset_now\n'
 initial='         age_cumulative=0d0\n'
 call='            call advance_b111_age_tracer_substep(age_before,age_forcing,age_candidate,age_receipt)\n'
 density='            Agemsy=age_candidate%age_amount/dz(1:numnod)\n'
 result=[(declaration,declaration+'      real(8),allocatable,save::age_roundoff61(:)\n      real(8),save::age_cumulative_roundoff61(8)=0d0,age_export_roundoff61(16)=0d0\n'),
  (local,local+'      real(8)::age61_candidate_roundoff(numnod)\n'),
  (initial,initial+'         if(allocated(age_roundoff61))deallocate(age_roundoff61)\n         allocate(age_roundoff61(numnod));age_roundoff61=0d0;age_cumulative_roundoff61=0d0\n'),
  (call,call.replace('age_receipt)','age_receipt,age_roundoff61,age61_candidate_roundoff)')),
  (density,density+'            age_roundoff61=age61_candidate_roundoff+(Agemsy*dz(1:numnod)-age_candidate%age_amount)\n')]
 for spaces in (9,12):
  before='\n'+' '*spaces+'age_export_water=0d0;age_export_amount=0d0\n'
  result.append((before,before+' '*spaces+'age_export_roundoff61=0d0\n'))
 cumulative={2:'age_surface_receipt%age_production_cm_day',3:'age_surface_receipt%external_age_input_cm_day',7:'age_surface_receipt%runoff_age_export_cm_day',1:'age_receipt%production_amount_cm_day',4:'age_receipt%drain_export_cm_day-age_receipt%drain_input_cm_day',5:'age_receipt%bottom_input_cm_day-age_receipt%bottom_export_cm_day',6:'age_receipt%root_export_cm_day',8:'age_receipt%pond_to_soil_cm_day'}
 for index,expression in cumulative.items():
  lhs='age_cumulative('+str(index)+')';carry='age_cumulative_roundoff61('+str(index)+')'
  before=lhs+'='+lhs+'+'+expression
  terms=expression.split('-')
  after='call age61_add('+lhs+','+carry+','+terms[0]+')'
  if len(terms)==2:after+='\n            call age61_add('+lhs+','+carry+',-'+terms[1]+')'
  result.append((before,after))
 exports=[('age_export_water(3)','age_export_roundoff61(3)','runots'),('age_export_amount(3)','age_export_roundoff61(11)','age_surface_receipt%runoff_age_export_cm_day'),('age_export_water(1:2)','age_export_roundoff61(1:2)','age_export%water_cm(1:2)'),('age_export_amount(1:2)','age_export_roundoff61(9:10)','age_export%age_amount_cm_day(1:2)'),('age_export_water(4:3+nrlevs)','age_export_roundoff61(4:3+nrlevs)','age_export%water_cm(3:)'),('age_export_amount(4:3+nrlevs)','age_export_roundoff61(12:11+nrlevs)','age_export%age_amount_cm_day(3:)')]
 for lhs,carry,expression in exports:
  routine='age61_add_vector' if ':' in lhs else 'age61_add'
  result.append((lhs+'='+lhs+'+'+expression,'call '+routine+'('+lhs+','+carry+','+expression+')'))
 end='end subroutine hybrid_age_checkpoint\n'
 result.extend([(end,'   call age61_numeric_checkpoint(unit,restoring)\n'+end),('end submodule MOD_calc_AgeTracer',helpers()+'\nend submodule MOD_calc_AgeTracer')])
 return result


def source(text):
 text=text.replace('\r\n','\n')
 parent_sha(text)
 for before,after in changes():
  if text.count(before)!=1 or after in text:raise ValueError('Foreign AGE61 numerical adapter preimage '+before[:80])
  text=text.replace(before,after,1)
 return text


def parent(text):
 text=text.replace('\r\n','\n');actual=text
 for before,after in reversed(changes()):
  if text.count(after)!=1:raise ValueError('Foreign complete AGE61 numerical adapter')
  text=text.replace(after,before,1)
 parent_sha(text)
 if source(text)!=actual:raise ValueError('Changed AGE61 beyond numerical cache contract')
 return text


def metadata(project):
 if not enabled(project):return None
 from mean7_boundary64 import project_selection as boundary64_selection
 from mean7_thermal_boundary65 import project_selection as thermal65_selection
 thermal65=thermal65_selection(project)
 selected=thermal65 if thermal65 is not None else boundary64_selection(project)
 actual_parent=GROUNDWATER_PARENT if selected is not None and selected['bottom']==1 else PARENT
 return dict(policy='original-explicit-mean7-AGE-compensated-additions61-v1',backend_sha256=H(Path(__file__).read_bytes()),provider_transform_sha256=H(Path(provider.__file__).read_bytes()),whole_original_provider_LF_sha256=provider.PARENT,whole_original_AGE_parent_LF_sha256=actual_parent,physical_state_owner='existing Agemsy',numerical_cache_fields=project.nodes+24,native_cache_tag=TAG.decode(),native_cache_bytes=40+16*(project.nodes+24),physical_equations_changed=False,acceptance_limits_changed=False)


def apply_build(output,project,patched):
 if not enabled(project):return patched
 output=Path(output)
 for name,render in [('mod_b111_age_tracer_substep',provider.source),('solute',source)]:
  if name not in patched:raise ValueError('Missing actual AGE61 numerical owner '+name)
  path=output/(name+'.f90');path.write_text(render(path.read_text(encoding='cp1252')),encoding='cp1252')
 return patched


def validate_sources(bundle,project):
 if not enabled(project):return
 provider.parent((Path(bundle)/'mod_b111_age_tracer_substep.f90').read_text(encoding='cp1252'))
 parent((Path(bundle)/'solute.f90').read_text(encoding='cp1252'))


def validate_candidate(raw,receipt,project):
 if not enabled(project):return
 from mean7_constituents61_native import FOOTER
 n=project.nodes;size=40+16*(n+24);at=len(raw)-FOOTER.size-size
 if at<8:raise ValueError('Missing AGE61 numerical cache')
 tag,*headers=struct.unpack_from('<8s8i',raw,at)
 if tag!=TAG or headers!=[1,n,8,16]*2:raise ValueError('Foreign AGE61 numerical cache header')
 first=raw[at+40:at+40+8*(n+24)];second=raw[at+40+8*(n+24):at+size]
 if first!=second:raise ValueError('Foreign AGE61 numerical cache copies')
 values=struct.unpack('<'+str(n+24)+'d',first)
 state=receipt.get('age_state_cm_day');effluent=receipt.get('age_effluent')
 if state is None or effluent is None:raise ValueError('Missing actual AGE61 cache receipt')
 limit=256*2**-52*max(1.,*map(abs,state),*map(abs,effluent[:16]))
 if any(not math.isfinite(v) or abs(v)>limit for v in values):raise ValueError('Invalid AGE61 numerical cache')
