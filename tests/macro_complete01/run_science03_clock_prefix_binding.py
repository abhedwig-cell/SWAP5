"""Literal26 cache word identity and foreign-prefix/construction/lookup controls."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'clock-prefix-binding';RAW.mkdir(exist_ok=True)
LABEL='src/process/macropore/mod_macropore_growing_history_exchange.f90'
def load(p):return json.loads(Path(p).read_text())
def shadow(text):
    a=text.index('  subroutine prepare_growing_clock_prefix(');z=text.index('  subroutine evaluate_growing_history_exchange',a)
    head,body,tail=text[:a],text[a:z],text[z:]
    body=body.replace('    type(macropore_continuation_state_t),intent(in)::accepted','    use,intrinsic::iso_fortran_env,only:int64\n    type(macropore_continuation_state_t),intent(in)::accepted',1)
    marker='    cache=local;report%valid=.true.;report%status=1';assert body.count(marker)==1
    body=body.replace(marker,marker+"\n    write(error_unit,'(A,2Z17.16)')'CLOCK_PREP_WORDS ',transfer(cache%past_value,[0_int64,0_int64])")
    text=head+body+tail
    a=text.index('    subroutine coarse_clock_derivative(');z=text.index('    logical function coarse_whole_Darcy',a)
    head,body,tail=text[:a],text[a:z],text[z:]
    body=body.replace('      use,intrinsic::iso_fortran_env,only:real128','      use,intrinsic::iso_fortran_env,only:real128,int64',1)
    marker='          cache_remaining=limit-result%work_used';assert body.count(marker)==1
    body=body.replace(marker,"          write(error_unit,*)'CLOCK_BIND_START ',result%work_used\n"+marker)
    marker='          result%work_used=result%work_used+cache_bound%work_used';assert body.count(marker)==1
    body=body.replace(marker,marker+"\n          write(error_unit,*)'CLOCK_BIND ',cache_bound%valid,cache_bound%status,cache_bound%work_used,result%work_used")
    marker='            accum=clock_prefix%past_value;earliest=clock_prefix%earliest;found=clock_prefix%found';assert body.count(marker)==1
    body=body.replace(marker,marker+"\n            write(error_unit,*)'CLOCK_HIT ',result%work_used")
    marker='          if(present(frame_indices))idx0=frame_indices(scan0)';assert body.count(marker)==1
    body=body.replace(marker,marker+"\n          if(idx0==last)write(error_unit,'(A,2Z17.16)')'CLOCK_PREFIX_WORDS ',transfer(accum,[0_int64,0_int64])")
    marker='      upper=nearest(real(accum,real64),1d0);ok=ieee_is_finite(upper)';assert body.count(marker)==1
    body=body.replace(marker,marker+"\n      write(error_unit,'(A,4Z17.16)')'CLOCK_GLOBAL_WORDS ',transfer(accum,[0_int64,0_int64]),transfer(real(upper,real128),[0_int64,0_int64])")
    return head+body+tail
def program():
    x=(REPO/'tests/macro_complete01/science03_young14_source_unit.f90').read_text()
    marker='  real(real64)::point_parameters(5)';assert x.count(marker)==1
    x=x.replace(marker,marker+'''
  type(growing_clock_prefix_t)::clock_cache
  type(history_prefix_report_t)::prepared_clock
  type(macropore_continuation_state_t)::accepted_copy
  type(macropore_history_reference_config_t)::cache_config
  integer,allocatable::accepted_indices(:),candidate_indices(:)
  integer::guard_case,prepare_limit,query_limit,idx,counted
  real(real64)::cache_end
  logical::queried
''')
    marker='  call evaluate_growing_history_exchange(closed_macro,ref,1,1,point_parameters(1),point_parameters(2), &'
    a=x.index(marker);z=x.index("  write(*,*)'STATIC_SEED_SOURCE_UNIT",a)
    x=x[:a]+'''  call get_command_argument(5,path)
  call read_fmr_macropore_material_restart(trim(path),column,template,p%parameter_set_id,p%macropore,cold_owner,status)
  call require(status==MACRO_FILE_OK,'literal accepted25 prefix owner')
  call get_state(cold_owner,after)
  accepted_copy=after%macropore;cache_config=ref;cache_end=closed_macro%material_history%accepted_day
  counted=count([(accepted_copy%material_history%frames(idx)%node==1.and. &
    accepted_copy%material_history%frames(idx)%activation_epoch==accepted_copy%material_history%activation_epoch(1), &
    idx=1,size(accepted_copy%material_history%frames))]);allocate(accepted_indices(counted));counted=0
  do idx=1,size(accepted_copy%material_history%frames)
    if(accepted_copy%material_history%frames(idx)%node/=1.or.accepted_copy%material_history%frames(idx)%activation_epoch/= &
      accepted_copy%material_history%activation_epoch(1))cycle
    counted=counted+1;accepted_indices(counted)=idx
  enddo
  counted=count([(closed_macro%material_history%frames(idx)%node==1.and. &
    closed_macro%material_history%frames(idx)%activation_epoch==closed_macro%material_history%activation_epoch(1), &
    idx=1,size(closed_macro%material_history%frames))]);allocate(candidate_indices(counted));counted=0
  do idx=1,size(closed_macro%material_history%frames)
    if(closed_macro%material_history%frames(idx)%node/=1.or.closed_macro%material_history%frames(idx)%activation_epoch/= &
      closed_macro%material_history%activation_epoch(1))cycle
    counted=counted+1;candidate_indices(counted)=idx
  enddo
  call get_command_argument(6,path);read(path,*)guard_case
  prepare_limit=20000
  select case(guard_case)
  case(2);accepted_copy%material_history%lineage_id=accepted_copy%material_history%lineage_id+1
  case(3);accepted_copy%material_history%revision=accepted_copy%material_history%revision+1
  case(4);cache_end=cache_end+(cache_end-after%macropore%material_history%accepted_day)/2
  case(5);cache_config%sorptivity_alpha(1)=cache_config%sorptivity_alpha(1)*(1+1d-5)
  case(6);cache_config%source_weights(1)=cache_config%source_weights(1)+1d-8
          cache_config%source_weights(2)=cache_config%source_weights(2)-1d-8
  case(7)
    accepted_copy%material_history%frames(accepted_indices(1))%theta_begin= &
      accepted_copy%material_history%frames(accepted_indices(1))%theta_begin+1d-10
    accepted_copy%material_history%frames(accepted_indices(1))%theta_end= &
      accepted_copy%material_history%frames(accepted_indices(1))%theta_end+1d-10
    accepted_copy%material_history%frames(accepted_indices(2))%theta_begin= &
      accepted_copy%material_history%frames(accepted_indices(2))%theta_begin+1d-10
  case(8);prepare_limit=0
  case(9);prepare_limit=1
  case(11)
    accepted_copy%material_history%frames(accepted_indices(2))%theta_end=ref%theta_s(1)
    accepted_copy%material_history%frames(accepted_indices(3))%theta_begin=ref%theta_s(1)
  case(12)
    accepted_copy%material_history%frames(accepted_indices(2))%wet_upper_end_cm(1)= &
      accepted_copy%material_history%frames(accepted_indices(2))%wet_upper_begin_cm(1)-1d-5
  case(13)
    accepted_copy%material_history%matrix_reference_volume_cm(1)= &
      accepted_copy%material_history%matrix_reference_volume_cm(1)*(1+1d-5)
  end select
  prepared_clock=history_prefix_report_t()
  if(guard_case/=0.and.guard_case/=10)then
    call prepare_growing_clock_prefix(accepted_copy,cache_config,1,cache_end,accepted_indices,clock_cache,prepared_clock,prepare_limit)
  endif
  write(*,*)'CLOCK_PREP ',prepared_clock%valid,prepared_clock%status,prepared_clock%work_used
  queried=.false.;query_limit=20000-prepared_clock%work_used
  if(guard_case==14.or.guard_case==15)then
    call get_command_argument(7,path);read(path,*)query_limit
    call require(query_limit>0.and.query_limit+prepared_clock%work_used<=20000,'separate forced cold budget')
  endif
  if(prepared_clock%status==2)then
    refused_source=macropore_growing_exchange_result_t();refused_source%status=2
    refused_source%failure_stage='cache-preparation-exhausted'
  else
    queried=.true.
    if(guard_case==0)then
      call evaluate_growing_history_exchange(closed_macro,ref,1,1,point_parameters(1),point_parameters(2), &
        point_parameters(3),point_parameters(4),point_parameters(5),xn,wn,refused_source,query_limit, &
        frame_indices=candidate_indices,bounded_source_enclosures=.true.)
    else
      call evaluate_growing_history_exchange(closed_macro,ref,1,1,point_parameters(1),point_parameters(2), &
        point_parameters(3),point_parameters(4),point_parameters(5),xn,wn,refused_source,query_limit, &
        frame_indices=candidate_indices,bounded_source_enclosures=.true.,clock_prefix=clock_cache)
    endif
  endif
  write(*,*)'CLOCK_CASE ',guard_case,queried,query_limit,prepared_clock%work_used+refused_source%work_used
'''+x[z:]
    return x
def run(opt):
    b=load(ROOT/'clock-prefix-private'/(opt+'-dependency-build.json'));entries=b['objects'];ch=sha(COMPILER)
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-clock-prefix-binding-{number:03d}';worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h
    e=next(e for e in entries if e['original_source']==LABEL)
    src=worker/Path(LABEL).name;src.write_text(shadow(Path(e['source']).read_text(encoding='utf-8')),encoding='utf-8');obj=worker/(src.stem+'.o')
    flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+b['worker'],'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
    r=dict(build=b,folder=str(dest),source=str(src),source_sha256=sha(src),compile=cr,cases={})
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    persist();assert cr['returncode']==0,cr
    for p,h in e['modules'].items():assert sha(worker/Path(p).name)==h,'readonly word diagnostics changed public ABI'
    r.update(object=str(obj),object_sha256=sha(obj),modules={str(worker/Path(p).name):h for p,h in e['modules'].items()})
    driver=worker/'binding.f90';driver.write_text(program());driver_obj=worker/'binding.o';exe=worker/'binding.exe';rsp=worker/'link.rsp'
    dc=command([COMPILER,*flags,'-c',driver,'-o',driver_obj],worker);r['driver']=dict(source=str(driver),source_sha256=sha(driver),compile=dc);persist();assert dc['returncode']==0,dc
    r['driver'].update(object=str(driver_obj),object_sha256=sha(driver_obj))
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[obj if q['original_source']==LABEL else q['object'] for q in entries[:-1]],driver_obj,'-o',exe])+'\n')
    lr=command([COMPILER,'@'+str(rsp)],worker);assert lr['returncode']==0,lr
    r.update(link=lr,link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe));persist()
    diag=load(ROOT/'clock26-diagnostic'/(opt+'-result.json'));accepted=Path(diag['trial']['argv'][3]);inp=ROOT/'incremental-integrated20'/(opt+'-input.txt')
    captures=sorted(Path(diag['folder']).glob('point-builder-*.macro.bin'))
    def invoke(capture,kind,limit=None):
        key=capture.name.removesuffix('.macro.bin');folder=dest/key;folder.mkdir(exist_ok=True)
        component=folder/'candidate.bin'
        if not component.exists():
            component.write_bytes(capture.read_bytes());vals=capture.with_name(key+'.parameters.txt').read_text().split()
            component.with_name(component.name+'.parameters.txt').write_text(' '.join(vals[:5])+'\n')
        out=folder/('case-'+str(kind));out.mkdir();trial=command([exe,inp,'source',component,out,accepted,str(kind)]+([str(limit)] if limit else []),out)
        r['cases'].setdefault(key,{})[str(kind)]=trial;persist();assert trial['returncode']==0,trial
        assert (out/'source-owner.bin').read_bytes()==capture.read_bytes()
        return trial
    for capture in captures:
        invoke(capture,0);invoke(capture,1)
    for kind in range(2,14):invoke(captures[0],kind)
    first=r['cases'][captures[0].name.removesuffix('.macro.bin')]['1']
    line=next(l.split() for l in first['stderr'].splitlines() if l.lstrip().startswith('CLOCK_BIND_START'));start=int(line[1])
    bound=next(l.split() for l in first['stderr'].splitlines() if l.lstrip().startswith('CLOCK_BIND '));fee=int(bound[3])
    invoke(captures[0],14,start+1);invoke(captures[0],15,start+fee)
    assert len(captures)==18
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'18_LITERAL_WORD_PAIRS_AND14_CACHE_GUARDS_RECORDED')
if __name__=='__main__':run(sys.argv[1])
