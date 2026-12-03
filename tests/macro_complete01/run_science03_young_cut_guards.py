"""Verbatim tight-young helper guards, including a full-positive discriminator."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
from run_science03_old_enclosure_guards import program as old_program
ROOT=PREVIOUS.parent;RAW=ROOT/'young-cut-guards';RAW.mkdir(exist_ok=True)
def program():
    x=old_program();x=x.replace('real(real64)::dt,old_begin','real(real64)::speed,base,reference_allowance,midpoint,error\n    real(real128)::edgeE,edgeP,edgeR,edgeD\n    logical::full_support,boxed\n    real(real64)::dt,old_begin')
    a=x.index('    dt=parameters(4)-parameters(3)');z=x.index("    write(*,*)'OLD_ENCLOSURE_GUARD",a)
    x=x[:a]+'''    dt=parameters(4)-parameters(3);speed=parameters(20);base=parameters(14);reference_allowance=parameters(19)
    call certify_old_by_clock(certified)
    if(.not.global_old_ready)error stop 'supported original clock'
    result%rate_cache_error_cm_per_day=0
    select case(case_id)
    case(2);global_old_clock=ieee_value(0d0,ieee_quiet_nan)
    case(3);global_old_clock=-1
    case(4);reference_allowance=-1
    case(5);reference_allowance=ieee_value(0d0,ieee_quiet_nan)
    case(6);dt=0
    case(7);speed=0
    case(8);base=0
    case(9);Dcoef=0
    case(10);A=0
    case(11);d=1d-16
    case(12);alpha=0
    case(13);limit=result%work_used
    case(14);result%rate_cache_error_cm_per_day=3d-15/dt
    case(15);flux_weights(nq)=-1
    case(16);flux_nodes(nq)=1
    case(17);global_old_clock=1d30
    case(18);alpha=1.1d0
    case(19);reference_allowance=d*2
    case(20);Dcoef=Dcoef*1d-5
    case(21);Dcoef=Dcoef*2
    case(22:24)
      eps=real(epsilon(1d0),real128);edgeR=sqrt(real(dt,real128))
      edgeE=max(8.e-15_real128,real(reference_allowance,real128))+2._real128*real(global_old_clock,real128)* &
        8._real128*eps*max(1._real128,abs(real(now,real128)))+256._real128*eps*(abs(real(Tcurrent,real128))+8.e-15_real128)
      edgeP=real(A,real128)*(real(d,real128)-edgeE)**real(alpha,real128)
      edgeD=edgeP/(2._real128*edgeR*(real(base,real128)+real(speed,real128)*real(dt,real128)))
      Dcoef=real(edgeD,real64)
      if(case_id==23)Dcoef=Dcoef*(1-1d-7)
      if(case_id==24)Dcoef=Dcoef*(1+1d-7)
    end select
    call enclose_current_young_cut(global_old_clock,reference_allowance,midpoint,error,full_support,boxed)
    write(*,*)'YOUNG_CUT_GUARD ',case_id,boxed,full_support,midpoint,error,result%work_used,result%status
    if(case_id==1.or.case_id>=20)then
      write(*,'(A,I4,*(ES27.17,1X))')'YOUNG_CUT_BOUNDARY ',case_id,global_old_clock,dt,Dcoef,A,d,alpha,base,speed,Tcurrent,reference_allowance
      if(.not.boxed.or.midpoint<=0.or.error<=0)error stop 'positive enclosure'
      if((case_id==21.or.case_id==22.or.case_id==24).and.full_support)error stop 'partial or uncertain cut called full'
      if((case_id==1.or.case_id==20.or.case_id==23).and..not.full_support)error stop 'full positive support lost'
    else
      if(boxed.or.full_support.or.midpoint/=0.or.error/=0)error stop 'invalid proof published'
    endif
    if(case_id==13.and.(result%status/=2.or.result%work_used/=limit+1))error stop 'paid exhausted helper'
    ! Restore module-level quadrature before the next component case.
    if(case_id==15)flux_weights(nq)=flux_weights(1)
    if(case_id==16)flux_nodes(nq)=-flux_nodes(1)
'''+x[z:]
    a=x.index("    write(*,*)'OLD_ENCLOSURE_GUARD");z=x.index('  contains',a);x=x[:a]+x[z:]
    marker='    subroutine try_all_old_enclosures';assert x.count(marker)==1
    x=x.replace(marker,(REPO/'tests/macro_complete01/science03_refinement21_cut_enclosure.inc').read_text()+'\n'+marker,1)
    x=x.replace('do i=1,15','do i=1,24');return x
def run(opt,expect_failure):
    b=json.loads((ROOT/'bounded-policy'/(opt+'-dependency-build.json')).read_text());entries=b['objects'];ch=sha(COMPILER)
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-young-cut-guards-{number:03d}';worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h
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
        trial=trial,owner_sha256=sha(owner),parameters_sha256=sha(params),helper_sha256=sha(REPO/'tests/macro_complete01/science03_refinement21_cut_enclosure.inc'))
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    if expect_failure:
        assert trial['returncode']!=0 and 'full positive support lost' in trial['stderr'],trial
        r['expected_full_support_diagnostic_failure']=True
    else:assert trial['returncode']==0,trial
    for p in (dest/'result.json',RAW/(opt+('-negative-result.json' if expect_failure else '-result.json'))):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'FULL_SUPPORT_NEGATIVE_REPRODUCED' if expect_failure else '24_YOUNG_CUT_GUARDS_PASS',trial['stdout'][-360:],flush=True)
if __name__=='__main__':run(sys.argv[1],len(sys.argv)>2 and sys.argv[2]=='negative')
