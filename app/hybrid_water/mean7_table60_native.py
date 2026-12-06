"""Compact immutable original mean7 input custody; no physical-law replacement."""
from pathlib import Path
import hashlib,json,math,re,struct
from mean7_table60 import describe,POLICY
MAGIC=b'S5WMT060';TAG=b'S5KAV060'
FOOTER=struct.Struct('<8s12i64s64s64s64sddi')
ORIGINAL='8fbde60630f9af3c49daaf0c07d1ff3c763c730e107e515d3c00ae5f70980a91'
BASE_MACRO='29999b8f14a422a457dac38f8f5189926b4474ef75547bdd9781bb3da696ee07'
H=lambda b:hashlib.sha256(b).hexdigest()


def selection(project):
 if not project.input_directory or project.macro:return None
 q=describe(project.input_directory,original_output=project.original_output)
 if q is None:return None
 from mean7_irrigation70_water_polish import compatible_policy
 if (project.solute or project.age or project.time_step_policy!='original-adaptive-day-seed-v1'
     or project.soil_table_policy!='original-tspack-v1' or not compatible_policy(project)):
  raise ValueError('Foreign mean7 first native/numerical composition')
 return q


def enabled(project):return selection(project) is not None


def domain(project):
 q=selection(project)
 if q is None:raise ValueError('Absent original mean7 native domain')
 t=q['table'];return [1,project.nodes,t.layers,t.numh,t.log81,7]


def binding(project):
 return H(json.dumps(dict(inputs=list(project.input_inventory),soil=project.soil_table_policy,time=project.time_step_policy,water=project.water_polish_policy,nodes=project.nodes,policy=POLICY),sort_keys=True,separators=(',',':')).encode())


def metadata(project):
 q=selection(project)
 if q is None:return None
 result=dict(policy=POLICY,native_codec=MAGIC.decode(),input_tag=TAG.decode(),header=domain(project),input_sha256=q['table'].sha256,input_binding=binding(project),input_filename=q['filename'],source_sha256=H(Path(__file__).read_bytes()),decoder_sha256=H(Path(__file__).with_name('mean7_table60.py').read_bytes()),original_module_sha256=ORIGINAL,parameter_owner=q['parameter_owner'],dynamic_state_owner=q['dynamic_state_owner'],native_footer_bytes=FOOTER.size,immutable_matrix_in_persistent_frame=False)
 from mean7_irrigation70 import metadata as irrigation_metadata
 irrigation=irrigation_metadata(project)
 if irrigation is not None:result['fixed_irrigation_composition70']=irrigation
 return result


