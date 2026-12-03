"""Read-only source/proposal cost and literal candidate capture at true step18."""
import json,shutil,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'refinement128-diagnostic';RAW.mkdir(exist_ok=True)
CACHE=None
ORIGINAL=ROOT/'refinement128'
STEP=18
SOURCE_PATH=None
CAPTURE_CONTEXT=False
TRACE_PROVIDER=False
CAPTURE_BUILDER=False
EXPECT_REJECT=True
EXTRA_SHADOWS={}
GROW='src/process/macropore/mod_macropore_growing_history_exchange.f90'
PROVIDER='src/runtime/mod_macropore_pooled_material_provider.f90'

def growing():
    text=Path(SOURCE_PATH or REPO/GROW).read_text(encoding='utf-8');marker="        result%failure_stage='young-cut'";assert text.count(marker)==1
    text=text.replace(marker,'''        call capture_point()
        write(error_unit,*)'REFINE128_YOUNG ',paid_prefix,result%work_used,limit,query_clock_bound_valid, &
          query_clock_bound,Lmax,reference_error,result%old_darcy_margin,result%cut_derivative_margin
'''+marker)
    marker='    subroutine source_clock_shape_bounds';assert text.count(marker)>=1
    helper='''    subroutine capture_point()
      use,intrinsic::iso_fortran_env,only:int64
      use mod_macropore_material_codec,only:encode_macropore_material_words
      integer(int64),allocatable::words(:)
      integer::env_status,unit
      logical::encoded,exists
      character(2048)::path,stem
      call get_environment_variable('SWAP5_REFINE128_CAPTURE',path,status=env_status)
      if(env_status/=0.or.len_trim(path)==0.or..not.present(paid_prefix))return
      write(stem,'(A,"-",I0)')trim(path),paid_prefix
      inquire(file=trim(stem)//'.macro.bin',exist=exists)
      if(exists)return
      call encode_macropore_material_words(candidate,words,encoded)
      if(.not.encoded)error stop 'diagnostic encode'
      open(newunit=unit,file=trim(stem)//'.macro.bin',access='stream',form='unformatted',status='new',action='write')
      write(unit)words;close(unit)
      open(newunit=unit,file=trim(stem)//'.parameters.txt',status='new',action='write')
      write(unit,'(*(ES27.17,1X))')matrix_head_cm,macro_head_bottom_cm,begin,now,oldwet,wet,d0,d,alpha,normal,gamma,A,Dcoef, &
        base,Tcurrent,Lold,Lnew,Lmax,reference_error,speed,cell_height,diam,C,h%matrix_reference_volume_cm(node), &
        conductivity_cm_per_day,shape_factor,parallel_factor,smax
      close(unit)
    end subroutine
'''
    # h is an ASSOCIATE name outside the contains scope: use the actual owner.
    helper=helper.replace('h%matrix_reference_volume_cm(node)','candidate%material_history%matrix_reference_volume_cm(node)')
    if CAPTURE_CONTEXT:
        helper=helper.replace('write(stem,\'(A,"-",I0)\')trim(path),paid_prefix',
            'write(stem,\'(A,"-",I0,"-",Z16.16,"-",Z16.16)\')trim(path),paid_prefix,transfer(begin,0_int64),transfer(now,0_int64)')
        # A boxed source returns before the exact young-cut branch. Capture at
        # the common pre-box point instead, once the original parameters exist.
        text=text.replace('        call capture_point()\n','')
        marker='        young_boxed=.false.;young_full=.false.';assert text.count(marker)==1
        text=text.replace(marker,'        call capture_point()\n'+marker)
        for marker in ('            call certify_old_by_clock(old_certified)',
                       '            call integrate_past_support(old_integral_ok)'):
            assert text.count(marker)==1
            text=text.replace(marker,marker+"\n            write(error_unit,*)'REFINE21_OLD_PATH ',begin,now,result%work_used, &\n              global_old_ready,result%old_darcy_margin,result%initial_excess_cm_per_day,result%past_excess_cm_per_day")
        marker='                result%work_used=result%work_used+past_batch%work_used';assert text.count(marker)==1
        text=text.replace(marker,marker+"\n                write(error_unit,*)'REFINE21_PAST_BATCH ',begin,now,result%work_used, &\n                  past_batch%work_used,past_batch%valid,past_batch%status")
        marker='            result%old_darcy_margin=Dcoef*(macro_head_bottom_cm-matrix_head_cm-oldwet)-old_phi_upper';assert text.count(marker)==1
        text=text.replace(marker,marker+"\n            write(error_unit,*)'REFINE21_REFINED_OLD ',begin,now,result%work_used,result%old_darcy_margin")
    marker='    subroutine source_clock_shape_bounds'
    head,tail=text.rsplit(marker,1)
    return head+helper+'\n'+marker+tail

