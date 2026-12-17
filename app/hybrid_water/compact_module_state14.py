"""Compact owner projection over the existing original transaction adapter.

No physical routine is changed. The first proven projection separates the
original temperature parameters, physical/history image and worker scratch.
Other owners stay conservative until their read/write dependencies are proved.
"""
import copy,hashlib,json
from pathlib import Path
from private_process_state10 import codec,original_types,initialization
POLICY='compact-module-state-v1'
H=lambda b:hashlib.sha256(b).hexdigest()
PHYSICAL=('tsoil',)
MEMORY=('heacap','heacon','ipos_qtop','ipos_tetop','ipos_tebot')
DIAGNOSTICS=('tetop','tebot')
WORK=('GAir','GAirdry','hps_devries_fair','hps_temperature_numeric_tsoiltb',
 'hps_temperature_numeric_tmpold','hps_temperature_numeric_thoma',
 'hps_temperature_numeric_thomb','hps_temperature_numeric_thomc',
 'hps_temperature_numeric_thomf','hps_temperature_numeric_thomx',
 'hps_temperature_numeric_theave','hps_temperature_numeric_heacnd')
TABLES={'tembottab':'ntembottab','temtoptab':'ntemtoptab','tgtoptab':'ntgtoptab'}

def require_project(project):
 """The first projection has active heat and an immutable geometry context."""
 import re
 from private_process_state10 import require_project as require_full_project
 require_full_project(project)
 control=(Path(project.input_directory)/'swap.swp').read_text(encoding='cp1252')
 def selector(name,default=None):
  values=re.findall(r'(?mi)^\s*'+name+r'\s*=\s*([+-]?\d+)\b',control)
  if not values and default is not None:return default
  if len(values)!=1:raise ValueError('Compact thermal state requires one explicit '+name)
  return int(values[0])
 if selector('SWHEA')!=1 or selector('SWCALT')not in(1,2):
  raise ValueError('Compact thermal state requires active SWHEA1 and SWCALT1 or SWCALT2')
 # Original MOD_swap_base initializes SWTILL=0 and reads it only if present.
 if selector('SWTILL',0)!=0:
  raise ValueError('Compact thermal state requires immutable geometry: SWTILL0')