def module_source(original,project):
 assert H(original)==ORIGINAL
 q=selection(project);expected=domain(project);table=q['table'].sha256;context=binding(project)
 text=original.decode('cp1252').replace('\r\n','\n')
 public='public :: sub_Kavg_Szym '
 declarations='\npublic :: mean7_capture_inputs,mean7_checkpoint,mean7_input_witness\ninteger(kind=8),allocatable,save :: mean7_input_bits(:)\n'
 assert text.count(public)==1
 text=text.replace(public,public+declarations,1)
 routines=f'''
subroutine mean7_capture_inputs()
use iso_fortran_env,only:int64
use ieee_arithmetic,only:ieee_is_finite
use MOD_grid,only:numlay
use MOD_swap_base,only:swmacro,swsolu,swtill
use variables,only:swkmean,swkimpl
implicit none
integer::words
integer(int64),allocatable::bits(:)
if(swmacro/=0.or.swsolu/=0.or.swtill/=0.or.swkmean/=7.or.swkimpl/=0) &
 error stop 'Foreign original mean7 runtime composition'
if(numnod/={project.nodes}.or.numlay/={q['table'].layers}.or.numh/={q['table'].numh}.or.iLogh81/={q['table'].log81}) &
 error stop 'Foreign original mean7 native lookup dimensions'
if(.not.allocated(hvalues).or..not.allocated(K_Szym))error stop 'Uninitialized original mean7 lookup'
if(size(hvalues)/=numh.or.any(shape(K_Szym)/=[numnod+1,numh,numh])) &
 error stop 'Foreign original mean7 lookup allocation'
if(.not.all(ieee_is_finite(hvalues)).or..not.all(ieee_is_finite(K_Szym))) &
 error stop 'Nonfinite original mean7 parameter'
if(any(K_Szym<0d0))error stop 'Negative original mean7 conductivity parameter'
words=numh+(numnod+1)*numh*numh
allocate(bits(words))
bits(1:numh)=transfer(hvalues,bits,numh)
bits(numh+1:)=transfer(K_Szym,bits,(numnod+1)*numh*numh)
if(allocated(mean7_input_bits))then
 if(size(mean7_input_bits)/=words)error stop 'Changed original mean7 parameter shape'
 if(any(mean7_input_bits/=bits))error stop 'Changed original mean7 immutable parameter bits'
else
 call move_alloc(bits,mean7_input_bits)
end if
end subroutine

subroutine mean7_checkpoint(unit,restoring,clock)
use ieee_arithmetic,only:ieee_is_finite
implicit none
integer,intent(in)::unit
logical,intent(in)::restoring
real(8),intent(in)::clock
integer,parameter::expected(6)=[{','.join(map(str,expected))}]
character(64),parameter::actual_table='{table}',actual_binding='{context}'
integer::header(6),mirror(6),bytes,ios
character(8)::tag
character(64)::table_hash,table_copy,input_hash,input_copy
real(8)::saved_clock,clock_copy
call mean7_capture_inputs()
if(restoring)then
 read(unit,iostat=ios)tag,header,mirror,table_hash,table_copy,input_hash,input_copy,saved_clock,clock_copy,bytes
 if(ios/=0)error stop 'Incomplete original mean7 input footer'
else
 tag='{TAG.decode()}';header=expected;mirror=expected
 table_hash=actual_table;table_copy=actual_table;input_hash=actual_binding;input_copy=actual_binding
 saved_clock=clock;clock_copy=clock;bytes={FOOTER.size}
end if
if(tag/='{TAG.decode()}'.or.any(header/=expected).or.any(mirror/=expected).or.bytes/={FOOTER.size}) &
 error stop 'Foreign original mean7 native header'
if(table_hash/=actual_table.or.table_copy/=actual_table.or.input_hash/=actual_binding.or.input_copy/=actual_binding) &
 error stop 'Foreign original mean7 immutable input binding'
if(.not.ieee_is_finite(saved_clock).or..not.ieee_is_finite(clock_copy)) &
 error stop 'Nonfinite original mean7 native clock'
if(saved_clock/=clock.or.clock_copy/=clock)error stop 'Foreign original mean7 native clock'
if(.not.restoring)write(unit)tag,header,mirror,table_hash,table_copy,input_hash,input_copy,saved_clock,clock_copy,bytes
end subroutine

subroutine mean7_input_witness(unit)
implicit none
integer,intent(in)::unit
call mean7_capture_inputs()
write(unit)[{','.join(map(str,expected))}]
write(unit)mean7_input_bits
end subroutine
'''
 end='end module MOD_Kavg_Szym';assert text.count(end)==1
 result=text.replace(end,routines+'\n'+end,1)
 assert result.replace(routines+'\n'+end,end,1).replace(public+declarations,public,1)==original.decode('cp1252').replace('\r\n','\n')
 return result


def macro_parent(project=None):
 if project is not None:
  from mean7_thermal_boundary65 import macro_parent as thermal65_parent
  selected=thermal65_parent(project)
  if selected is not None:return selected['sha256'],selected['codec']
 return BASE_MACRO,'S5IOW001'