def run(opt):
    original=json.loads((ORIGINAL/(opt+'-result.json')).read_text())
    b=json.loads((CACHE/(opt+'-dependency-build.json')).read_text()) if CACHE else original['build']
    entries=b['objects'];ch=sha(COMPILER)
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir()
    suffix='' if number==1 else f'-{number:03d}'
    worker=Path(RES[opt]['path'])/('worker-science03-'+RAW.name+suffix);worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for path,h in e['modules'].items():assert sha(path)==h;shutil.copyfile(path,worker/Path(path).name)
    replacements={};records=[]
    for label in (GROW,PROVIDER,*EXTRA_SHADOWS):
        e=next(e for e in entries if e.get('original_source',e['source'])==label)
        if label in EXTRA_SHADOWS:text=EXTRA_SHADOWS[label]()
        elif label==GROW:text=growing()
        else:
            text=(REPO/e['source']).read_text(encoding='utf-8');marker='      self%work%work_used=self%work%work_used+exchange%work_used';assert text.count(marker)==1
            text=text.replace(marker,marker+"\n      write(0,*)'REFINE128_PROVIDER ',self%work%source_evaluations,i,self%work%work_used, &\n        exchange%valid,exchange%work_used,exchange%birth_queries,exchange%cut_iterations,exchange%failure_stage")
            if STEP==21 or TRACE_PROVIDER:
                marker='    if(self%evaluation_failed())return\n    n=self%accepted%num_nodes';assert text.count(marker)==1
                text=text.replace(marker,"    write(0,*)'REFINE21_CANDIDATE_BEGIN ',self%accepted%material_history%accepted_day,self%end_day, &\n      self%work%work_used,self%work%source_evaluations,self%work%rate_calls,self%work%jacobian_calls,h\n"+marker)
                marker='    self%work%work_used=self%work%work_used+built%work_used';assert text.count(marker)==1
                text=text.replace(marker,marker+"\n    write(0,*)'REFINE21_BUILDER_END ',self%work%work_used,built%work_used,built%valid,built%status")
                if CAPTURE_BUILDER:
                    marker="    if(.not.built%valid)then\n      call fail(self,built%status,'active-candidate-builder');return";assert text.count(marker)==1
                    text=text.replace(marker,'''    if(built%valid)then
      block
        use,intrinsic::iso_fortran_env,only:int64
        use mod_macropore_material_codec,only:encode_macropore_material_words
        integer(int64),allocatable::native(:)
        character(2048)::capture_path,capture_stem
        integer::capture_status,capture_unit
        logical::encoded
        call get_environment_variable('SWAP5_REFINE128_CAPTURE',capture_path,status=capture_status)
        if(capture_status==0.and.len_trim(capture_path)>0)then
          write(capture_stem,'(A,"-builder-",Z16.16,"-",Z16.16,"-",I0)')trim(capture_path), &
            transfer(self%accepted%material_history%accepted_day,0_int64),transfer(self%end_day,0_int64),self%work%source_evaluations
          call encode_macropore_material_words(candidate,native,encoded)
          if(.not.encoded)error stop 'builder diagnostic encode'
          open(newunit=capture_unit,file=trim(capture_stem)//'.macro.bin',status='new',access='stream',form='unformatted',action='write')
          write(capture_unit)native;close(capture_unit)
          open(newunit=capture_unit,file=trim(capture_stem)//'.parameters.txt',status='new',action='write')
          write(capture_unit,'(*(ES27.17,1X))')h(1),heads(1,1),k(1),self%shape(1),self%parallel(1), &
            self%accepted%material_history%accepted_day,self%end_day,theta(1)
          close(capture_unit)
        endif
      end block
    endif
'''+marker)
                marker="    self%configured=.true.;workspace%status=1;workspace%failure_stage='none';ok=.true.\n  end subroutine";assert text.count(marker)==1
                text=text.replace(marker,"    write(0,*)'REFINE21_CONFIGURED ',accepted%material_history%accepted_day,self%end_day,workspace%work_used\n"+marker)
        src=worker/Path(label).name;src.write_text(text,encoding='utf-8');obj=worker/(src.stem+'.o')
        flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
        cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
        if cr['returncode']!=0:(dest/'compile-failure.json').write_text(json.dumps(dict(source=str(src),source_sha256=sha(src),compile=cr),indent=2)+'\n')
        assert cr['returncode']==0,cr
        for p,h in e['modules'].items():assert sha(worker/Path(p).name)==h,'Diagnostic changed ABI'
        replacements[label]=obj;records.append(dict(source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr))
    template=REPO/'tests/macro_complete01/science03_young14_private.f90';text=template.read_text()
    text=text.replace('dt=2d0**(-21)','dt=2d0**(-22)').replace('time==1d0+13*dt',f'time==1d0+{STEP-1}*dt').replace('j=14;call trial_commit',f'j={STEP};call trial_commit')
    src=worker/f'point{STEP}.f90';src.write_text(text);obj=worker/f'point{STEP}.o';cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
    records.append(dict(source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr))
    exe=worker/'point18.exe';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[replacements.get(e.get('original_source',e['source']),e['object']) for e in entries[:-1]],obj,'-o',exe])+'\n')
    link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    initial=Path(original['folder'])/f'write/step{STEP-1:03d}.bin';inp=ROOT/'incremental-integrated20'/(opt+'-input.txt')
    os.environ['SWAP5_REFINE128_CAPTURE']=str(dest/'point');os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1'
    trial=command([exe,inp,'candidate',initial,dest],dest)
    r=dict(build=b,replacements=records,folder=str(dest),link=link,link_response=str(rsp),link_response_sha256=sha(rsp),
        executable=str(exe),executable_sha256=sha(exe),trial=trial,initial_owner_sha256=sha(initial),full_macro_goal_achieved=False)
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');assert trial['returncode']==0,trial
    assert initial.read_bytes()==(dest/f'step{STEP:03d}-before.bin').read_bytes()==(dest/f'step{STEP:03d}-after.bin').read_bytes()
    if EXPECT_REJECT:assert (dest/'result-owner.bin').read_bytes()==initial.read_bytes()
    r['public_module_bytes_exact']=True
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,trial['stderr'][-3800:],flush=True)

if __name__=='__main__':run(sys.argv[1])
