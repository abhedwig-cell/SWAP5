"""Read-only actual full/half event ledgers and published helper bounds, fixed private28."""
import json,sys
from pathlib import Path
from run_science03 import REPO
from run_science03_cold_material import PREVIOUS
import run_science03_refinement128_private_diagnostic as d
ROOT=PREVIOUS.parent;ARRIVAL='src/process/macropore/mod_macropore_arrival_source.f90';RUNTIME='src/runtime/mod_macropore_single_column_runtime.f90'
def load(p):return json.loads(Path(p).read_text())
def arrival(opt):
    b=load(ROOT/'arrival-group-fixed'/(opt+'-dependency-build.json'));e=next(e for e in b['objects'] if e['original_source']==ARRIVAL)
    text=Path(e['source']).read_text(encoding='utf-8');a=text.index('  subroutine try_group_birth_derivative_plan(');z=text.index('  subroutine prepare_birth_derivative_plan(',a)
    head,body,tail=text[:a],text[a:z],text[z:]
    marker='    context%past_slope_ready=.false.';assert body.count(marker)==1
    body=body.replace(marker,marker+"\n    write(0,*)'GROUP_LIVE_BEGIN ',report%work_used,limit,n")
    marker='      allocate(upper(size(h%frames)));upper=0';assert body.count(marker)==1
    body=body.replace(marker,"      write(0,*)'SLOPE28_CONFIG ',real(alpha,real64),normal64,Cbase64,context%initial_birth_amplitude, &\n        h%activation_begin_day(node),n\n"+marker)
    marker='        associate(f=>h%frames(i))';assert body.count(marker)==1
    body=body.replace(marker,marker+"\n          write(0,*)'SLOPE28_FRAME ',k,i,f%begin_day,f%end_day,f%theta_begin,f%theta_end, &\n            f%wet_upper_begin_cm(1),f%wet_upper_end_cm(1),cfg%theta_s(node)\n          do j=1,size(cfg%source_nodes)\n            write(0,*)'SLOPE28_ROOT ',k,j,context%birth_amplitude(j,k),context%birth_age(j,k)\n          enddo")
    marker='            upper(i)=nearest(real(value,real64),1d0)';assert body.count(marker)==1
    body=body.replace(marker,marker+"\n            write(0,*)'GROUP_LIVE_RAW ',k,upper(i)")
    marker='    context%past_slope_ready=.true.;supported=.true.';assert body.count(marker)==1
    body=body.replace(marker,marker+"\n    write(0,*)'GROUP_LIVE_END ',report%work_used,limit,supported\n    do k=1,n\n      write(0,*)'GROUP_LIVE_SUFFIX ',k,context%birth_slope_upper(context%birth_frames(k))\n    enddo")
    return head+body+tail
def runtime():
    text=(REPO/RUNTIME).read_text(encoding='utf-8')
    for marker in ('    result%final_relative_exchange_change=0;result%status=MACRO_RUNTIME_CONVERGED',
        "              result%material_failure_stage='arrival-composition';result%status=MACRO_RUNTIME_CONVERGED"):
        assert text.count(marker)==1
        text=text.replace(marker,marker+"\n    write(0,*)'REFINE128_PHYSICAL ',accepted%material_history%accepted_day,dt,result%material_work_used, &\n      result%material_rate_error_cm_per_day,result%material_maximum_compartment_residual_cm,result%material_inventory_residual_cm")
    return text
if __name__=='__main__':
    opt=sys.argv[1];prior=ROOT/'arrival-group-fixed-probe';r=load(prior/(opt+'-result.json'));caller=r['caller']
    for key in ('source','source_sha256','object','object_sha256'):r[key]=caller[key]
    for p in (prior/(opt+'-result.json'),Path(r['folder'])/'result.json'):p.write_text(json.dumps(r,indent=2)+'\n')
    d.PRIOR=prior;d.FRESH_ABI=True;d.RAW=ROOT/'arrival-group-live';d.RAW.mkdir(exist_ok=True)
    d.EXTRA_SHADOWS={ARRIVAL:lambda:arrival(opt),RUNTIME:runtime};d.run(opt)