def render(fields,types):
 byname={f['name']:f for f in fields};state=set(PHYSICAL+MEMORY+DIAGNOSTICS);scratch=set(WORK)
 parameters=[f for f in fields if f['name']not in state|scratch]
 assert len(fields)==42 and len(parameters)==22 and len(scratch)==12
 pdecl=[]
 for f in parameters:
  pdecl.append('real(8),allocatable::'+f['name']+'(:)'if f['name']in TABLES else f['declaration'])
 header='''
 public::hps_mod_soiltemperature_capture,hps_mod_soiltemperature_rollback
 public::hps_mod_soiltemperature_write,hps_mod_soiltemperature_read
 public::hps_mod_soiltemperature_apply,hps_mod_soiltemperature_initialize
 public::hps_column_state14_t,hps_capture_column14,hps_restore_column14
 public::hps_select_parameters14,hps_column_bytes14,hps_workspace_bytes14
 public::hps_parameter_bytes14,hps_pending_ready14,hps_poison_workspace14
 type::hps_physical14_t
  real(8),allocatable::tsoil(:)
 end type
 type::hps_memory14_t
  real(8),allocatable::heacap(:),heacon(:)
  integer::ipos_qtop=0,ipos_tetop=0,ipos_tebot=0
 end type
 type::hps_diagnostics14_t
  real(8)::tetop=0d0,tebot=0d0
 end type
 type::hps_column_state14_t
  integer(8)::parameter_set_id=0_8
  type(hps_physical14_t)::physical
  type(hps_memory14_t)::memory
  type(hps_diagnostics14_t)::diagnostics
 end type
 type::hps_parameters14_t
  integer::nodes=0,legacy_solution_mode=0
  real(8),allocatable::bound_z(:),bound_dz(:),bound_distance(:),bound_theta_sat(:)
  integer,allocatable::bound_layer(:)
'''+ '\n'.join('  '+x for x in pdecl)+'''
 end type
 type::hps_parameter_slot14_t
  integer(8)::id=0_8
  type(hps_parameters14_t)::values
 end type
 type(hps_parameter_slot14_t),allocatable,save::hps_parameter_bank14(:)
 type(hps_column_state14_t),save::hps_origin14,hps_pending14
 type(hps_parameters14_t),save::hps_parameter_pending14
 integer(8),save::hps_active_parameter14=1_8
 logical,save::hps_has_origin14=.false.,hps_has_pending14=.false.
'''
 get=[];put=[];equal=[];writes=[];reads=[];valid=[]
 for f in parameters:
  n=f['name']
  if n in TABLES:
   count='2*'+TABLES[n];pc='2*p%'+TABLES[n]
   get += [f'if({TABLES[n]}<0.or.{TABLES[n]}>mabbc/2)return',f'p%{n}={n}(1:{count})']
   put += [f'{n}=0d0',f'{n}(1:size(p%{n}))=p%{n}']
   equal += [f'if(size(a%{n})/=size(b%{n}))return',f'if(any(a%{n}/=b%{n}))return']
   valid += [f'if(.not.allocated(p%{n}))return',f'if(p%{TABLES[n]}<0.or.p%{TABLES[n]}>mabbc/2)return',f'if(size(p%{n})/={pc})return',f'if(.not.all(ieee_is_finite(p%{n})))return']
   reads += [f'if(p%{TABLES[n]}<0.or.p%{TABLES[n]}>mabbc/2)return',f'allocate(p%{n}({pc}),stat=ios)','if(ios/=0)return',f'read(unit,iostat=ios)p%{n}','if(ios/=0)return']
  else:
   get.append(f'p%{n}={n}');put.append(f'{n}=p%{n}')
   equal.append(f'if(any([a%{n}/=b%{n}]))return')
   reads += [f'read(unit,iostat=ios)p%{n}','if(ios/=0)return']
   if f['declaration'].lower().startswith('real'):
    valid.append(f'if(.not.all(ieee_is_finite([p%{n}])))return')
  writes.append(f'write(unit)p%{n}')
 # Counts precede their table arrays in the authenticated original declarations.
 assert all(next(i for i,f in enumerate(parameters)if f['name']==c)<next(i for i,f in enumerate(parameters)if f['name']==t)for t,c in TABLES.items())
 zeros='\n'.join(initialization(fields,types))
 body='''
subroutine hps_mod_soiltemperature_initialize()
'''+zeros+'''
hps_has_origin14=.false.;hps_has_pending14=.false.
end subroutine
subroutine hps_select_parameters14(id,ok)
integer(8),intent(in)::id
logical,intent(out)::ok
ok=id>0_8
if(ok)hps_active_parameter14=id
end subroutine
integer function hps_bank_index14(id)result(idx)
integer(8),intent(in)::id
integer::i
idx=0
if(.not.allocated(hps_parameter_bank14))return
do i=1,size(hps_parameter_bank14)
 if(hps_parameter_bank14(i)%id==id)then
  idx=i;return
 endif
enddo
end function
logical function hps_parameters_valid14(p)result(ok)
use,intrinsic::ieee_arithmetic,only:ieee_is_finite
type(hps_parameters14_t),intent(in)::p
ok=.false.
if(p%nodes<1.or.p%nodes>macp)return
if(p%legacy_solution_mode/=1.and.p%legacy_solution_mode/=2)return
if(.not.allocated(p%bound_z))return
if(.not.allocated(p%bound_dz))return
if(.not.allocated(p%bound_distance))return
if(.not.allocated(p%bound_theta_sat))return
if(.not.allocated(p%bound_layer))return
if(size(p%bound_z)/=p%nodes.or.size(p%bound_dz)/=p%nodes.or.size(p%bound_distance)/=p%nodes)return
if(size(p%bound_theta_sat)/=p%nodes.or.size(p%bound_layer)/=p%nodes)return
if(.not.all(ieee_is_finite([p%bound_z,p%bound_dz,p%bound_distance,p%bound_theta_sat])))return
'''+ '\n'.join(valid)+'''
ok=.true.
end function
subroutine hps_get_parameters14(p,ok)
type(hps_parameters14_t),intent(out)::p
logical,intent(out)::ok
ok=.false.;p%nodes=hps_nodes14
if(p%nodes<1.or.p%nodes>macp)return
p%legacy_solution_mode=hps_mode14
p%bound_z=hps_z14(:p%nodes);p%bound_dz=hps_dz14(:p%nodes)
p%bound_distance=hps_distance14(:p%nodes);p%bound_theta_sat=hps_theta_sat14(:p%nodes)
p%bound_layer=hps_layer14(:p%nodes)
'''+ '\n'.join(get)+'''
ok=hps_parameters_valid14(p)
end subroutine
subroutine hps_put_parameters14(p)
type(hps_parameters14_t),intent(in)::p
'''+ '\n'.join(put)+'''
end subroutine
logical function hps_parameters_equal14(a,b)result(ok)
type(hps_parameters14_t),intent(in)::a,b
ok=.false.
if(a%nodes/=b%nodes.or.a%legacy_solution_mode/=b%legacy_solution_mode)return
if(.not.hps_parameters_valid14(a))return
if(.not.hps_parameters_valid14(b))return
if(any(a%bound_z/=b%bound_z).or.any(a%bound_dz/=b%bound_dz))return
if(any(a%bound_distance/=b%bound_distance).or.any(a%bound_theta_sat/=b%bound_theta_sat))return
if(any(a%bound_layer/=b%bound_layer))return
'''+ '\n'.join(equal)+'''
ok=.true.
end function
subroutine hps_register_parameters14(id,p,ok)
integer(8),intent(in)::id
type(hps_parameters14_t),intent(in)::p
logical,intent(out)::ok
type(hps_parameter_slot14_t),allocatable::grown(:)
integer::idx,n
ok=.false.
if(id<=0_8.or..not.hps_parameters_valid14(p))return
idx=hps_bank_index14(id)
if(idx>0)then
 ok=hps_parameters_equal14(p,hps_parameter_bank14(idx)%values);return
endif
n=0
if(allocated(hps_parameter_bank14))n=size(hps_parameter_bank14)
allocate(grown(n+1))
if(n>0)grown(1:n)=hps_parameter_bank14
grown(n+1)%id=id;grown(n+1)%values=p
call move_alloc(grown,hps_parameter_bank14)
ok=.true.
end subroutine
logical function hps_column_valid14(image)result(ok)
use,intrinsic::ieee_arithmetic,only:ieee_is_finite
type(hps_column_state14_t),intent(in)::image
integer::n
ok=.false.
if(image%parameter_set_id<=0_8)return
if(.not.allocated(image%physical%tsoil))return
if(.not.allocated(image%memory%heacap))return
if(.not.allocated(image%memory%heacon))return
n=size(image%physical%tsoil)
if(n/=hps_nodes14.or.n<1.or.n>macp)return
if(size(image%memory%heacap)/=n.or.size(image%memory%heacon)/=n)return
if(.not.all(ieee_is_finite([image%physical%tsoil,image%memory%heacap, &
 image%memory%heacon,image%diagnostics%tetop,image%diagnostics%tebot])))return
ok=.true.
end function
subroutine hps_capture_column14(image,ok)
type(hps_column_state14_t),intent(out)::image
logical,intent(out)::ok
type(hps_parameters14_t)::p
call hps_get_parameters14(p,ok)
if(.not.ok)return
call hps_register_parameters14(hps_active_parameter14,p,ok)
if(.not.ok)return
image%parameter_set_id=hps_active_parameter14
image%physical%tsoil=tsoil(1:hps_nodes14)
image%memory%heacap=heacap(1:hps_nodes14)
image%memory%heacon=heacon(1:hps_nodes14)
image%memory%ipos_qtop=ipos_qtop;image%memory%ipos_tetop=ipos_tetop;image%memory%ipos_tebot=ipos_tebot
image%diagnostics%tetop=tetop;image%diagnostics%tebot=tebot
ok=hps_column_valid14(image)
end subroutine
logical function hps_outer_parameters_match14(p)result(ok)
type(hps_parameters14_t),intent(in)::p
ok=.false.
if(.not.hps_parameters_valid14(p))return
if(p%nodes/=hps_nodes14.or.p%legacy_solution_mode/=hps_mode14)return
if(any(p%bound_z/=hps_z14(:p%nodes)).or.any(p%bound_dz/=hps_dz14(:p%nodes)))return
if(any(p%bound_distance/=hps_distance14(:p%nodes)))return
if(any(p%bound_theta_sat/=hps_theta_sat14(:p%nodes)).or.any(p%bound_layer/=hps_layer14(:p%nodes)))return
ok=.true.
end function
subroutine hps_prepare_workspace14(ok)
logical,intent(out)::ok
integer::ios
ok=.false.
if(hps_nodes14<1.or.hps_nodes14>macp)return
if(hps_mode14==2)then
 if(allocated(hps_devries_fair))then
  if(size(hps_devries_fair)/=hps_nodes14.or.lbound(hps_devries_fair,1)/=1)deallocate(hps_devries_fair)
 endif
 if(.not.allocated(hps_devries_fair))then
  allocate(hps_devries_fair(hps_nodes14),stat=ios)
  if(ios/=0)return
  hps_devries_fair=0d0
 endif
endif
ok=.true.
end subroutine
subroutine hps_restore_column14(image,ok)
type(hps_column_state14_t),intent(in)::image
logical,intent(out)::ok
integer::idx
ok=.false.
if(.not.hps_column_valid14(image))return
idx=hps_bank_index14(image%parameter_set_id)
if(idx==0)return
if(.not.hps_outer_parameters_match14(hps_parameter_bank14(idx)%values))return
call hps_prepare_workspace14(ok)
if(.not.ok)return
call hps_put_parameters14(hps_parameter_bank14(idx)%values)
tsoil=0d0;heacap=0d0;heacon=0d0
tsoil(1:hps_nodes14)=image%physical%tsoil
heacap(1:hps_nodes14)=image%memory%heacap
heacon(1:hps_nodes14)=image%memory%heacon
ipos_qtop=image%memory%ipos_qtop;ipos_tetop=image%memory%ipos_tetop;ipos_tebot=image%memory%ipos_tebot
tetop=image%diagnostics%tetop;tebot=image%diagnostics%tebot
hps_active_parameter14=image%parameter_set_id;ok=.true.
end subroutine
subroutine hps_mod_soiltemperature_capture()
logical::ok
call hps_capture_column14(hps_origin14,ok)
if(.not.ok)error stop 'Compact thermal capture/immutable parameter mismatch'
hps_has_origin14=.true.
end subroutine
subroutine hps_mod_soiltemperature_rollback()
logical::ok
if(.not.hps_has_origin14)error stop 'No compact thermal origin'
call hps_restore_column14(hps_origin14,ok)
if(.not.ok)error stop 'Invalid compact thermal origin'
hps_has_origin14=.false.
end subroutine
subroutine hps_mod_soiltemperature_write(unit)
integer,intent(in)::unit
type(hps_column_state14_t)::image
type(hps_parameters14_t)::p
logical::ok
call hps_capture_column14(image,ok)
if(.not.ok)error stop 'Compact thermal write refused'
p=hps_parameter_bank14(hps_bank_index14(image%parameter_set_id))%values
write(unit)image%parameter_set_id,p%nodes
write(unit)p%legacy_solution_mode,p%bound_z,p%bound_dz,p%bound_distance,p%bound_theta_sat,p%bound_layer
'''+ '\n'.join(writes)+'''
write(unit)image%physical%tsoil,image%memory%heacap,image%memory%heacon
write(unit)image%memory%ipos_qtop,image%memory%ipos_tetop,image%memory%ipos_tebot
write(unit)image%diagnostics%tetop,image%diagnostics%tebot
end subroutine
subroutine hps_mod_soiltemperature_read(unit,ok)
integer,intent(in)::unit
logical,intent(out)::ok
type(hps_column_state14_t)::image
type(hps_parameters14_t)::p
integer::ios
ok=.false.;hps_has_pending14=.false.
read(unit,iostat=ios)image%parameter_set_id,p%nodes
if(ios/=0)return
if(p%nodes<1.or.p%nodes>macp)return
allocate(p%bound_z(p%nodes),p%bound_dz(p%nodes),p%bound_distance(p%nodes), &
 p%bound_theta_sat(p%nodes),p%bound_layer(p%nodes),stat=ios)
if(ios/=0)return
read(unit,iostat=ios)p%legacy_solution_mode,p%bound_z,p%bound_dz,p%bound_distance,p%bound_theta_sat,p%bound_layer
if(ios/=0)return
'''+ '\n'.join(reads)+'''
if(.not.hps_parameters_valid14(p))return
allocate(image%physical%tsoil(p%nodes),image%memory%heacap(p%nodes),image%memory%heacon(p%nodes),stat=ios)
if(ios/=0)return
read(unit,iostat=ios)image%physical%tsoil,image%memory%heacap,image%memory%heacon
if(ios/=0)return
read(unit,iostat=ios)image%memory%ipos_qtop,image%memory%ipos_tetop,image%memory%ipos_tebot
if(ios/=0)return
read(unit,iostat=ios)image%diagnostics%tetop,image%diagnostics%tebot
if(ios/=0)return
if(.not.hps_column_valid14(image))return
hps_parameter_pending14=p;hps_pending14=image;hps_has_pending14=.true.;ok=.true.
end subroutine
logical function hps_pending_ready14()result(ok)
integer::idx
ok=.false.
if(.not.hps_has_pending14)return
if(.not.hps_column_valid14(hps_pending14))return
if(.not.hps_parameters_valid14(hps_parameter_pending14))return
if(.not.hps_outer_parameters_match14(hps_parameter_pending14))return
idx=hps_bank_index14(hps_pending14%parameter_set_id)
if(idx>0)then
 if(.not.hps_parameters_equal14(hps_parameter_pending14,hps_parameter_bank14(idx)%values))return
endif
ok=.true.
end function
subroutine hps_mod_soiltemperature_apply()
logical::ok
if(.not.hps_pending_ready14())error stop 'Invalid compact thermal pending image'
call hps_register_parameters14(hps_pending14%parameter_set_id,hps_parameter_pending14,ok)
if(.not.ok)error stop 'Compact thermal parameter identity collision'
call hps_restore_column14(hps_pending14,ok)
if(.not.ok)error stop 'Compact thermal restore failed'
hps_has_pending14=.false.
end subroutine
integer(8)function hps_column_bytes14(image)result(n)
type(hps_column_state14_t),intent(in)::image
n=int(storage_size(image),8)/8_8
if(allocated(image%physical%tsoil))n=n+8_8*size(image%physical%tsoil)
if(allocated(image%memory%heacap))n=n+8_8*size(image%memory%heacap)
if(allocated(image%memory%heacon))n=n+8_8*size(image%memory%heacon)
end function
integer(8)function hps_workspace_bytes14()result(n)
n=8_8*(2+8*macp)
if(allocated(hps_devries_fair))n=n+8_8*size(hps_devries_fair)
if(allocated(hps_temperature_numeric_tsoiltb))n=n+8_8*size(hps_temperature_numeric_tsoiltb)
end function
integer(8)function hps_parameter_bytes14()result(n)
integer::i
n=0_8
if(.not.allocated(hps_parameter_bank14))return
do i=1,size(hps_parameter_bank14)
 n=n+int(storage_size(hps_parameter_bank14(i)),8)/8_8
 n=n+8_8*(size(hps_parameter_bank14(i)%values%tembottab)+ &
  size(hps_parameter_bank14(i)%values%temtoptab)+size(hps_parameter_bank14(i)%values%tgtoptab))
 n=n+8_8*(size(hps_parameter_bank14(i)%values%bound_z)+size(hps_parameter_bank14(i)%values%bound_dz)+ &
  size(hps_parameter_bank14(i)%values%bound_distance)+size(hps_parameter_bank14(i)%values%bound_theta_sat))
 n=n+int(storage_size(hps_parameter_bank14(i)%values%bound_layer),8)/8_8* &
  size(hps_parameter_bank14(i)%values%bound_layer)
enddo
end function
subroutine hps_poison_workspace14()
use,intrinsic::ieee_arithmetic,only:ieee_value,ieee_quiet_nan
real(8)::poison
poison=ieee_value(0d0,ieee_quiet_nan)
'''+ '\n'.join((f'if(allocated({n})){n}=poison'if byname[n]['allocatable']else f'{n}=poison')for n in WORK)+'''
end subroutine
'''
 return header,body,dict(physical=list(PHYSICAL),process_memory=list(MEMORY),diagnostics=list(DIAGNOSTICS),worker_workspace=list(WORK),immutable_parameters=[f['name']for f in parameters],parameter_table_projection=TABLES,context_dependencies=['legacy SWCALT mode','node depths/thicknesses/distances','saturated water content','node-to-layer mapping'],schema_revision=2,other_owners='Full conservative reference image retained; no minimality claim')

