"""Exact reversible observation variant of the archived numeric B1 workspace."""
import difflib,hashlib,io,json,re,subprocess,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
ARCHIVE_SHA='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
MEMBER_SHA='92c39d296f41a60cfe3b66f8d1886ea938a53b4e0ea49e7ae1a23dd9680bd338'
WORK=['tmpold','thoma','thomb','thomc','thomf','thomx','theave','heacnd']
def original():
 raw=subprocess.check_output(['git','cat-file','blob','HEAD:reference/swap-4.3.1/source-archives/SWAP.ZIP'],cwd=R);assert H(raw)==ARCHIVE_SHA
 b=zipfile.ZipFile(io.BytesIO(raw)).read('SWAP/temperature.f90');assert H(b)==MEMBER_SHA;return b

def procedures():
 # Opaque object representations use memcpy; no floating operation reads
 # undefined scratch tails. Header and checksum are initialized integer data.
 srcparts=','.join("int(z'"+MEMBER_SHA[i:i+16]+"',c_int64_t)" for i in range(0,64,16))
 text='''
 function b1_private105_header() result(h)
  use mod_grid,only:numnod
  integer(c_int64_t)::h(13),nt,na
  nt=-1;na=-1
  if(allocated(tsoiltb))nt=size(tsoiltb,kind=c_int64_t)
  if(allocated(fAir))na=size(fAir,kind=c_int64_t)
  h=[int(z'4231505249563135',c_int64_t),b1_generation105,int(macp,c_int64_t),int(numnod,c_int64_t), &
     nt,na,SOURCE_PARTS,int(c_sizeof(tmpold(1)),c_int64_t),int(c_sizeof(h(1)),c_int64_t),0_c_int64_t]
 end function
 function b1_private105_checksum(b) result(v)
  integer(c_int8_t),intent(in)::b(:)
  integer(c_int64_t)::v
  integer::i
  v=int(z'105B105B105B105B',c_int64_t)
  do i=105,size(b)
   v=ieor(ishftc(v,1),iand(int(b(i),c_int64_t),255_c_int64_t))
  enddo
 end function
 subroutine b1_private105_read(p,n,b,pos)
  type(c_ptr),value::p
  integer(c_size_t),value::n
  integer(c_int8_t),target,intent(inout)::b(:)
  integer,intent(inout)::pos
  type(c_ptr)::ignored
  ignored=b1_memcpy105(c_loc(b(pos)),p,n);pos=pos+int(n)
 end subroutine
 subroutine b1_private105_write(p,n,b,pos)
  type(c_ptr),value::p
  integer(c_size_t),value::n
  integer(c_int8_t),target,intent(in)::b(:)
  integer,intent(inout)::pos
  type(c_ptr)::ignored
  ignored=b1_memcpy105(p,c_loc(b(pos)),n);pos=pos+int(n)
 end subroutine
 subroutine get_b1_private105(b,status)
  use mod_swap_base,only:swcalt
  use mod_grid,only:numnod
  integer(c_int8_t),allocatable,target,intent(out)::b(:)
  integer,intent(out)::status
  integer(c_int64_t)::h(13)
  integer::total,pos
  status=1
  if(swcalt/=2.or.numnod<1.or.numnod>macp.or.b1_generation105<1)return
  if(.not.allocated(fAir))return
  if(size(fAir)/=numnod)return
  h=b1_private105_header()
  if(h(11)/=8.or.h(12)/=8)return
  total=104+8*(8*macp+2+int(max(h(5),0_c_int64_t)+max(h(6),0_c_int64_t)))
  allocate(b(total));b(:104)=transfer(h,[0_c_int8_t],104);pos=105
GET_FIELDS
  if(pos/=total+1)error stop 'private105 capture length'
  h(13)=b1_private105_checksum(b);b(:104)=transfer(h,[0_c_int8_t],104);status=0
 end subroutine
 subroutine put_b1_private105(b,status)
  use mod_swap_base,only:swcalt
  use mod_grid,only:numnod
  integer(c_int8_t),target,intent(in)::b(:)
  integer,intent(out)::status
  integer(c_int64_t)::h(13),now(13)
  integer::total,pos
  status=1
  if(swcalt/=2.or.numnod<1.or.numnod>macp.or.b1_generation105<1)return
  if(.not.allocated(fAir))return
  if(size(fAir)/=numnod)return
  if(size(b)<104)return
  h=transfer(b(:104),[0_c_int64_t],13);now=b1_private105_header()
  status=2
  if(any(h(:12)/=now(:12)))return
  total=104+8*(8*macp+2+int(max(h(5),0_c_int64_t)+max(h(6),0_c_int64_t)))
  if(size(b)/=total)return
  status=3
  if(b1_private105_checksum(b)/=h(13))return
  pos=105
PUT_FIELDS
  if(pos/=total+1)error stop 'private105 restore length'
  status=0
 end subroutine
'''.replace('SOURCE_PARTS',srcparts)
 def fields(mode):
  rows=[]
  for name in WORK:rows.append('  call b1_private105_'+mode+'(c_loc('+name+'(1)),int(8*macp,c_size_t),b,pos)')
  for name in ['GAir','GAirdry']:rows.append('  call b1_private105_'+mode+'(c_loc('+name+'),8_c_size_t,b,pos)')
  for name in ['tsoiltb','fAir']:
   rows+=['  if(allocated('+name+'))then','   if(size('+name+')>0)call b1_private105_'+mode+'(c_loc('+name+'(1)),int(8*size('+name+'),c_size_t),b,pos)','  endif']
  return '\n'.join(rows)
 return text.replace('GET_FIELDS',fields('read')).replace('PUT_FIELDS',fields('write'))

