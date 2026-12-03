"""Verbatim all-old helper: strict inherited/family/budget/no-partial-publication guards."""
import json,re,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'old-enclosure-guards';RAW.mkdir(exist_ok=True)
def program():
    x=(REPO/'tests/macro_complete01/science03_refinement128_guards.f90').read_text()
    x=x.replace('  implicit none\ncontains','  implicit none\n  real(real64),allocatable::flux_nodes(:),flux_weights(:)\n  integer::nq\ncontains',1)
    x=x.replace('    real(real128)::eps,geom','    real(real128)::eps,geom\n    real(real64)::dt,old_begin,old_end,old_wet_end,old_tau,old_speed,saved_error')
    a=x.index('    select case(case_id)');z=x.index("    write(*,*)'REFINE128_CERT_GUARD",a)
    x=x[:a]+'''    dt=parameters(4)-parameters(3)
    call certify_old_by_clock(certified)
    if(.not.global_old_ready)error stop 'supported original clock'
    result%initial_excess_cm_per_day=-9;result%past_excess_cm_per_day=-7
    result%rate_cache_error_cm_per_day=0;result%past_support_max_integrated=.false.
    select case(case_id)
    case(2);global_old_ready=.false.
    case(3);clock%error_allowance=-1
    case(4);clock%error_allowance=3d-15
    case(5);Dcoef=Dcoef*1d-5
    case(6);alpha=0
    case(7);now=candidate%material_history%frames(frame_indices(size(frame_indices)-1))%end_day
    case(8);limit=result%work_used
    case(9);result%rate_cache_error_cm_per_day=3d-15/dt
    case(10);global_old_clock=ieee_value(0d0,ieee_quiet_nan)
    case(11);global_old_clock=-1
    case(12);Dcoef=ieee_value(0d0,ieee_quiet_nan)
    case(13);dt=.01d0
    case(14);candidate%material_history%frames(frame_indices(2))%wet_upper_end_cm(1)= &
      candidate%material_history%frames(frame_indices(2))%wet_upper_begin_cm(1)-1d-5
    case(15);clock%error_allowance=ieee_value(0d0,ieee_quiet_nan)
    end select
    saved_error=result%rate_cache_error_cm_per_day
    call try_all_old_enclosures(certified)
    if(case_id==1)then
      if(.not.certified.or.result%initial_excess_cm_per_day/=0.or.result%past_excess_cm_per_day<=0.or. &
         .not.result%past_support_max_integrated)error stop 'complete original positive enclosure'
    else
      if(certified.or.result%initial_excess_cm_per_day/=-9.or.result%past_excess_cm_per_day/=-7.or. &
         result%rate_cache_error_cm_per_day/=saved_error.or.result%past_support_max_integrated)error stop 'partial source published'
    endif
    if(case_id==8.and.(result%status/=2.or.result%work_used/=limit+1))error stop 'charged exhausted helper'
'''+x[z:]
    x=x.replace("'REFINE128_CERT_GUARD '","'OLD_ENCLOSURE_GUARD '")
    x=x.replace('    ! CERTIFICATE_INSERT','    ! CERTIFICATE_INSERT\n    ! OLD_INSERT\n    ! RATIO_INSERT\n    ! EXCESS_INSERT')
    original=(REPO/'src/process/macropore/mod_macropore_growing_history_exchange.f90').read_text(encoding='utf-8')
    def fragment(a,z):return original[original.index(a):original.index(z,original.index(a))]
    fragments=dict(CERTIFICATE=(REPO/'tests/macro_complete01/science03_refinement128_old_certificate.inc').read_text(),
        OLD=(REPO/'tests/macro_complete01/science03_old_enclosure.inc').read_text(),
        RATIO=fragment('    logical function coarse_whole_Darcy','    function old_G'),
        EXCESS=fragment('    subroutine enclose_old_excess','    subroutine coarse_clock_derivative'),
        COARSE=fragment('    subroutine coarse_clock_derivative','    logical function coarse_whole_Darcy'),
        SHAPE=fragment('    subroutine source_clock_shape_bounds','    subroutine diagnose_young_bound'))
    for label,body in fragments.items():x=x.replace('    ! '+label+'_INSERT',body)
    a=x.index('program science03_refinement128_guards');main=x[a:]
    main=re.sub(r'\bnq\b','nsource',main)
    main=main.replace('  close(u)','  read(u,*)nq;allocate(flux_nodes(nq),flux_weights(nq))\n  do i=1,nq\n    read(u,*)flux_nodes(i),flux_weights(i)\n  enddo\n  close(u)',1)
    main=main.replace('do i=1,14','do i=1,15')
    return x[:a]+main
def run(opt):
    b=json.loads((ROOT/'old-enclosure-cache'/(opt+'-dependency-build.json')).read_text());entries=b['objects'];ch=sha(COMPILER)
    worker=Path(RES[opt]['path'])/'worker-science03-old-enclosure-guards';worker.mkdir();dest=RAW/(opt+'-001');dest.mkdir()
    for e in entries:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
    src=worker/'guards.f90';src.write_text(program(),encoding='utf-8');obj=worker/'guards.o';exe=worker/'guards.exe';rsp=worker/'link.rsp'
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+b['worker'],'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
    r=dict(build=b,folder=str(dest),source=str(src),source_sha256=sha(src),compile=cr)
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');assert cr['returncode']==0,cr
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe])+'\n')
    link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    diag=json.loads((ROOT/'refinement21-half-reference-diagnostic'/(opt+'-result.json')).read_text());folder=Path(diag['folder'])
    owner=next(folder.glob('point-15145-*.macro.bin'));params=owner.with_name(owner.name.replace('.macro.bin','.parameters.txt'))
    inp=ROOT/'incremental-integrated20'/(opt+'-input.txt');trial=command([exe,inp,owner,params],dest)
    r.update(object=str(obj),object_sha256=sha(obj),link=link,link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe),
        owner_sha256=sha(owner),parameters_sha256=sha(params),trial=trial,verbatim_helper_sha256=sha(REPO/'tests/macro_complete01/science03_old_enclosure.inc'))
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');assert trial['returncode']==0,trial
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,trial['stdout'],flush=True)
if __name__=='__main__':run(sys.argv[1])