def render_macro(text,project=None):
 base,old_codec=macro_parent(project)
 if text.count("'"+MAGIC.decode()+"'")==2:
  text=text.replace("'"+MAGIC.decode()+"'","'"+old_codec+"'")
 assert H(text.encode('cp1252'))==base
 first=text.index('    subroutine hybrid_macro_checkpoint(');last=text.index('    end subroutine hybrid_macro_checkpoint',first);body=text[first:last]
 assert body.count("'"+old_codec+"'")==2
 body=body.replace("'"+old_codec+"'","'"+MAGIC.decode()+"'")
 use='      use MOD_grid, only: numnod';capture="      if (swmacro/=0) error stop 'Nonmacro checkpoint requires absent macropores'"
 assert body.count(use)==body.count(capture)==1
 body=body.replace(use,'      use MOD_Kavg_Szym,only:mean7_capture_inputs,mean7_checkpoint\n'+use,1).replace(capture,capture+'\n      call mean7_capture_inputs()',1)
 for flag,anchor in [('.true.','        read(unit,iostat=ios) trailing'),('.false.','      end if\n      close(unit)')]:
  assert body.count(anchor)==1;body=body.replace(anchor,'        call mean7_checkpoint(unit,'+flag+',clock)\n'+anchor,1)
 return text[:first]+body+text[last:]


def inverse_macro(text,project=None):
 base,old_codec=macro_parent(project)
 use='      use MOD_Kavg_Szym,only:mean7_capture_inputs,mean7_checkpoint\n'
 capture='\n      call mean7_capture_inputs()'
 for token in [use,capture,'        call mean7_checkpoint(unit,.true.,clock)\n','        call mean7_checkpoint(unit,.false.,clock)\n']:
  if text.count(token)!=1:raise ValueError('Foreign complete original mean7 checkpoint wrapper')
  text=text.replace(token,'',1)
 if text.count("'"+MAGIC.decode()+"'")!=2:raise ValueError('Foreign mean7 original output codec')
 text=text.replace("'"+MAGIC.decode()+"'","'"+old_codec+"'")
 if H(text.encode('cp1252'))!=base:raise ValueError('Changed original bare-water native checkpoint parent')
 return text


def apply_build(output,reference,project,patched):
 if not enabled(project):return patched
 path=output/'MOD_Kavg_Szym.f90';assert not path.exists()
 path.write_text(module_source((reference/'build/swap-selected/MOD_Kavg_Szym.f90').read_bytes(),project),encoding='cp1252')
 path=output/'macropore.f90';path.write_text(render_macro(path.read_text(encoding='cp1252'),project),encoding='cp1252')
 return ['MOD_Kavg_Szym',*patched]


def validate_candidate(raw,receipt,project):
 q=selection(project)
 if q is None:return
 if len(raw)<48+FOOTER.size or raw[:8]!=MAGIC:raise ValueError('Foreign original mean7 native codec')
 values=FOOTER.unpack(raw[-FOOTER.size:]);tag,*rest=values
 if tag!=TAG or list(rest[:6])!=domain(project) or rest[:6]!=rest[6:12] or rest[-1]!=FOOTER.size:
  raise ValueError('Foreign original mean7 native header')
 if rest[12]!=q['table'].sha256.encode() or rest[13]!=rest[12] or rest[14]!=binding(project).encode() or rest[15]!=rest[14]:
  raise ValueError('Foreign original mean7 immutable input binding')
 clock=project.start_clock+receipt['day']
 if not all(map(math.isfinite,rest[16:18])) or rest[16]!=clock or rest[17]!=clock:
  raise ValueError('Foreign original mean7 native clock')


def validate_bundle(bundle,reference,project,identity):
 expected=metadata(project)
 if identity.get('mean7_table60')!=expected:raise ValueError('Foreign original mean7 source/input policy')
 if expected is None:return
 actual=(bundle/'MOD_Kavg_Szym.f90').read_text(encoding='cp1252')
 if actual!=module_source((reference/'build/swap-selected/MOD_Kavg_Szym.f90').read_bytes(),project):
  raise ValueError('Foreign actual original mean7 native parameter owner')
 inverse_macro((bundle/'macropore.f90').read_text(encoding='cp1252'),project)
