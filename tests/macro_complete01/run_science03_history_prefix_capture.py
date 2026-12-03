"""Read four existing common-time native owners; bounded frozen-prefix clock probes only."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'history-prefix-capture';RAW.mkdir(exist_ok=True)
PROFILE_KIND='frozen-future'
def load(p):return json.loads(Path(p).read_text())
def program():
    text=(REPO/'tests/macro_complete01/science03_young14_source_unit.f90').read_text()
    text=text.replace('program science03_young14_source_unit','program science03_history_prefix_capture',1)
    # A native reader needs the parameter/template identities, not a freshly
    # synthesized initial owner or its unrelated history-reference queries.
    begin=text.index('  physical%active_nodes=n;physical%pressure_head=heads;physical%water_content=theta')
    end=text.index('  forcing%top_flux=0;forcing%bottom_flux=0;forcing%bottom_head=-.5d0',begin)
    text=text[:begin]+text[end:]
    marker='  use mod_macropore_material_age_cache';assert text.count(marker)==1
    text=text.replace(marker,marker+'\n  use mod_macropore_history_prefix_cache,only:build_history_prefix_age_cache',1)
    marker='  real(real64)::point_parameters(5)';assert text.count(marker)==1
    text=text.replace(marker,marker+'''
  type(material_age_cache_t)::frozen_cache
  type(material_age_cache_build_t)::frozen_build
  type(material_age_cache_value_t)::frozen_value
  integer(int64),allocatable::snapshot_words(:)
  real(real64)::horizon_end,query_offset,native_lower,native_upper,native_curvature
  integer::query_index,remaining
''')
    a=text.index('  inquire(file=trim(capsule),size=component_bytes)');z=text.index('\ncontains',a)
    body='''  call read_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,cold_owner,status)
  call require(status==MACRO_FILE_OK,'existing common-time native read')
  call cold_owner%snapshot(snapshot,ok);call require(ok,'existing owner snapshot')
  select type(snapshot)
  type is(fmr_b110_physical_state_t)
    after=snapshot
  class default
    error stop 'unexpected prefix state type'
  end select
  call require(after%macropore%ready(),'ready decoded owner')
  time=after%macropore%material_history%accepted_day
  call require(time==1d0+3*2d0**(-19),'same selected physical time')
  call require(after%macropore%material_history%activation_epoch(1)>0.and.after%pressure_head(1)<0,'active prearrival history')
  call encode_macropore_material_words(after%macropore,snapshot_words,ok);call require(ok,'original component encode')
  write(*,'(A,*(ES27.17,1X))')'PREFIX_STATE ',time,after%pressure_head,after%water_content, &
    after%macropore%water_domain_cp,after%macropore%volume_domain_cp
  write(*,'(A,*(ES27.17,1X))')'PREFIX_CONFIG ',ref%theta_s(1),ref%theta_r(1),ref%sorptivity_max(1), &
    ref%sorptivity_alpha(1),ref%height_cm(1),ref%diameter_cm(1),ref%nominal_wall_fraction(1,1)
  associate(h=>after%macropore%material_history)
    write(*,'(A,*(ES27.17,1X))')'PREFIX_OWNER ',h%accepted_day,h%activation_begin_day(1), &
      h%matrix_reference_volume_cm(1),sum(after%macropore%volume_domain_cp(:,1)),h%common_reference(1)
    write(*,'(A,6I12)')'PREFIX_IDENTITY ',h%physics_identity,h%source_rule_identity,h%lineage_id,h%revision, &
      h%activation_epoch(1),size(h%frames)
    do i=1,size(h%frames)
      associate(f=>h%frames(i))
        if(f%node/=1.or.f%activation_epoch/=h%activation_epoch(1))cycle
        write(*,'(A,3I12,1X,*(ES27.17,1X))')'PREFIX_FRAME ',i,f%frame_id,f%activation_epoch, &
          f%begin_day,f%end_day,f%theta_begin,f%theta_end,f%capacity_begin_cm,f%capacity_end_cm, &
          f%wet_lower_begin_cm,f%wet_lower_end_cm,f%wet_upper_begin_cm,f%wet_upper_end_cm
      end associate
    enddo
  end associate
  horizon_end=1d0+2d0**(-15);unit_work=0
  call build_history_prefix_age_cache(after%macropore,ref,1,horizon_end,.5d0,2d-15,frozen_cache,frozen_build, &
    20000,mean_absolute_tolerance=1d-16,positive_roots_only=.true.)
  unit_work=frozen_build%work_used
  write(*,*)'PREFIX_BUILD ',frozen_build%valid,frozen_build%status,frozen_build%work_used
  call require(frozen_build%valid,'bounded immutable clock preparation')
  call frozen_cache%clock_bounds(native_lower,native_upper,native_curvature,ok)
  call require(ok,'prefix frozen clock derivatives')
  write(*,'(A,*(ES27.17,1X))')'PREFIX_CLOCK_BOUNDS ',native_lower,native_upper,native_curvature
  do query_index=0,32
    query_offset=(horizon_end-time)*(real(query_index,real64)/32)**4
    query_day=time+query_offset;remaining=20000-unit_work
    call require(remaining>0,'same clock profile budget remains')
    associate(h=>after%macropore%material_history)
      call evaluate_material_age_cache(frozen_cache,h%physics_identity,h%source_rule_identity,h%lineage_id,h%revision+1, &
        1,h%activation_epoch(1),query_day,frozen_value,remaining)
    end associate
    unit_work=unit_work+frozen_value%work_used
    write(*,'(A,I4,4ES27.17,3I10,L3)')'PREFIX_QUERY ',query_index,query_day,frozen_value%value, &
      frozen_value%error_allowance,frozen_value%lower,frozen_value%work_used,unit_work,frozen_value%status,frozen_value%valid
    call require(frozen_value%valid.and.unit_work<=20000,'bounded frozen prefix query')
  enddo
  call encode_macropore_material_words(after%macropore,native_words,ok);call require(ok,'unchanged queried component encode')
  call require(size(native_words)==size(snapshot_words),'component size unchanged')
  call require(all(native_words==snapshot_words),'all owned component words unchanged')
  open(newunit=native_unit,file=trim(output)//'/component.bin',access='stream',form='unformatted',status='new')
  write(native_unit)native_words;close(native_unit)
  call write_fmr_macropore_material_restart(trim(output)//'/roundtrip.bin',column,template,p%parameter_set_id, &
    p%macropore,cold_owner,status)
  call require(status==MACRO_FILE_OK,'unchanged full native write')
  write(*,*)'PREFIX_READ_ONLY_PASS ',unit_work
'''
    return text[:a]+body+text[z:]
def run(opt):
    b=load(ROOT/'arrival-group-runtime'/(opt+'-dependency-build.json'));entries=b['objects'];ch=sha(COMPILER)
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-{RAW.name}-{number:03d}';worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h
    src=worker/'prefix.f90';src.write_text(program());obj=worker/'prefix.o';exe=worker/'prefix.exe';rsp=worker/'link.rsp'
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+b['worker'],'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
    r=dict(build=b,folder=str(dest),source=str(src),source_sha256=sha(src),compile=cr,runs={})
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    persist();assert cr['returncode']==0,cr
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe])+'\n')
    lr=command([COMPILER,'@'+str(rsp)],worker);assert lr['returncode']==0,lr
    r.update(object=str(obj),object_sha256=sha(obj),executable=str(exe),executable_sha256=sha(exe),link=lr,link_response=str(rsp),link_response_sha256=sha(rsp))
    ref=load(ROOT/'arrival-group-runtime-reference'/(opt+'-result.json'));fine=load(ROOT/'arrival-group-runtime-trajectory'/(opt+'-result.json'));inp=ROOT/'incremental-integrated20'/(opt+'-input.txt')
    for nsteps,key,step in ((16,'reference-16-policy2',3),(32,'reference-32-policy2',6),(64,'prefix64-64-policy2',12),(128,None,24)):
        capsule=Path(fine['folder'])/'write'/f'step{step:03d}.bin' if key is None else Path(ref['folder'])/(key+'-write')/f'step{step:03d}.bin'
        out=dest/str(nsteps);out.mkdir();trial=command([exe,inp,'prefix',capsule,out],out)
        r['runs'][str(nsteps)]=dict(input=str(capsule),input_sha256=sha(capsule),trial=trial);persist();assert trial['returncode']==0 and trial['seconds']<20,trial
        assert (out/'roundtrip.bin').read_bytes()==capsule.read_bytes()
        if number>1:
            old=RAW/f'{opt}-001'/str(nsteps)
            for name in ('component.bin','roundtrip.bin'):assert (out/name).read_bytes()==(old/name).read_bytes()
    r.update(all_native_roundtrips_exact=True,profile_kind=PROFILE_KIND,unused_initial_owner_and_history_queries_removed=True,
        model_period_invocations=0,production_changed=False,full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,PROFILE_KIND,'FOUR_EXISTING_COMMON_TIME_PREFIXES_AND_NATIVE_ROUNDTRIPS_PASS')
if __name__=='__main__':run(sys.argv[1])
