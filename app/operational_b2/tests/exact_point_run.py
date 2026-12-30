"""CURRENT raw-coordinate component plus existing mandatory FULL/legacy controls."""
import argparse
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args()
 here=Path(__file__).resolve().parent;source=(here/'warm_unponded_coupled_run.py').read_text()
 anchor="  warm.patch_pool(frozen/'mod_b2_surface_phase_pool.f90');warm.patch_callback(frozen/'mod_operational_b2_ground_callback.f90');warm.patch_shared(shared)"
 insert=anchor+"\n  load('exact_point',ROOT/app/'exact_point_coordinate_patch.py').patch_shared(shared)\n  z=shared.read_text();z=z.replace(' public::trial_b2_shared_surface_from_previous,certify_operational_shared_phase_point',' public::current_raw_point_consistent;public::trial_b2_shared_surface_from_previous,certify_operational_shared_phase_point',1);shared.write_text(z,newline=chr(10))"
 assert source.count(anchor)==1;source=source.replace(anchor,insert)
 # Test-only visibility of the private numerical-consistency predicate.
 ns={'__file__':str(here/'warm_unponded_coupled_run.py'),'__name__':'exact_point_harness'};exec(compile(source,str(here/'warm_unponded_coupled_run.py'),'exec'),ns)
 source='' # source already compiled above
 ns['COMBINED']+=CHECKS
 import sys
 sys.argv=[str(p.prog),str(a.out)];ns['main']()

CHECKS="""
 block
 use mod_operational_b2_ground_callback,only:prepare_operational_ground_context,select_operational_ground_mode
 use mod_b2_air_condensate_export,only:decode_b2_condensate_coordinate
 if(.not.y%operational_raw_point_available)error stop 'CURRENT produced raw point unavailable'
 r%air_phase_parameters=p;r%saturation_model=2;r%dew_model=1;r%air_condensate_export=.true.
 r%ground_phase_active=.true.;r%ground_temperature_c=g%water%temperature;r%ground_bare_soil=.false.
 allocate(r%operational_ground_context)
 call prepare_operational_ground_context(p,g,incoming,r%cover,r%seconds,r%hydraulic_capacity_mm, &
  r%root_donor_c(1),r%boesten_parameters,r%boesten_state,r%operational_ground_context,st,0d0,.true.,0d0,snapshot,.false.)
 if(st/=0)error stop 'CURRENT component context'
 call select_operational_ground_mode(r%operational_ground_context,y%operational_ground%coordinate_mode)
 if(.not.current_raw_point_consistent(r,y))error stop 'CURRENT raw physical-target consistency'
 call certify_operational_shared_phase_point(r,y,again)
 if(.not.again%produced.or..not.again%operational_raw_point_available)error stop 'mandatory CURRENT FULL certificate'
 if(any(transfer(y%operational_raw_point,[0_8],5)/=transfer(again%operational_raw_point,[0_8],5))) &
  error stop 'SAME-point raw coordinates moved'
 again=y;y%operational_raw_point_available=.false.
 if(current_raw_point_consistent(r,y))error stop 'missing raw metadata admitted'
 y=again
 r%lw_down=r%lw_down+1000
 call certify_operational_shared_phase_point(r,y,again)
 if(again%produced)error stop 'raw seed bypassed changed CURRENT native forcing gates'
 r%lw_down=r%lw_down-1000
 ! Retained actual Cat encoded tuple: numerical-coordinate test ONLY, not a
 ! manufactured physical admission or substitute for its native field run.
 y%operational_raw_point=transfer([int(z'C008C2C25DFBA968',8),int(z'C05457D1DE1EFB55',8), &
  int(z'4017580F1DC8751C',8),int(z'C05453BE9D6FD1DC',8),int(z'4007FA92D661EB22',8)],[0d0],5)
 y%operational_raw_point_available=.true.;y%operational_raw_point_dry_branch=2;y%operational_raw_point_air_branch=2
 y%operational_raw_point_topology=0;y%dry_condensation_branch=2;y%air_condensation_branch=2
 y%dry_phase_class=1;y%air_phase_class=1
 y%temperature(1)=y%operational_raw_point(1);y%temperature(3)=y%operational_raw_point(3)
 y%operational_ground%target_c=y%temperature(3);y%operational_ground%target_ice_fraction=0
 y%operational_ground%coordinate_mode=1
 call decode_b2_condensate_coordinate(p,y%operational_raw_point(2),y%temperature(2),drain,t0,st)
 if(st/=0)error stop 'actual Cat dry coordinate decode'
 call decode_b2_condensate_coordinate(p,y%operational_raw_point(4),y%temperature(4),drain,t0,st)
 if(st/=0)error stop 'actual Cat air coordinate decode'
 y%node_q=y%operational_raw_point(5)/1000d0
 if(.not.current_raw_point_consistent(r,y))error stop 'actual Cat numeric tuple consistency'
 ! Original native field replay separately proves DC-to-DB one-ULP drift.
 again=y;y%operational_raw_point_air_branch=1
 if(current_raw_point_consistent(r,y))error stop 'wrong raw branch metadata admitted'
 y=again;y%operational_raw_point_topology=1
 if(current_raw_point_consistent(r,y))error stop 'diagnostic topology raw point admitted'
 y=again;y%operational_raw_point(3)=y%operational_raw_point(3)+1
 if(current_raw_point_consistent(r,y))error stop 'inconsistent raw target admitted'
 y=again;y%operational_raw_point_available=.false.
 if(current_raw_point_consistent(r,y))error stop 'unavailable tuple admitted'
 y=again;y%operational_raw_point(4)=transfer(int(z'7FF8000000000000',8),0d0)
 if(current_raw_point_consistent(r,y))error stop 'nonfinite raw tuple admitted'
 print *, 'PASS_EXACT_CURRENT_POINT_FULL_AND_ACTUAL_CAT_NUMERICAL_TUPLE'
 end block
"""
if __name__=='__main__':main()
