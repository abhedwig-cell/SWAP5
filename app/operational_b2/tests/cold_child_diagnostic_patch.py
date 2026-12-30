"""Failure-only observations on an owned frozen Shared copy, no solver policy."""
from pathlib import Path


def once(s,old,new):
    assert s.count(old)==1,(old[:90],s.count(old));return s.replace(old,new,1)


def patch_shared(path):
    path=Path(path);s=path.read_text()
    s=once(s,'  integer::regime_reason\n',
        '  integer::regime_reason\n  real(real64)::diagnostic_raw_a(5,5)\n'
        '  real(real64)::diagnostic_probe_x(5),diagnostic_ground_x(3)\n'
        '  integer::diagnostic_probe_index\n  type(b2_surface_result_t)::diagnostic_full\n'
        '  integer::diagnostic_plus_status(5),diagnostic_minus_status(5)\n'
        '  logical::diagnostic_plus_same(5),diagnostic_minus_same(5)\n')
    at=s.index('  y=b2_surface_result_t()\n',s.index(' recursive subroutine trial_b2_shared_surface('))
    at+=len('  y=b2_surface_result_t()\n')
    s=s[:at]+'''  diagnostic_raw_a=0;diagnostic_ground_x=0;diagnostic_plus_status=-999;diagnostic_minus_status=-999
  diagnostic_plus_same=.false.;diagnostic_minus_same=.false.
'''+s[at:]
    s=once(s,'    if(.not.plus_same.and..not.minus_same)then\n',
        '''    diagnostic_plus_status(j)=plus%status;diagnostic_minus_status(j)=minus%status
    diagnostic_plus_same(j)=plus_same;diagnostic_minus_same(j)=minus_same
    if(j==3)diagnostic_ground_x=[x(3),xp(3),xm(3)]
    if(.not.plus_same.and..not.minus_same)then
''')
    s=once(s,'   a(:,6)=-base%residual\n',
        '   diagnostic_raw_a=a(:,1:5)\n   a(:,6)=-base%residual\n')
    s=once(s,'     y%status=B2_ENERGY_SOLVE;call failed(3);return\n',
        '''     write(6,*)'COLD_CHILD_SINGULAR_PIVOT k m pivot dry air',k,m,pivot,dry_branch,air_branch
     if(allocated(r%operational_ground_context))write(6,*)'COLD_CHILD_GROUND_CHART', &
      operational_ground_mode(r%operational_ground_context)
     write(6,*)'COLD_CHILD_POINT x T R rawDry_mm selectedEc0_mm',x,base%temperature,base%residual, &
      base%dry_potential_vapor_mm,merge(min(0d0,base%dry_potential_vapor_mm),0d0,dry_branch==2)
     write(6,*)'COLD_CHILD_FD_STATUS plus minus plusSame minusSame',diagnostic_plus_status, &
      diagnostic_minus_status,diagnostic_plus_same,diagnostic_minus_same
     do j=1,5
      write(6,*)'COLD_CHILD_RAW_JAC_ROW',j,diagnostic_raw_a(j,:)
      write(6,*)'COLD_CHILD_GAUSS_ROW',j,a(j,:)
     enddo
     if(allocated(r%operational_ground_context))then
      do diagnostic_probe_index=1,3
       diagnostic_probe_x=x;diagnostic_probe_x(3)=diagnostic_ground_x(diagnostic_probe_index)
       call evaluate(r,diagnostic_probe_x,diagnostic_full,root_environment,topology,dry_branch,air_branch, &
        transfer_geometry,transfer_query)
       write(6,*)'COLD_CHILD_FULL_PROBE index eta status available T chi Q vapor soil bare',diagnostic_probe_index, &
        diagnostic_probe_x(3),diagnostic_full%status,diagnostic_full%operational_ground%available, &
        diagnostic_full%operational_ground%target_c,diagnostic_full%operational_ground%target_ice_fraction, &
        diagnostic_full%operational_ground%heat_j_m2,diagnostic_full%operational_ground%vapor_mm, &
        diagnostic_full%operational_ground%soil_vapor_mm,diagnostic_full%operational_ground%bare_soil
       if(diagnostic_full%operational_ground%available)then
        write(6,*)'COLD_CHILD_FULL_STOCK m0 m1',diagnostic_full%operational_ground%phase%caloric%m0, &
         diagnostic_full%operational_ground%phase%caloric%m1
        write(6,*)'COLD_CHILD_FULL_PORTS sourceIn sourceOut', &
         diagnostic_full%operational_ground%phase%caloric%source_in,diagnostic_full%operational_ground%phase%caloric%source_out
        write(6,*)'COLD_CHILD_FULL_FORCING rain snow materialL materialI vapor infil exfil', &
         diagnostic_full%operational_ground%forcing%rain,diagnostic_full%operational_ground%forcing%snow, &
         diagnostic_full%operational_ground%forcing%material_liquid_in,diagnostic_full%operational_ground%forcing%material_ice_in, &
         diagnostic_full%operational_ground%forcing%vapor_export,diagnostic_full%operational_ground%forcing%infiltration, &
         diagnostic_full%operational_ground%forcing%exfiltration
        write(6,*)'COLD_CHILD_FULL_E13 admissible residual',diagnostic_full%operational_ground%phase%ledger%admissible, &
         diagnostic_full%operational_ground%phase%ledger%energy_residual
       endif
      enddo
     endif
     y%status=B2_ENERGY_SOLVE;call failed(3);return
''')
    for field in ['numerical_probe%wet%numerical_available','y%operational_wet%available']:
        old='   '+(' ' if field.startswith('y%') else '')+'if(.not.'+field+')return\n'
        # Indentation is inherited from the exact selected native stage.
        matches=[line for line in s.splitlines(keepends=True) if line.strip()=='if(.not.'+field+')return']
        if not matches:continue
        assert len(matches)==1,(field,len(matches));old=matches[0];indent=old[:len(old)-len(old.lstrip())]
        s=once(s,old,indent+'if(.not.'+field+')then\n'+indent+
            " write(6,*)'COLD_CHILD_WET_REFUSAL dry air rawGradient_mm selectedEc0_mm dryAllocation_mm', &\n"+
            indent+'  dry_branch,air_branch,dry_gradient*r%seconds,ec0*r%seconds,can%dry_condensation_mm\n'+indent+' return\n'+indent+'endif\n')
    path.write_text(s,newline='\n')
