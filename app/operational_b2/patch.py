"""Pinned opt-in source seam; applies only to owned original-source copies."""
from pathlib import Path

def replace_once(text, old, new):
    assert text.count(old)==1,(old[:90],text.count(old));return text.replace(old,new)

def patch_original(folder):
    folder=Path(folder)
    from thermal_patch import generate
    generate(folder,folder)
    from capacity_patch import generate as generate_capacity
    generate_capacity(folder/'boundtop.f90',folder/'boundtop.f90')
    from mfp_patch import apply as apply_mfp
    apply_mfp(folder/'RWU_micro.f90',folder)
    p=folder/'MOD_meteo.f90';s=p.read_text(errors='replace')
    s=replace_once(s,'use atmosphere_interface,  only: tav, rad, grai',
        'use mod_operational_b2_boundary, only: operational_b2_enabled\nuse atmosphere_interface,  only: tav, rad, grai')
    s=replace_once(s,'         call ETpot\n','         if (.not.operational_b2_enabled()) call ETpot\n')
    # B2 publishes its own native boundary demand and Boesten carry. The old
    # reduction routine also resets carry under ponding even for SWREDU=0.
    s=replace_once(s,'      call reduceva (nraidt)\n',
        '      if (.not.operational_b2_enabled()) call reduceva (nraidt)\n')
    # Detailed-meteo's legacy snow omission must not erase the accepted PW31
    # projection. ON-mode has its own single phase owner; OFF stays literal.
    s=replace_once(s,'         ssnow = 0.d0\n',
        '         if (.not.operational_b2_enabled()) ssnow = 0.d0\n')
    s=replace_once(s,'      use plant_interface, only: sw_inter\n',
        '      use plant_interface, only: sw_inter,dt_interc_event\n')
    s=replace_once(s,'      ! interception storage\n',
        '      ! Opt-in trial is evaluated after native dt selection, also on retries.\n'
        '      if (operational_b2_enabled()) then\n'
        '         dt_interc_event=1d0 ! Exact analytic allocation needs no Rutter event split.\n'
        '         return\n'
        '      endif\n\n      ! interception storage\n')
    p.write_text(s,newline='\n')
    p=folder/'swap.f90';s=p.read_text(errors='replace')
    s=replace_once(s,'use MOD_meteo,           only: meteo, interception_daily, peva, empreva, epond\n',
        'use MOD_meteo,           only: meteo, interception_daily, peva, empreva, epond\n'
        'use mod_operational_b2_boundary,only:operational_b2_enabled\n')
    s=replace_once(s,'      if (swsnow == 1 .AND. flDayStart) call Snow(2, tsoil(1), tav, epond, peva, empreva)\n',
        '      if (swsnow == 1 .AND. flDayStart.and..not.operational_b2_enabled()) &\n'
        '         call Snow(2, tsoil(1), tav, epond, peva, empreva)\n')
    s=replace_once(s,'         fldtreduce = .FALSE.\n','         fldtreduce = .FALSE.\n\n'
        '         ! Local boundary trial only; this calls neither HeadCalc nor heat.\n'
        '         call operational_b2_apply_trial()\n')
    s=replace_once(s,'         if (.NOT.fldecdt) call SoilWater(2)\n',
        '         if (.NOT.fldecdt) call operational_b2_native_water()\n'
        '         if (.not.fldecdt) then\n'
        '            call operational_b2_check_water(fldtreduce)\n'
        '            if (fldtreduce) call SoilWaterStateVar(2)\n'
        '         endif\n')
    s=replace_once(s,'      call integral(3)\n','      call operational_b2_accept_water()\n      call integral(3)\n')
    s=replace_once(s,'      call TimeControl(3)\n','      call TimeControl(3)\n      call operational_b2_daily_clock()\n'
        '      call operational_b2_reconcile_capacity()\n')
    s=replace_once(s,'         call integral (4)\n','         call integral (4)\n         call operational_b2_daily_emit()\n')
    s=replace_once(s,'      if (swhea > 0) call SoilTemperature(2)\n',
        '      if (swhea > 0) call operational_b2_soil_temperature()\n')
    p.write_text(s,newline='\n')
    p=folder/'integral.f90';s=p.read_text(errors='replace')
    assert s.startswith('module MOD_integral\n')
    s=s.replace('module MOD_integral\n',
        'module MOD_integral\n   use mod_operational_b2_boundary,only:operational_b2_enabled\n',1)
    assert s.count('if (swsnow == 1) then')==3
    s=s.replace('if (swsnow == 1) then','if (swsnow == 1.or.operational_b2_enabled()) then')
    s=replace_once(s,'      iintc  = iintc + siccaploss\n      caintc = caintc + siccaploss\n      isintc = isintc - siccaploss\n      siccaploss = 0.d0\n',
        '      if (operational_b2_enabled()) then\n'
        '         call operational_b2_capacity_change(isintc)\n'
        '      else\n'
        '         iintc  = iintc + siccaploss\n'
        '         caintc = caintc + siccaploss\n'
        '         isintc = isintc - siccaploss\n'
        '         siccaploss = 0.d0\n'
        '      endif\n')
    p.write_text(s,newline='\n')

def patch_shared(path):
    p=Path(path);s=p.read_text()
    s=replace_once(s,' type,public::b2_surface_request_t\n',
        ' abstract interface\n'
        '  subroutine operational_root_query_t(potential,sink,total,status)\n'
        '   import real64\n'
        '   real(real64),intent(in)::potential\n'
        '   real(real64),allocatable,intent(out)::sink(:)\n'
        '   real(real64),intent(out)::total\n'
        '   integer,intent(out)::status\n'
        '  end subroutine\n'
        ' end interface\n'
        ' type,public::b2_surface_request_t\n'
        '  procedure(operational_root_query_t),pointer,nopass::operational_root_query=>null()\n')
    s=replace_once(s,'   if(allocated(r%root_configuration))then\n',
        '   if(associated(r%operational_root_query))then\n'
        '    call r%operational_root_query(rr%potential_transpiration,root%root_extraction_sink,root%actual_uptake_total,root_status)\n'
        '    if(root_status/=0)return\n'
        '   elseif(allocated(r%root_configuration))then\n') if s.count('   if(allocated(r%root_configuration))then\n')==1 else _patch_root_sites(s)
    p.write_text(s,newline='\n')

def _patch_root_sites(s):
    # Distinct operational callback at actual evaluation and validation probe.
    anchor='   if(allocated(r%root_configuration))then\n'
    first=s.index(anchor,s.index('rr=r%root_request;'))
    s=s[:first]+s[first:].replace(anchor,
        '   if(associated(r%operational_root_query))then\n'
        '    call r%operational_root_query(rr%potential_transpiration,root%root_extraction_sink,root%actual_uptake_total,root_status)\n'
        '    if(root_status/=0)return\n'
        '   elseif(allocated(r%root_configuration))then\n',1)
    anchor='   if(allocated(r%root_configuration))then\n'
    first=s.index(anchor,s.index('probe=r%root_request;'))
    s=s[:first]+s[first:].replace(anchor,
        '   if(associated(r%operational_root_query))then\n'
        '    call r%operational_root_query(probe%potential_transpiration,probe_flux%root_extraction_sink,probe_flux%actual_uptake_total,root_status)\n'
        '    if(root_status/=0)return\n'
        '   elseif(allocated(r%root_configuration))then\n',1)
    return s
