"""Retain literal65 controls/emitters; explicit generic and original-state setup."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];SOURCE='fd8174298fc92c1516a0ddbfb6c0a9dead6c93ef';PATH='tests/nomacro_science65/joint_driver65.f90'
raw=subprocess.check_output(['git','show',SOURCE+':'+PATH],cwd=ROOT);old=raw.decode()
marker=" call seed_joint65(c,s,status);if(status/=0)error stop 'joint seed refused'\n"
assert old.count(marker)==1;suffix=old.split(marker)[1].replace('65','66')
prefix='''program joint_driver66
 use iso_fortran_env,only:real64,real128,int64
 use solute_column_context,only:initialize_column_context
 use MOD_grid,only:z,dz,disnod
 use mod_soil_water_solver_contract
 use mod_b110_default_mvg_provider
 use mod_surface_gas_energy63
 use mod_joint_water_energy66
 use mod_phase_energy13
 implicit none
 type(soil_water_parameter_set_t)::geometry
 type(b110_default_mvg_parameters_t),target::hydraulic
 type(b110_default_mvg_provider_t)::provider
 type(surface_gas63_parameters_t)::p
 type(surface_gas63_initial_t)::initial
 type(surface_gas63_forcing_t)::f
 type(joint66_context_t),target::c
 type(joint66_state_t)::s,candidate
 type(joint66_trial_t)::trial,badtrial
 type(joint66_numerics_t)::policy,badpolicy
 type(joint66_observation_t)::obs,badobs
 real(real64),allocatable::coeff(:,:),theta(:),k(:),cap(:),dk(:),head(:),temperature(:)
 real(real64),allocatable::depth(:),initial_t(:),background(:)
 real(real64)::clock,seed_clock,water_cp,gas_rho,gas_cp,rain_scale
 real(real128)::origin(3),exterior(3),changed_origin(3),changed_exterior(3)
 integer(int64),allocatable::before(:),after(:),reference(:),damaged(:)
 integer(int64)::generation,seed_words(29),properties(4)
 real(real64),parameter::dt=1e-4_real64,rain(6)=[.1d0,.08d0,.12d0,.1d0,.09d0,.11d0]
 integer::i,j,u,status,code,start,nodes,seed_nodes,o,e,child_first
 logical::ready
 character(16)::mode,stem,grid_arg
 character(40)::native_stem
 character(64)::identity,thermal_id,soil_id
 character(128)::seed_header
 character(1024)::checkpoint,seed_file
 call get_command_argument(1,mode);call get_command_argument(2,identity)
 call get_command_argument(3,thermal_id);call get_command_argument(4,soil_id);call get_command_argument(5,checkpoint)
 call get_command_argument(6,grid_arg);read(grid_arg,*)nodes
 call get_command_argument(7,seed_file)
 if(.not.any(nodes==[1,2,4,34]))error stop 'undeclared driver grid'
 allocate(coeff(24,nodes),theta(nodes),k(nodes),cap(nodes),dk(nodes),head(nodes),depth(nodes),initial_t(nodes),background(nodes))
 coeff=0;seed_clock=.125d0;water_cp=4180;gas_rho=1.2d0;gas_cp=1005;rain_scale=1
 if(nodes==34)then
  open(newunit=u,file=trim(seed_file),status='old',action='read')
  read(u,'(a)')seed_header;if(trim(seed_header)/='SCIENCE66_ORIGINAL_WARM_NATIVE_BITS_V1')error stop 'foreign seed frame'
  read(u,*)seed_nodes;if(seed_nodes/=nodes)error stop 'foreign seed grid'
  read(u,'(4(Z16,1X))')properties
  seed_clock=transfer(properties(1),seed_clock);water_cp=transfer(properties(2),water_cp)
  gas_rho=transfer(properties(3),gas_rho);gas_cp=transfer(properties(4),gas_cp)
  do j=1,nodes
   read(u,'(29(Z16,1X))')seed_words
   head(j)=transfer(seed_words(1),head(j));theta(j)=transfer(seed_words(2),theta(j))
   initial_t(j)=transfer(seed_words(3),initial_t(j));depth(j)=transfer(seed_words(4),depth(j))
   background(j)=transfer(seed_words(5),background(j));coeff(:,j)=transfer(seed_words(6:29),coeff(:,j))
  enddo
  close(u);rain_scale=.01d0
 else
  depth=10
  if(nodes==2)depth=[10d0,20d0]
  if(nodes==4)depth=[10d0,20d0,10d0,20d0]
  head=-100;initial_t=5;background=2e6_real64*depth/100
  do j=1,nodes
   coeff(1,j)=.02d0;coeff(2,j)=.427494d0;coeff(3,j)=31.225016d0
   coeff(4,j)=.021659d0;coeff(5,j)=.98087d0;coeff(6,j)=1.734737d0
   coeff(7,j)=1-1/coeff(6,j);coeff(8,j)=coeff(4,j);coeff(10,j)=coeff(3,j)
   coeff(11,j)=.999d0;coeff(12,j)=.99d0*coeff(3,j);coeff(22,j)=-1e6;coeff(23,j)=1e-12
  enddo
 endif
 call initialize_column_context(depth)
 geometry%active_nodes=nodes;geometry%parameter_set_id=int(6600+nodes,int64)
 geometry%z=z;geometry%dz=dz;geometry%node_distance=disnod(1:nodes)
 call initialize_b110_default_mvg_parameters(hydraulic,coeff)
 call bind_b110_default_mvg_provider(provider,hydraulic,dt)
 if(nodes/=34)call provider%evaluate(head,theta,k,cap,dk)
 p%known=.true.;p%owner='SYNTHETIC_ACTUAL_REFERENCE_WARM_JOINT66'
 if(nodes==34)p%owner='ORIGINAL_WARM_STATE_VERIFICATION66_CHANGED_BOTTOM2'
 p%soil%known=.true.;p%soil%owner=p%owner
 p%surface_conductance=2;p%retention=0;p%seconds_per_time_unit=86400
 p%albedo=.2d0;p%emissivity=.95d0;p%sigma=5.670374419e-8_real64;p%air_contact_W_m2_K=1
 allocate(p%interior_conductance(nodes-1));p%interior_conductance=1
 allocate(p%soil%material(nodes))
 do j=1,nodes
  associate(m=>p%soil%material(j))
   m%soil%known=.true.;m%soil%owner=p%owner;m%soil%theta_r=coeff(1,j);m%soil%theta_s=coeff(2,j)
   m%soil%alpha=100*coeff(4,j);m%soil%n=coeff(6,j);m%soil%m=coeff(7,j);m%soil%psi0=0
   m%soil%rho=1000;m%soil%dz=dz(j)/100;m%soil%tm=273.15d0;m%soil%g=9.81d0
   m%soil%latent=333580;m%soil%water_cp=water_cp;m%soil%ice_cp=2100
   m%soil%background_capacity=background(j);m%soil%tmin=-20;m%soil%tmax=20
   m%gas_density=gas_rho;m%gas_cp=gas_cp;m%saturated_reference_known=.true.;m%saturated_reference=0
  end associate
 enddo
 p%surface%available=.true.;p%surface%owner=p%owner;p%surface%ice_cp=2100;p%surface%tmin=-20;p%surface%tmax=20
 initial%known=.true.;initial%owner=p%owner;initial%soil%known=.true.;initial%soil%owner=p%owner
 initial%soil%time=seed_clock;initial%soil%temperature=initial_t;initial%soil%theta=theta;initial%soil%water=10*dz*theta
 initial%surface%temperature_available=.false.;initial%surface%water%temperature=0
 call create_joint66(geometry,hydraulic,head,0d0,-200d0,p,initial,identity,thermal_id,soil_id,c,status)
 if(status/=J66_OK)then
  write(*,*)'JOINT66_CONSTRUCTOR_REFUSED',nodes,status;error stop 'joint context refused'
 endif
 call seed_joint66(c,s,status);if(status/=0)error stop 'joint seed refused'
 o=17+2*nodes;e=23+2*nodes;child_first=29+2*nodes
'''
changes=[]
def change(before,after,count=1):
 global suffix
 assert suffix.count(before)==count,(before,suffix.count(before),count)
 suffix=suffix.replace(before,after);changes.append(dict(before=before,after=after,count=count))
change('obs%heat%phase_status,obs%heat%soil_status,obs%heat%iterations,obs%heat%soil_calls','obs%heat%phase_status,obs%heat%soil_status,obs%heat%iterations,obs%heat%soil_calls,obs%packet_status')
change("  if(.not.ready)error stop 'accepted joint inspection refused'", "  if(.not.ready)error stop 'accepted joint inspection refused'\n  ! N34 warm-sky fixture: incoming LW is interval energy over the actual clock span.\n  if(nodes==34)f%longwave_down=p%sigma*(10d0+273.15d0)**4*p%seconds_per_time_unit*((clock+dt)-clock)")
change(' policy%water%head_abs_tolerance=', ' if(nodes==34)then\n  policy%water%compartment_balance_tolerance=1e-11_real64;policy%water%total_balance_tolerance=1e-11_real64\n endif\n policy%water%head_abs_tolerance=')
for before,after in [
 (' f%soil_heat=[0d0,0d0];f%soil_heat_known=[.true.,.true.]',' allocate(f%soil_heat(nodes),f%soil_heat_known(nodes),f%soil_source_temperature(nodes),f%soil_source_known(nodes), &\n  f%gas_source_temperature(nodes),f%gas_source_known(nodes))\n f%soil_heat=0;f%soil_heat_known=.true.'),
 ('f%soil_source_temperature=[10d0,10d0];f%soil_source_known=[.true.,.true.]','f%soil_source_temperature=10;f%soil_source_known=.true.'),
 ('f%gas_source_temperature=[10d0,10d0];f%gas_source_known=[.true.,.true.]','f%gas_source_temperature=10;f%gas_source_known=.true.'),
 (" write(u,'(a)')identity;write(u,'(a)')thermal_id;write(u,'(a)')soil_id"," write(u,'(a)')identity;write(u,'(a)')thermal_id;write(u,'(a)')soil_id\n write(u,*)'GRID',nodes"),
 (" do j=1,2\n  write(u,'(a,i0,8", " do j=1,nodes\n  write(u,'(a,i0,8"),
 ('1000d0,4180d0,1.2d0,1005d0','1000d0,water_cp,gas_rho,gas_cp'),
 ('f%rain=rain(i)','f%rain=rain(i)*rain_scale'),
 ('do j=1,12','do j=1,14'),
 ('before(21:26)','before(o:o+5)'),('before(27:32)','before(e:e+5)'),
 ('damaged(21:26)','damaged(o:o+5)'),('damaged(27:32)','damaged(e:e+5)'),
 ('damaged(21:22)','damaged(o:o+1)'),('damaged(17)','damaged(15+nodes)'),('damaged(33)','damaged(child_first)'),
 ]:
 count=suffix.count(before);assert count>0,before;change(before,after,count)
change("    end select\n    write(native_stem", "    case(13);damaged(14+2*nodes)=transfer(.9d0,damaged(14+2*nodes))\n    case(14);damaged(3)=int(nodes+1,int64)\n    end select\n    write(native_stem")
for label,form in [('H0','2(es46.35e4,1x)'),('W0','2(es46.35e4,1x)'),('T0','2(es46.35e4,1x)'),('H1','2(es46.35e4,1x)'),('W1','2(es46.35e4,1x)'),('T1','2(es46.35e4,1x)'),('WATER_FACE','3(es46.35e4,1x)'),('WATER_KMEAN','3(es46.35e4,1x)'),('WATER_GRADIENT','es46.35e4'),('NATIVE_LOCAL_WATER','2(es52.35e4,1x)'),('LOCAL_WATER','2(es52.35e4,1x)'),('WATER_COHERENCE','2(es52.35e4,1x)')]:
 precision='52' if 'es52' in form else '46';change("'(a,"+form+")')'"+label+" '","'(a,*(es"+precision+".35e4,1x))')'"+label+" '")
body=prefix+suffix
(ROOT/'tests/nomacro_science66/joint_driver66.f90').write_text(body)
(ROOT/'tests/nomacro_science66/DRIVER_DERIVATION_V1.json').write_text(json.dumps(dict(source=SOURCE,path=PATH,source_sha256=hashlib.sha256(raw).hexdigest(),prefix_replaced_by_explicit_generic_original_state_setup=True,replacements=changes,canonical_output_sha256=hashlib.sha256(body.encode()).hexdigest(),old_driver_unchanged=True,original_E13_emitters_reused=True,native_attempt_after_controls=14,physical_tests_not_yet_run=True),indent=2)+'\n')
print('Generic N1/N2/N4/original-state34 driver generated with14 full native controls; persist before execution')