def render(body=None):
 raw=original() if body is None else body;source=raw.replace(b'\r\n',b'\n').decode('cp1252')
 assert source==original().replace(b'\r\n',b'\n').decode('cp1252'),'Unknown original B1 source'
 lines=source.splitlines(keepends=True);removed=[];declarations=[]
 for name in ['tsoiltb','tmpold','thoma','theave','fAir']:
  found=[i for i,line in enumerate(lines) if '::' in line and re.match(r'\s*'+name+r'\b',line.split('::',1)[1],re.I) and re.search(r'\bsave\b',line,re.I)]
  assert len(found)==1,(name,found);i=found[0];old=lines[i];removed.append(old);declarations.append(old.replace('::',', target ::',1));lines[i]=''
 s=''.join(lines);needle='   real(8) GAir,GAirdry';assert s.count(needle)==1;s=s.replace(needle,'   real(8),target :: GAir,GAirdry')
 imports='   use iso_c_binding,only:c_ptr,c_loc,c_size_t,c_sizeof,c_int8_t,c_int64_t\n'
 at=s.index('   implicit none');s=s[:at]+imports+s[at:]
 declarations=''.join(declarations)+'''   integer(c_int64_t),save,private :: b1_generation105=0
   private :: tmpold,thoma,thomb,thomc,thomf,thomx,theave,heacnd,tsoiltb,fAir
   private :: c_ptr,c_loc,c_size_t,c_sizeof,c_int8_t,c_int64_t,b1_memcpy105
   private :: b1_private105_header,b1_private105_checksum,b1_private105_read,b1_private105_write
   public :: get_b1_private105,put_b1_private105
   interface
    function b1_memcpy105(destination,source,n) bind(C,name='memcpy') result(p)
     import c_ptr,c_size_t
     type(c_ptr),value::destination,source
     integer(c_size_t),value::n
     type(c_ptr)::p
    end function
   end interface
'''
 at=s.index('\n',s.index('   implicit none'))+1;s=s[:at]+declarations+s[at:]
 # The first CONTAINS is the module boundary; the original inner DeVries
 # procedure stays in place and resolves its same SAVE fAir through the host.
 matches=list(re.finditer(r'(?im)^\s*contains\s*$',s));assert len(matches)>=2;at=matches[0].end();s=s[:at]+'\n'+procedures()+s[at:]
 start=s.lower().index('   subroutine temperature_numeric(task)');end=s.lower().index('end subroutine temperature_numeric',start);part=s[start:end]
 m=list(re.finditer(r'(?im)^([ \t]*)select\s+case\s*\(\s*task\s*\)',part));assert len(m)==1
 at=start+m[0].start();s=s[:at]+'      if(task==1.or.task==11)b1_generation105=b1_generation105+1_c_int64_t\n'+s[at:]
 old=source.splitlines(keepends=True);new=s.splitlines(keepends=True);edits=[]
 for tag,i,j,k,l in difflib.SequenceMatcher(a=old,b=new,autojunk=False).get_opcodes():
  if tag!='equal':edits.append(dict(old_start=i,old_end=j,new_start=k,new_end=l,old=''.join(old[i:j]),new=''.join(new[k:l])))
 restored=list(new)
 for e in reversed(edits):assert ''.join(restored[e['new_start']:e['new_end']])==e['new'];restored[e['new_start']:e['new_end']]=e['old'].splitlines(keepends=True)
 assert ''.join(restored)==source
 return s.encode('cp1252'),dict(original_archive_sha256=ARCHIVE_SHA,original_member_sha256=MEMBER_SHA,original_LF_sha256=H(source.encode('cp1252')),observed_source_sha256=H(s.encode('cp1252')),moved_exact_SAVE_declarations=removed,numeric_work_arrays=WORK,additional_persistent_allocatables=['tsoiltb','fAir'],module_persistent_observations=['GAir','GAirdry'],private_generation_changes_only_at_numeric_initialization=True,raw_copy_has_no_floating_operations=True,complete_source_inverse=edits,physical_equations_or_parameters_changed=False,original_default_provider_modified=False)