def apply_build(output,inventory):
 output=Path(output);result=copy.deepcopy(inventory);row=next(r for r in result['owners']if r['module']=='MOD_SoilTemperature');path=output/'temperature.f90';source=path.read_text(encoding='cp1252');types=original_types(source);oldheader,oldbody=codec(row['fields'],row['module'],types);header,body,roles=render(row['fields'],types)
 assert source.count(oldheader)==source.count(oldbody)==1
 source=source.replace('   use MOD_arrays, only: macp, maho, mabbc','   use MOD_arrays, only: macp, maho, mabbc\n   use MOD_grid,only:hps_nodes14=>numnod,hps_z14=>z,hps_dz14=>dz, &\n    hps_distance14=>disnod,hps_layer14=>layer\n   use variables,only:hps_theta_sat14=>thetas\n   use MOD_swap_base,only:hps_mode14=>swcalt',1).replace(oldheader,header).replace(oldbody,body);path.write_text(source,encoding='cp1252');row.update(compact_roles=roles,generated_source_sha256=H(path.read_bytes()))
 schema=H(json.dumps(dict(original_schema=inventory['schema'],roles=roles),sort_keys=True).encode());coordinator=output/'private_process_state10.f90';text=coordinator.read_text();assert text.count(inventory['schema'])==2;text=text.replace(inventory['schema'],schema).replace('S5PVT010','S5PVT014');text=text.replace('implicit none\nprivate','use MOD_SoilTemperature,only:hps_pending_ready14\nimplicit none\nprivate',1);anchor="if(.not.staged)error stop 'Private process restore has no complete staged image'";assert text.count(anchor)==1;text=text.replace(anchor,anchor+"\nif(.not.hps_pending_ready14())error stop 'Invalid staged compact thermal state before any owner apply'");coordinator.write_text(text)
 result.update(policy=POLICY,schema=schema,full_reference_schema=inventory['schema'],compact_generator_sha256=H(Path(__file__).read_bytes()),qualified=False);(output/'PRIVATE_PROCESS_INVENTORY10.json').write_text(json.dumps(result,indent=2)+'\n');return result
