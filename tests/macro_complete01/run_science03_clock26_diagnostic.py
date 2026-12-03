"""One original26 paid immutable/current derivative-preparation discriminator."""
import sys
from run_science03_cold_material import PREVIOUS
import run_science03_refinement128_diagnostic as driver
base_growing=driver.growing
def growing():
    text=base_growing()
    a=text.index('    subroutine coarse_clock_derivative(');z=text.index('    logical function coarse_whole_Darcy',a)
    head,body,tail=text[:a],text[a:z],text[z:]
    marker=next(l for l in body.splitlines() if l.startswith('      integer::scan0,idx0,id0'));assert body.count(marker)==1
    body=body.replace(marker,marker+'\n      integer::clock_start,past_end\n      real(real128)::past_accum')
    marker='      upper=0;ok=.false.;accum=0;earliest=huge(1d0);found=.false.';assert body.count(marker)==1
    body=body.replace(marker,marker+'\n      clock_start=result%work_used;past_end=clock_start;past_accum=0')
    marker='          if(present(frame_indices))idx0=frame_indices(scan0)';assert body.count(marker)==1
    body=body.replace(marker,marker+'\n          if(idx0==last)then\n            past_end=result%work_used;past_accum=accum\n          endif')
    marker='      upper=nearest(real(accum,real64),1d0);ok=ieee_is_finite(upper)';assert body.count(marker)==1
    body=body.replace(marker,marker+'''\n      write(error_unit,'(A,2ES27.17,5I10,3ES48.33)')'CLOCK26_DERIV ',begin,now,node,scan_count,clock_start,past_end, &
        result%work_used,past_accum,accum,real(upper,real128)''')
    text=head+body+tail
    marker='            if(old_enclosed)old_support_done=.true.';assert text.count(marker)==1
    text=text.replace(marker,marker+"\n            write(error_unit,*)'CLOCK26_OLD_BOX ',old_enclosed,result%work_used,result%past_excess_cm_per_day,result%rate_cache_error_cm_per_day")
    marker='          if(result%status==2)return\n        endif\n        if(query_clock_bound_valid.or.young_boxed)then';assert text.count(marker)==1
    text=text.replace(marker,"          write(error_unit,*)'CLOCK26_YOUNG_BOX ',young_boxed,result%work_used,young_midpoint,young_allowance\n"+marker)
    return text
if __name__=='__main__':
    root=PREVIOUS.parent;driver.CACHE=root/'bounded-runtime';driver.ORIGINAL=root/'bounded-runtime-trajectory'
    driver.STEP=26;driver.CAPTURE_CONTEXT=True;driver.TRACE_PROVIDER=True;driver.CAPTURE_BUILDER=True
    driver.RAW=root/'clock26-diagnostic';driver.RAW.mkdir(exist_ok=True);driver.growing=growing;driver.run(sys.argv[1])
