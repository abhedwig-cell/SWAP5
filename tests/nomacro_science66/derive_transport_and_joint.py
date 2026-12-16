"""Explicit derivation from admitted65; retain old code and physical kernels."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];SOURCE='fd8174298fc92c1516a0ddbfb6c0a9dead6c93ef'
H=lambda b:hashlib.sha256(b).hexdigest();changes=[]
def original(path):
 b=subprocess.check_output(['git','show',SOURCE+':'+path],cwd=ROOT)
 assert (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==b
 return b
packet=original('src/process/mod_water_energy_packet65.f90');parent=original('src/process/mod_joint_water_energy65.f90')
def replace(text,before,after,count=1):
 assert text.count(before)==count,(before,text.count(before),count)
 changes.append(dict(before=before,after=after,count=count));return text.replace(before,after)
dto=packet.decode();start=dto.index(' type,public::water_energy_packet65_t');end=dto.index(' end type',start)+len(' end type')
dto='''! Value observation: no solver scratch, I/O or physical state ownership.
module mod_water_energy_observation66
 use iso_fortran_env,only:real64,real128
 implicit none
 private
 integer,parameter,public::WE66_OK=0,WE66_ROUTE=6601,WE66_BINDING=6602,WE66_MASS=6603
'''+dto[start:end].replace('packet65','packet66')+'\nend module\n'
adapter=packet.decode();start=adapter.index(' type,public::water_energy_packet65_t');end=adapter.index(' end type',start)+len(' end type')
adapter=adapter[:start]+adapter[end:]
adapter=replace(adapter,'module mod_water_energy_packet65','module mod_reference_water_energy_observer66')
adapter=replace(adapter,' implicit none',' use mod_water_energy_observation66\n implicit none')
adapter=replace(adapter,' integer,parameter,public::WE65_OK=0,WE65_ROUTE=6501,WE65_BINDING=6502,WE65_MASS=6503\n','')
adapter=adapter.replace('water_energy_packet65_t','water_energy_packet66_t').replace('observe_water_energy_packet65','observe_reference_water_energy66').replace('WE65_','WE66_')
adapter=replace(adapter,'  ! This first measured closure is deliberately two-cell, no roots or sources.','  ! Generic observation shape; selected physical routes retain explicit guards.')
adapter=replace(adapter,'if(n/=2.or.q%physical%macropore_active','if(n<1.or.n>256.or.q%physical%macropore_active')
adapter=replace(adapter,'   if(hyd%parameters%elastic_storage_active)return','   if(hyd%parameters%elastic_storage_active.or.hyd%parameters%ksatexm_extension_enabled.or. &\n      hyd%parameters%conductivity_power_tail_enabled.or.hyd%parameters%continuous_saturation_conductivity)return')
p=parent.decode().replace('65','66')
p=replace(p,'! Opt-in warm two-cell transaction. Actual Reference water; literal63 heat.','! Opt-in warm generic-column transaction. Actual Reference water; literal63 heat.')
p=replace(p,' use mod_water_energy_packet66',' use mod_water_energy_observation66\n use mod_reference_water_energy_observer66,only:observe_reference_water_energy66')
p=replace(p,'integer::status=J66_INPUT,water_status=SW_SOLVE_NOT_RUN,water_calls=0','integer::status=J66_INPUT,water_status=SW_SOLVE_NOT_RUN,water_calls=0,packet_status=WE66_ROUTE')
p=replace(p,"MAGIC=int(z'53354A5745303635',int64)","MAGIC=int(z'53354A5745303636',int64)")
p=replace(p,'  logical::ready=.false.\n  character(64)::identity', '  logical::ready=.false.\n  integer::n=0\n  character(64)::identity')
p=replace(p,'  real(real64)::head0(2)=0,theta0(2)=0,pond0=0,gwl0=0,time0=0','  real(real64),allocatable::head0(:),theta0(:)\n  real(real64)::pond0=0,gwl0=0,time0=0')
p=replace(p,'  real(real64)::time=0,head(2)=0,theta(2)=0,pond=0,gwl=0','  real(real64),allocatable::head(:),theta(:)\n  real(real64)::time=0,pond=0,gwl=0')
p=replace(p,'  real(real128)::water_inventory_difference(2)=0,caloric_inventory_difference=0','  real(real128),allocatable::water_inventory_difference(:)\n  real(real128)::caloric_inventory_difference=0')
p=replace(p,'  real(real64),intent(in)::theta(2),t(2)','  real(real64),intent(in)::theta(c%n),t(c%n)')
p=replace(p,'  real(real128),intent(out)::cell(3,2)','  real(real128),intent(out)::cell(3,c%n)')
p=replace(p,'  real(real64)::theta(2),k(2),cap(2),dk(2)','  real(real64),allocatable::theta(:),k(:),cap(:),dk(:)')
p=replace(p,'  real(real128)::initial_parts(3,2)','  real(real128),allocatable::initial_parts(:,:)')
p=replace(p,'  integer::j,code','  integer::j,code,n')
p=replace(p,'  if(geometry%active_nodes/=2.or.hydraulic%active_nodes/=2.or.size(head)/=2)return','  n=geometry%active_nodes\n  if(n<1.or.n>256.or.hydraulic%active_nodes/=n.or.size(head)/=n)return\n  allocate(theta(n),k(n),cap(n),dk(n),initial_parts(3,n))\n  v%n=n')
for before,after in [
 ('size(geometry%z)/=2.or.size(geometry%dz)/=2.or.size(geometry%node_distance)/=2','size(geometry%z)/=n.or.size(geometry%dz)/=n.or.size(geometry%node_distance)/=n'),
 ('size(hydraulic%cofgen,2)/=2','size(hydraulic%cofgen,2)/=n'),
 ('size(material%soil%material)/=2','size(material%soil%material)/=n'),
 ('size(initial%soil%temperature)/=2.or.size(initial%soil%theta)/=2.or.size(initial%soil%water)/=2','size(initial%soil%temperature)/=n.or.size(initial%soil%theta)/=n.or.size(initial%soil%water)/=n'),
 ('v%head0=head;v%theta0=theta','v%head0=head;v%theta0=initial%soil%theta'),
 ('call canonical_parts(v,theta,initial%soil%temperature,initial_parts)','call canonical_parts(v,v%theta0,initial%soil%temperature,initial_parts)'),
 ('difference(2)','difference(c%n)'),('physical(3,2)','physical(3,c%n)'),
 ('hyd_theta(2),hyd_k(2),hyd_cap(2),hyd_dk(2)','hyd_theta(c%n),hyd_k(c%n),hyd_cap(c%n),hyd_dk(c%n)'),
 ('drain(1,2),irrigation(2),root(2)','drain(1,c%n),irrigation(c%n),root(c%n)'),
 ('q%base_state%active_nodes=2','q%base_state%active_nodes=c%n'),
 ('call observe_water_energy_packet66','call observe_reference_water_energy66'),
 ('packet%face_kg_m2(2:2);water%bottom_face=packet%face_kg_m2(3)','packet%face_kg_m2(2:c%n);water%bottom_face=packet%face_kg_m2(c%n+1)'),
 ('n=32+surface_gas63_words(c%thermal)','n=28+2*c%n+surface_gas63_words(c%thermal)'),
 ('  real(real64)::physical(6)','  real(real64)::physical(2*c%n+2)'),
 ('2_int64','int(c%n,int64)'),
 ]:
 count=p.count(before);assert count>0,before;p=replace(p,before,after,count)
p=replace(p,'call observe_reference_water_energy66(q,r,workspace,packet,code);if(code/=WE66_OK)return', 'call observe_reference_water_energy66(q,r,workspace,packet,code)\n  out%observation%packet_status=code;if(code/=WE66_OK)return')
# Three loops outside the factory use the immutable context dimension; the two
# factory loops use validated local n before publishing the context.
p=replace(p,'  do j=1,2','  do j=1,c%n',4)
create_start=p.index(' subroutine create_joint66');create_end=p.index(' subroutine stocks',create_start)
factory=p[create_start:create_end].replace('do j=1,c%n','do j=1,n');p=p[:create_start]+factory+p[create_end:]
p=replace(p,'  out%observation%status=J66_INPUT','  allocate(out%observation%water_inventory_difference(c%n));out%observation%water_inventory_difference=0\n  out%observation%status=J66_INPUT')
p=replace(p,'  words(15:20)=transfer([s%head,s%theta,s%pond,s%gwl],words(15:20))','  words(15:16+2*c%n)=transfer([s%head,s%theta,s%pond,s%gwl],words(15:16+2*c%n))')
p=replace(p,'  words(21:26)=transfer(s%origin,words(21:26));words(27:32)=transfer(s%exterior,words(27:32))','  words(17+2*c%n:22+2*c%n)=transfer(s%origin,words(17+2*c%n:22+2*c%n))\n  words(23+2*c%n:28+2*c%n)=transfer(s%exterior,words(23+2*c%n:28+2*c%n))')
p=replace(p,'  words(33:)=child','  words(29+2*c%n:)=child')
p=replace(p,'  physical=transfer(words(15:20),physical);v%head=physical(1:2);v%theta=physical(3:4);v%pond=physical(5);v%gwl=physical(6)','  physical=transfer(words(15:16+2*c%n),physical);v%head=physical(1:c%n);v%theta=physical(c%n+1:2*c%n)\n  v%pond=physical(2*c%n+1);v%gwl=physical(2*c%n+2)')
p=replace(p,'  v%origin=transfer(words(21:26),v%origin);v%exterior=transfer(words(27:32),v%exterior)','  v%origin=transfer(words(17+2*c%n:22+2*c%n),v%origin)\n  v%exterior=transfer(words(23+2*c%n:28+2*c%n),v%exterior)')
p=replace(p,'words(33:),v%thermal','words(29+2*c%n:),v%thermal')
p=replace(p,'  real(real64),intent(out)::time,head(2),theta(2)','  real(real64),intent(out)::time\n  real(real64),allocatable,intent(out)::head(:),theta(:)')
p=replace(p,'  ready=.false.;generation=0;time=0;head=0;theta=0;origin=0;exterior=0','  allocate(head(c%n),theta(c%n))\n  ready=.false.;generation=0;time=0;head=0;theta=0;origin=0;exterior=0')
outputs={'src/process/mod_water_energy_observation66.f90':dto,'src/adapter/mod_reference_water_energy_observer66.f90':adapter,'src/process/mod_joint_water_energy66.f90':p}
for path,text in outputs.items():(ROOT/path).write_text(text)
manifest=dict(source=SOURCE,source_sha256={'src/process/mod_water_energy_packet65.f90':H(packet),'src/process/mod_joint_water_energy65.f90':H(parent)},changes=changes,outputs={path:H(text.encode()) for path,text in outputs.items()},
 old65_source_unchanged=True,old_physical_kernels_unchanged=True,new_fixed_origins_and_shared_exterior_preserved=True,actual_original_initial_theta_preserved=True,new_physical_qualification=False)
(ROOT/'tests/nomacro_science66/TRANSPORT_JOINT_DERIVATION_V1.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Generic transport DTO, Reference adapter and warm parent generated from exact admitted65; persist before compile')
