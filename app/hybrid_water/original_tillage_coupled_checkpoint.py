"""Atomic coupled tillage snapshot; calendar/forcing/output remain caller-owned.

The caller supplies a digest of its complete input, calendar and forcing context.
Only the selected private phase and the complete active density/hydraulic/water
slice are owned here. No event is executed and SWTILL input is not activated.
The physical water reference and both private native codecs stay literal.
"""
import original_tillage_water_reference as water
import original_tillage_initial_checkpoint as initial
import original_tillage_checkpoint as post

TYPE='hybrid_tillage_coupled_state'
FIELDS={
 'grid_layer':('integer','NumNod','layer(1:NumNod)'),
 'grid_bottom':('integer','NumLay','botcom(1:NumLay)'),
 'grid_dz':('real(8)','NumNod','dz(1:NumNod)'),
 'grid_disnod':('real(8)','NumNod','disnod(1:NumNod)'),
 'grid_zbot':('real(8)','NumNod','zbotcp(1:NumNod)'),
 'density':('real(8)','NumLay','BDENS(1:NumLay)'),
 'parameters':('real(8)','size(ParamVG,1),NumLay','ParamVG(:,1:NumLay)'),
 'hydraulics':('real(8)','size(CofGen,1),NumNod','CofGen(:,1:NumNod)'),
 'water':('real(8)','NumNod','theta(1:NumNod)'),
 'pressure':('real(8)','NumNod','h(1:NumNod)'),
 'residual':('real(8)','NumNod','thetar(1:NumNod)'),
 'saturated':('real(8)','NumNod','thetas(1:NumNod)'),
 'layer_saturated':('real(8)','NumLay','thetsl(1:NumLay)'),
 'layer_conductivity':('real(8)','NumLay','ksatfit(1:NumLay)'),
}


def declarations():
 lines=['   type, public :: '+TYPE,
 '      integer :: schema=1, phase=0, layers=0, nodes=0, coefficients=0',
 "      character(len=64) :: binding=' '",
 '      real(8) :: surface_water=0d0',
 '      type('+initial.TYPE+') :: before_event',
 '      type('+post.TYPE+') :: after_event']
 for name,(kind,size,_) in FIELDS.items():
  rank='(:,:)' if ',' in size else '(:)'
  lines.append('      '+kind+', allocatable :: '+name+rank)
 lines += ['   end type '+TYPE,
 '   public :: hybrid_tillage_capture_coupled, hybrid_tillage_restore_coupled',
 '   public :: hybrid_tillage_write_coupled, hybrid_tillage_read_coupled','']
 return '\n'.join(lines)


