"""Literal original28 derivative-plan values and raw frames for independent bounds."""
import sys
from run_science03 import REPO
from run_science03_cold_material import PREVIOUS
import run_science03_arrival28_diagnostic as base
import run_science03_refinement128_diagnostic as d
def shadow():
    text=base.shadow();a=text.index('  subroutine prepare_birth_derivative_plan(');z=text.index('  subroutine prepare_birth_reference_plan(',a)
    head,body,tail=text[:a],text[a:z],text[z:]
    marker='      do k=1,n';assert body.count(marker)==1
    body=body.replace(marker,"      write(0,*)'SLOPE28_CONFIG ',alpha,normal,Cbase,context%initial_birth_amplitude,h%activation_begin_day(node),n\n"+marker)
    marker='        associate(f=>h%frames(i))';assert body.count(marker)==1
    body=body.replace(marker,marker+"\n          write(0,*)'SLOPE28_FRAME ',k,i,f%begin_day,f%end_day,f%theta_begin,f%theta_end, &\n            f%wet_upper_begin_cm(1),f%wet_upper_end_cm(1),cfg%theta_s(node)")
    marker='          if(width==0)cycle';assert body.count(marker)==1
    body=body.replace(marker,"          do j=1,size(cfg%source_nodes)\n            write(0,*)'SLOPE28_ROOT ',k,j,context%birth_amplitude(j,k),context%birth_age(j,k)\n          enddo\n"+marker)
    marker='          context%birth_slope_upper(i)=value';assert body.count(marker)==1
    body=body.replace(marker,marker+"\n          write(0,*)'SLOPE28_VALUE ',k,i,value,qa,qb,post,margin,report%work_used")
    return head+body+tail
if __name__=='__main__':
    root=PREVIOUS.parent;d.CACHE=root/'clock-prefix-runtime';d.ORIGINAL=root/'clock-prefix-runtime-trajectory'
    d.RAW=root/'arrival28-slope-contract';d.RAW.mkdir(exist_ok=True);d.STEP=28;d.TRACE_PROVIDER=True
    d.GROW=base.LABEL;d.growing=shadow;d.EXTRA_SHADOWS={base.LOCATION:base.location};d.run(sys.argv[1])
