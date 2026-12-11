"""Small real constructor/seed/stock/native interface feedback, no trial claim."""
import hashlib,json

def source(contract):
 case=contract['cases'][0];p=case['material'][0];initial=case['initial_soil'];surface=contract['initial_surface'];at=contract['atmosphere_parameters']
 identity=hashlib.sha256(json.dumps(dict(contract=contract,case=case,role='INTERFACE63_ONLY'),sort_keys=True).encode()).hexdigest()
 child=hashlib.sha256((identity+':actual62child').encode()).hexdigest()
 lines=['program interface63','use iso_fortran_env,only:real64,real128,int64','use mod_surface_gas_energy63','implicit none',
 'type(surface_gas63_parameters_t)::p,badp','type(surface_gas63_initial_t)::initial','type(surface_gas63_context_t)::c,badc',
 'type(surface_gas63_state_t)::s,scratch','integer(int64),allocatable::before(:),after(:),bad(:)',
 'integer::status,k,u,j','real(real64)::clock','integer(int64)::generation','logical::ready','real(real64),allocatable::t(:),mass(:),theta(:)',
 'real(real128)::origins(3),exterior(3)', 'type(open_water33_state_t)::unused_surface']
 # The public surface state type is used through the explicit E33 adapter.
 lines.insert(3,'use mod_open_water_phase33,only:open_water33_state_t')
 lines+=['p%known=.true.;p%owner="REAL_CONSTRUCTOR_NATIVE_INTERFACE63"','p%soil%known=.true.;p%soil%owner=p%owner','allocate(p%soil%material(1),p%interior_conductance(0))','p%soil%material(1)%soil%known=.true.;p%soil%material(1)%soil%owner=p%owner']
 def real(x):return repr(float(x))+'_real64'
 for key in ['theta_r','theta_s','alpha','n','m','rho','dz','tm','g','latent','water_cp','ice_cp','background_capacity','tmin','tmax']:lines.append('p%soil%material(1)%soil%'+key+'='+real(p[key]))
 lines+=['p%soil%material(1)%soil%psi0=0','p%soil%material(1)%gas_density='+real(p['rho_g']),'p%soil%material(1)%gas_cp='+real(p['gas_cp']),'p%soil%material(1)%saturated_reference_known=.true.','p%soil%material(1)%saturated_reference=0']
 for key,value in dict(surface_conductance=contract['surface_conductance_W_m2_K'],retention=contract['retention'],albedo=at['albedo'],emissivity=at['emissivity'],sigma=at['sigma_W_m2_K4'],air_contact_W_m2_K=at['air_contact_J_m2_K']/10.,seconds_per_time_unit=contract['time_unit_seconds']).items():lines.append('p%'+key+'='+real(value))
 lines+=['p%surface%available=.true.;p%surface%owner=p%owner']
 for key in ['ice_cp','tmin','tmax']:lines.append('p%surface%'+key+'='+real(p[key]))
 lines+=['initial%known=.true.;initial%owner=p%owner','initial%soil%known=.true.;initial%soil%owner=p%owner','initial%soil%time='+real(initial['time']),'allocate(initial%soil%water(1),initial%soil%theta(1),initial%soil%temperature(1))','initial%soil%water(1)='+real(initial['total_water_kg_m2'][0]),'initial%soil%temperature(1)='+real(initial['temperature_C'][0]),'initial%soil%theta(1)=initial%soil%water(1)/(p%soil%material(1)%soil%rho*p%soil%material(1)%soil%dz)','initial%surface%temperature_available=.true.']
 for key,field in [('liquid','liquid'),('ice','ice'),('temperature_C','temperature')]:lines.append('initial%surface%water%'+field+'='+real(surface[key]))
 lines+=[f'call create_surface_gas63(p,initial,"{identity}","{child}",c,status)','if(status/=0)error stop "actual constructor refused"','call seed_surface_gas63(c,s,status)','if(status/=0)error stop "actual seed refused"','call export_surface_gas63(c,s,before,status)','if(status/=0.or.size(before)/=61)error stop "actual complete seed native refused"','call save("initial.bin",before)',
 'call inspect_surface_gas63(c,s,ready,generation,clock,unused_surface,t,mass,theta,origins,exterior)','if(.not.ready.or.generation/=0.or.any(exterior/=0))error stop "actual initial state inspection refused"','open(newunit=u,file="initial-stocks.txt",status="replace")','write(u,*)origins;write(u,*)exterior;write(u,*)t,mass,theta;close(u)',
 'call seed_surface_gas63(c,s,status)','if(status==0)error stop "accepted state reseeded"','call export_surface_gas63(c,s,after,status)','if(status/=0.or.any(after/=before))error stop "reseed mutated accepted state"','call save("after-reseed.bin",after)',
 'call import_surface_gas63(c,before,scratch,status)','if(status/=0)error stop "own complete cold import refused"','call export_surface_gas63(c,scratch,after,status)','if(status/=0.or.any(after/=before))error stop "own complete cold changed words"','call save("own-cold.bin",after)',
 'do j=1,3',' bad=before',' if(j==1)bad(3)=2',' if(j==2)bad(22:23)=transfer(1._real128,bad(22:23))',' if(j==3)bad(55)=transfer(.99_real64,bad(55))',' call import_surface_gas63(c,bad,s,status)',' if(status==0)error stop "malformed complete parent accepted"',' call export_surface_gas63(c,s,after,k)',' if(k/=0.or.any(after/=before))error stop "malformed import partially published"',' call save("after-bad-"//achar(48+j)//".bin",after)',' call save("bad-"//achar(48+j)//".bin",bad)','enddo',
 'badp=p;badp%known=.false.',f'call create_surface_gas63(badp,initial,"{identity}","{child}",badc,status)','if(status==0)error stop "unknown properties accepted"','write(*,*)"REAL_CONSTRUCTOR_STOCK_COLD_AND_THREE_ATOMIC_NATIVE_REFUSALS_PASS"','contains',
 'subroutine save(name,words)','character(*),intent(in)::name','integer(int64),intent(in)::words(:)','integer::unit','open(newunit=unit,file=name,status="replace",access="stream",form="unformatted")','write(unit)words;close(unit)','end subroutine','end program']
 return '\n'.join(lines)+'\n'