def routines():
 lines=['   logical function hybrid_tillage_coupled_valid(s, binding) result(ok)',
 '      use, intrinsic :: ieee_arithmetic, only: ieee_is_finite',
 '      type('+TYPE+'), intent(in) :: s',
 '      character(len=64), intent(in) :: binding',
 '      integer :: j',
 '      ok=.false.',
 '      if(swtill/=1.or.s%schema/=1) return',
 '      if(s%binding/=binding) return',
 '      do j=1,64',
 "         if(index('0123456789abcdef',binding(j:j))==0) return",
 '      end do',
 '      if(s%layers/=NumLay.or.s%nodes/=NumNod.or.s%coefficients/=size(CofGen,1)) return',
 '      if(NumLay<1.or.NumNod<1.or.size(ParamVG,1)/=size(CofGen,1)) return',
 '      if(.not.ieee_is_finite(s%surface_water)) return',
 '      if(s%surface_water<0d0) return']
 for name,(kind,size,_) in FIELDS.items():
  lines.append('      if(.not.allocated(s%'+name+')) return')
  if ',' in size:
   a,b=size.split(',',1) if not size.startswith('size(') else (size[:size.index('),')+1],size[size.index('),')+2:])
   lines.append('      if(size(s%'+name+',1)/='+a+'.or.size(s%'+name+',2)/='+b+') return')
  else:lines.append('      if(size(s%'+name+')/='+size+') return')
  if kind=='real(8)':lines.append('      if(.not.all(ieee_is_finite(s%'+name+'))) return')
 for name,(_,_,actual) in FIELDS.items():
  if name.startswith('grid_'):lines.append('      if(any(s%'+name+'/='+actual+')) return')
 lines += ['      if(any(s%grid_dz<=0d0).or.any(s%density<=0d0)) return',
 '      select case(s%phase)',
 '      case(1)',
 '         if(.not.hybrid_tillage_initial_valid(s%before_event)) return']
 for phase,other,model,arrays in [('before_event','after_event','initial',initial.MATCH_ARRAYS),('after_event','before_event','post',post.MATCH_ARRAYS)]:
  if model=='post':lines += ['      case(2)','         if(.not.hybrid_tillage_valid(s%after_event)) return']
  lines.append('         if(s%'+phase+'%i_n_model/=3) then')
  for name in arrays:lines.append('            if(allocated(s%'+phase+'%'+name+')) return')
  lines.append('         end if')
  lines.append('         if(s%'+other+'%schema/=1) return')
  for name in post.INTEGERS+('Max_Z_tillage',):lines.append('         if(s%'+other+'%'+name+'/=0) return')
  for name in {**post.INTEGER_ARRAYS,**post.REAL_ARRAYS,**post.MATCH_ARRAYS}:
   if other=='before_event' and name in initial.UNDEFINED:continue
   lines.append('         if(allocated(s%'+other+'%'+name+')) return')
 lines += ['      case default','         return','      end select','      ok=.true.',
 '   end function hybrid_tillage_coupled_valid','',
 '   subroutine hybrid_tillage_capture_coupled(binding,s,ok)',
 '      use variables, only: thetar,thetas,thetsl,ksatfit',
 '      character(len=64),intent(in)::binding',
 '      type('+TYPE+'),intent(out)::s',
 '      logical,intent(out)::ok',
 '      ok=.false.',
 '      if(swtill/=1.or.NumLay<1.or.NumNod<1) return',
 '      s%binding=binding; s%layers=NumLay; s%nodes=NumNod; s%coefficients=size(CofGen,1)',
 '      if(iTill==1) then',
 '         s%phase=1',
 '         call hybrid_tillage_capture_initial(s%before_event,ok)',
 '      else',
 '         s%phase=2',
 '         call hybrid_tillage_capture_post_event(s%after_event,ok)',
 '      end if','      if(.not.ok) return','      ok=.false.',
 '      s%surface_water=pond']
 for name,(_,_,actual) in FIELDS.items():lines.append('      s%'+name+'='+actual)
 lines += ['      ok=hybrid_tillage_coupled_valid(s,binding)',
 '   end subroutine hybrid_tillage_capture_coupled','',
 '   subroutine hybrid_tillage_restore_coupled(s,binding,ok)',
 '      use variables, only: thetar,thetas,thetsl,ksatfit',
 '      type('+TYPE+'),intent(in)::s',
 '      character(len=64),intent(in)::binding',
 '      logical,intent(out)::ok',
 '      type('+TYPE+')::staged',
 '      ok=.false.',
 '      if(.not.hybrid_tillage_coupled_valid(s,binding)) return',
 '      staged=s ! Deep allocation finishes before any module mutation.',
 '      if(staged%phase==1) then',
 '         call hybrid_tillage_restore_initial(staged%before_event,ok)',
 '      else',
 '         call hybrid_tillage_restore_post_event(staged%after_event,ok)',
 '      end if',
 '      if(.not.ok) return',
 '      ! No allocation or fallible validation remains after private restore.',
 '      pond=staged%surface_water']
 for name,(_,_,actual) in FIELDS.items():
  if not name.startswith('grid_'):lines.append('      '+actual+'=staged%'+name)
 lines += ['      ok=.true.','   end subroutine hybrid_tillage_restore_coupled','',
 '   subroutine hybrid_tillage_pack_private(s,blob,ok)',
 '      use, intrinsic :: iso_fortran_env, only: int8,int64',
 '      type('+TYPE+'),intent(in)::s',
 '      integer(int8),allocatable,intent(out)::blob(:)',
 '      logical,intent(out)::ok',
 '      integer::unit,io','      integer(int64)::length',
 '      ok=.false.',
 "      open(newunit=unit,status='scratch',access='stream',form='unformatted',iostat=io)",
 '      if(io/=0) return',
 '      if(s%phase==1) then',
 '         call hybrid_tillage_write_initial(unit,s%binding,s%before_event,ok)',
 '      else',
 '         call hybrid_tillage_write_post_event(unit,s%binding,s%after_event,ok)',
 '      end if',
 '      if(.not.ok) then','         close(unit)','         return','      end if',
 '      ok=.false.; inquire(unit=unit,size=length)',
 '      if(length<136.or.length>67108864) then','         close(unit)','         return','      end if',
 '      allocate(blob(length),stat=io)',
 '      if(io/=0) then','         close(unit)','         return','      end if',
 '      rewind(unit,iostat=io)',
 '      if(io==0) read(unit,iostat=io) blob',
 '      close(unit)','      ok=io==0',
 '   end subroutine hybrid_tillage_pack_private','',
 '   subroutine hybrid_tillage_crc64_update(crc,bytes)',
 '      use, intrinsic :: iso_fortran_env, only: int8,int64',
 '      integer(int64),intent(inout)::crc',
 '      integer(int8),intent(in)::bytes(:)',
 '      integer(int64)::hi,lo,byte',
 '      integer::i,j','      logical::carry',
 '      ! Two nonnegative32bit halves keep every arithmetic value below2**33.',
 '      ! This is the same CRC64-ECMA; no floating-point arithmetic is used.',
 '      hi=ibits(crc,32,32); lo=ibits(crc,0,32)',
 '      do i=1,size(bytes)',
 '         byte=iand(int(bytes(i),int64),255_int64)',
 '         hi=ieor(hi,byte*16777216_int64)',
 '         do j=1,8',
 '            carry=hi>=2147483648_int64',
 '            hi=modulo(hi*2_int64+lo/2147483648_int64,4294967296_int64)',
 '            lo=modulo(lo*2_int64,4294967296_int64)',
 '            if(carry) then',
 "               hi=ieor(hi,int(z'42F0E1EB',int64))",
 "               lo=ieor(lo,int(z'A9EA3693',int64))",
 '            end if',
 '         end do',
 '      end do',
 '      crc=0_int64',
 '      call mvbits(hi,0,32,crc,32)',
 '      call mvbits(lo,0,32,crc,0)',
 '   end subroutine hybrid_tillage_crc64_update','',
 '   function hybrid_tillage_coupled_crc(s,blob) result(crc)',
 '      use, intrinsic :: iso_fortran_env, only: int8,int64',
 '      type('+TYPE+'),intent(in)::s',
 '      integer(int8),intent(in)::blob(:)',
 '      integer(int64)::crc',
 '      crc=0_int64',
 '      call hybrid_tillage_crc64_update(crc,transfer([s%schema,s%phase,s%layers,s%nodes,s%coefficients],[0_int8]))',
 '      call hybrid_tillage_crc64_update(crc,transfer(s%surface_water,[0_int8]))']
 for name in FIELDS:lines.append('      call hybrid_tillage_crc64_update(crc,transfer(s%'+name+',[0_int8]))')
 lines += ['      call hybrid_tillage_crc64_update(crc,transfer(size(blob,kind=int64),[0_int8]))',
 '      call hybrid_tillage_crc64_update(crc,blob)',
 '   end function hybrid_tillage_coupled_crc','',
 '   subroutine hybrid_tillage_write_coupled(unit,binding,s,ok)',
 '      use, intrinsic :: iso_fortran_env, only: int8,int64',
 '      integer,intent(in)::unit','      character(len=64),intent(in)::binding',
 '      type('+TYPE+'),intent(in)::s','      logical,intent(out)::ok',
 '      integer(int8),allocatable::blob(:)','      integer::io',
 '      integer(int64)::checksum',
 '      ok=.false.',
 '      if(.not.hybrid_tillage_coupled_valid(s,binding)) return',
 '      call hybrid_tillage_pack_private(s,blob,ok)','      if(.not.ok) return','      ok=.false.',
 '      ! Finish all checksum evaluation before entering any external WRITE.',
 '      checksum=hybrid_tillage_coupled_crc(s,blob)',
 "      write(unit,iostat=io) 'S5TCJ001','"+water.REFERENCE_SHA+"',binding",
 '      if(io/=0) return',
 '      write(unit,iostat=io) s%schema,s%phase,s%layers,s%nodes,s%coefficients',
 '      if(io/=0) return',
 '      write(unit,iostat=io) s%surface_water','      if(io/=0) return']
 for name in FIELDS:lines += ['      write(unit,iostat=io) s%'+name,'      if(io/=0) return']
 lines += ['      write(unit,iostat=io) size(blob,kind=int64),blob',
 '      if(io/=0) return',
 '      write(unit,iostat=io) checksum',
 '      ok=io==0',
 '   end subroutine hybrid_tillage_write_coupled','',
 '   subroutine hybrid_tillage_read_coupled(unit,binding,s,ok)',
 '      use, intrinsic :: iso_fortran_env, only: int8,int64,iostat_end',
 '      integer,intent(in)::unit','      character(len=64),intent(in)::binding',
 '      type('+TYPE+'),intent(out)::s','      logical,intent(out)::ok',
 '      type('+TYPE+')::staged','      integer(int8),allocatable::blob(:)',
 '      integer(int8)::trailer','      integer(int64)::length,observed_crc',
 '      integer::io,scratch','      character(len=8)::magic',
 '      character(len=64)::source_id,observed_binding','      ok=.false.',
 '      if(swtill/=1.or.NumLay<1.or.NumNod<1) return',
 '      read(unit,iostat=io) magic,source_id,observed_binding','      if(io/=0) return',
 "      if(magic/='S5TCJ001'.or.source_id/='"+water.REFERENCE_SHA+"'.or.observed_binding/=binding) return",
 '      staged%binding=observed_binding',
 '      read(unit,iostat=io) staged%schema,staged%phase,staged%layers,staged%nodes,staged%coefficients',
 '      if(io/=0) return',
 '      if(staged%schema/=1.or.(staged%phase/=1.and.staged%phase/=2)) return',
 '      if(staged%layers/=NumLay.or.staged%nodes/=NumNod.or.staged%coefficients/=size(CofGen,1)) return',
 '      read(unit,iostat=io) staged%surface_water','      if(io/=0) return']
 for name,(_,size,_) in FIELDS.items():
  lines += ['      allocate(staged%'+name+'('+size+'),stat=io)','      if(io/=0) return',
            '      read(unit,iostat=io) staged%'+name,'      if(io/=0) return']
 lines += ['      read(unit,iostat=io) length','      if(io/=0) return',
 '      if(length<136.or.length>67108864) return',
 '      allocate(blob(length),stat=io)','      if(io/=0) return',
 '      read(unit,iostat=io) blob','      if(io/=0) return',
 '      read(unit,iostat=io) observed_crc','      if(io/=0) return',
 '      if(observed_crc/=hybrid_tillage_coupled_crc(staged,blob)) return',
 '      read(unit,iostat=io) trailer','      if(io/=iostat_end) return',
 "      open(newunit=scratch,status='scratch',access='stream',form='unformatted',iostat=io)",
 '      if(io/=0) return','      write(scratch,iostat=io) blob',
 '      if(io==0) rewind(scratch,iostat=io)',
 '      if(io/=0) then','         close(scratch)','         return','      end if',
 '      if(staged%phase==1) then',
 '         call hybrid_tillage_read_initial(scratch,binding,staged%before_event,ok)',
 '      else',
 '         call hybrid_tillage_read_post_event(scratch,binding,staged%after_event,ok)',
 '      end if','      close(scratch)','      if(.not.ok) return',
 '      ok=hybrid_tillage_coupled_valid(staged,binding)',
 '      if(ok) s=staged',
 '   end subroutine hybrid_tillage_read_coupled','']
 # Validation reads host dimensions/topology, not changing hydraulic state.
 text='\n'.join(lines)
 old='   logical function hybrid_tillage_coupled_valid(s, binding) result(ok)\n'
 text=text.replace(old,old+'      use variables, only: thetar,thetas,thetsl,ksatfit\n',1)
 return text


def source(original):
 base=water.source(original)
 declaration=b'   public :: DoTillage\r\n';contains=b'   contains\r\n'
 decl=(declarations().replace('\n','\r\n')+'\r\n').encode('cp1252')
 body=(routines().replace('\n','\r\n')+'\r\n').encode('cp1252')
 assert base.count(declaration)==base.count(contains)==1
 # The existing private state types must be defined before the composite type.
 result=base.replace(contains,decl+contains+body,1)
 assert result.replace(decl+contains+body,contains,1)==base
 return result

# NEVER MERGE coupled tillage source ownership negative
