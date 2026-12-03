"""Read existing native owners and query the explicit point primitive, without advancing them."""
import json,sys
from pathlib import Path
import run_science03_history_prefix_capture as d
from run_science03 import REPO,sha,COMPILER,command

ROOT=d.ROOT
POINT=REPO/'src/process/macropore/mod_macropore_material_exchange.f90'
original_program=d.program

def native_numbers():
    r=json.loads((ROOT/'history-prefix-capture/O0-result.json').read_text())
    def row(n,key):
        return next(x.split()[1:] for x in r['runs'][str(n)]['trial']['stdout'].splitlines() if x.startswith(key+' '))
    state=list(map(float,row(128,'PREFIX_STATE')))
    frames=[x.split()[1:] for x in r['runs']['16']['trial']['stdout'].splitlines() if x.startswith('PREFIX_FRAME ')]
    ends=[]
    for n in (16,32,64,128):
        f=[x.split()[1:] for x in r['runs'][str(n)]['trial']['stdout'].splitlines() if x.startswith('PREFIX_FRAME ')]
        ends.append(float(f[-1][-1]))
    return state[1],state[3],float(frames[0][-2]),min(ends)

def program():
    text=original_program()
    text=text.replace('  use mod_macropore_material_age_cache\n','  use mod_macropore_material_age_cache\n  use mod_macropore_material_exchange\n',1)
    marker='  integer::query_index,remaining'
    head,theta,w0,wmin=native_numbers()
    decl=f'''
  type(macropore_material_exchange_request_t)::point_request
  type(macropore_material_exchange_result_t)::point_result,negative_result
  real(real64)::probe_z(4),births(4),birth_refs(4),birth_errors(4),offsets(4),wet_native
  real(real64)::probe_fraction,selected_birth,selected_reference,selected_error
  integer::point_index,time_index,frame_index
  logical::birth_found
  real(real64),parameter::common_head={head:.17e}_real64,common_theta={theta:.17e}_real64
  real(real64),parameter::initial_wet={w0:.17e}_real64,minimum_wet={wmin:.17e}_real64
'''
    text=text.replace(marker,marker+decl)
    a=text.index('  horizon_end=1d0+2d0**(-15);unit_work=0')
    b=text.index('  call encode_macropore_material_words(after%macropore,native_words',a)
    body='''  horizon_end=1d0+2d0**(-15);unit_work=0
  wet_native=0
  ! Select the actual node1, domain1 front.
  do frame_index=1,size(after%macropore%material_history%frames)
    associate(f=>after%macropore%material_history%frames(frame_index))
      if(f%node==1)wet_native=f%wet_upper_end_cm(1)
    end associate
  enddo
  probe_z=[initial_wet/2,initial_wet+(minimum_wet-initial_wet)/2, &
    initial_wet+(minimum_wet-initial_wet)*(1-2d0**(-10)), &
    initial_wet+(wet_native-initial_wet)*(1-2d0**(-20))]
  offsets=[2d0**(-40),(horizon_end-time)/1024,(horizon_end-time)/32,horizon_end-time]
  write(*,'(A,*(ES27.17,1X))')'POINT_COMMON_INPUT ',common_head,common_theta,initial_wet,minimum_wet,wet_native
  do point_index=1,4
    birth_found=.false.;selected_birth=after%macropore%material_history%activation_begin_day(1)
    selected_reference=0;selected_error=0
    if(probe_z(point_index)<=initial_wet)then
      birth_found=.true.
    else
      do frame_index=1,size(after%macropore%material_history%frames)
        associate(f=>after%macropore%material_history%frames(frame_index))
          if(f%node/=1)cycle
          if(f%wet_upper_end_cm(1)<=f%wet_upper_begin_cm(1))cycle
          if(probe_z(point_index)<f%wet_upper_begin_cm(1).or.probe_z(point_index)>f%wet_upper_end_cm(1))cycle
          probe_fraction=(probe_z(point_index)-f%wet_upper_begin_cm(1))/(f%wet_upper_end_cm(1)-f%wet_upper_begin_cm(1))
          selected_birth=f%begin_day+(f%end_day-f%begin_day)*probe_fraction
          birth_found=.true.;exit
        end associate
      enddo
      call require(birth_found,'actual affine frame birth')
      remaining=20000-unit_work
      call evaluate_history_reference(after%macropore%material_history,ref,1,selected_birth,2d-15,rr,remaining)
      unit_work=unit_work+rr%work_used
      call require(rr%valid.and.unit_work<=20000,'same profile birth reference budget')
      selected_reference=rr%reference;selected_error=rr%error_allowance
    endif
    births(point_index)=selected_birth;birth_refs(point_index)=selected_reference;birth_errors(point_index)=selected_error
    write(*,'(A,I4,4ES27.17,I10)')'POINT_BIRTH ',point_index,probe_z(point_index),selected_birth, &
      selected_reference,selected_error,unit_work
  enddo
  remaining=20000-unit_work
  call build_history_prefix_age_cache(after%macropore,ref,1,horizon_end,.5d0,2d-15,frozen_cache,frozen_build, &
    remaining,mean_absolute_tolerance=1d-16,positive_roots_only=.true.)
  unit_work=unit_work+frozen_build%work_used
  call require(frozen_build%valid.and.unit_work<=20000,'same profile immutable preparation')
  write(*,*)'POINT_BUILD ',frozen_build%work_used,unit_work
  point_request%num_domains=1;point_request%num_nodes=1
  point_request%physics_identity=after%macropore%material_history%physics_identity
  point_request%source_rule_identity=after%macropore%material_history%source_rule_identity
  point_request%height_cm=ref%height_cm(1:1);point_request%diameter_cm=ref%diameter_cm(1:1)
  point_request%theta=[common_theta];point_request%theta_s=ref%theta_s(1:1);point_request%theta_r=ref%theta_r(1:1)
  point_request%matrix_head_cm=[common_head];point_request%conductivity_cm_per_day=[1d0]
  point_request%shape_factor=[1d0];point_request%sorptivity_max=ref%sorptivity_max(1:1)
  point_request%sorptivity_alpha=ref%sorptivity_alpha(1:1);point_request%parallel_factor=[.33d0]
  point_request%nominal_wall_fraction=ref%nominal_wall_fraction(:,1:1)
  point_request%capacity_cm=after%macropore%volume_domain_cp(:,1:1)
  point_request%water_cm=after%macropore%water_domain_cp(:,1:1)
  point_request%macro_head_bottom_cm=reshape([wet_native],[1,1])
  point_request%current_epoch=after%macropore%material_history%activation_epoch(1:1)
  allocate(point_request%points(1))
  point_request%points(1)%domain=1;point_request%points(1)%node=1
  point_request%points(1)%activation_epoch=point_request%current_epoch(1)
  ! One point has full wet-height weight only to exercise the exact point law.
  ! The normalized output is a point response, NOT a whole-wall quadrature.
  point_request%points(1)%weight_cm=wet_native
  do time_index=1,4
    query_day=time+offsets(time_index);remaining=20000-unit_work
    associate(h=>after%macropore%material_history)
      call evaluate_material_age_cache(frozen_cache,h%physics_identity,h%source_rule_identity,h%lineage_id,h%revision+1, &
        1,h%activation_epoch(1),query_day,frozen_value,remaining)
    end associate
    unit_work=unit_work+frozen_value%work_used
    call require(frozen_value%valid.and.unit_work<=20000,'same profile future reference budget')
    point_request%candidate_day=query_day;point_request%common_reference=[frozen_value%value]
    do point_index=1,4
      point_request%points(1)%height_from_bottom_cm=probe_z(point_index)
      point_request%points(1)%wet_birth_day=births(point_index)
      point_request%points(1)%activation_day=births(point_index)
      point_request%points(1)%birth_reference=birth_refs(point_index)
      remaining=20000-unit_work
      call evaluate_material_exchange(point_request,point_request%physics_identity,point_request%source_rule_identity, &
        point_result,remaining)
      unit_work=unit_work+point_result%work_used
      call require(point_result%valid.and.unit_work<=20000,'explicit reference point process')
      write(*,'(A,2I4,6ES27.17,4I10)')'POINT_RESPONSE ',time_index,point_index,query_day,frozen_value%value, &
        frozen_value%error_allowance,point_result%sorptivity_potential_cm_per_day(1,1)/wet_native, &
        point_result%darcy_potential_cm_per_day(1,1)/wet_native,point_result%rate_cm_per_day(1,1)/wet_native, &
        point_result%work_used,unit_work,point_result%sorptivity_winners,point_result%darcy_winners
    enddo
  enddo
  call evaluate_material_exchange(point_request,point_request%physics_identity+1,point_request%source_rule_identity, &
    negative_result,20000-unit_work)
  call require(.not.negative_result%valid.and.negative_result%work_used==0,'wrong point identity refused before query')
  call evaluate_material_exchange(point_request,point_request%physics_identity,point_request%source_rule_identity, &
    negative_result,0)
  call require(.not.negative_result%valid.and.negative_result%work_used==0,'zero point budget refused before query')
  write(*,*)'POINT_NEGATIVE_CONTROLS_PASS'
'''
    return POINT.read_text()+'\n'+text[:a]+body+text[b:]

def run(opt,label='history-point-response',scope=None):
    raw=ROOT/label;raw.mkdir(exist_ok=True)
    b=d.load(ROOT/'arrival-group-runtime'/(opt+'-dependency-build.json'));entries=b['objects'];ch=sha(COMPILER)
    number=1
    while (raw/f'{opt}-{number:03d}').exists():number+=1
    dest=raw/f'{opt}-{number:03d}';dest.mkdir();worker=Path(d.RES[opt]['path'])/f'worker-science03-{label}-{number:03d}';worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for path,h in e['modules'].items():assert sha(path)==h
    src=worker/'prefix.f90';src.write_text(program());obj=worker/'prefix.o';exe=worker/'prefix.exe';rsp=worker/'link.rsp'
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+b['worker'],'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
    r=dict(build=b,folder=str(dest),source=str(src),source_sha256=sha(src),compile=cr,runs={})
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    persist();assert cr['returncode']==0,cr
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe])+'\n')
    lr=command([COMPILER,'@'+str(rsp)],worker);r['link']=lr;persist();assert lr['returncode']==0,lr
    r.update(object=str(obj),object_sha256=sha(obj),executable=str(exe),executable_sha256=sha(exe),link_response=str(rsp),link_response_sha256=sha(rsp))
    original=d.load(ROOT/'history-prefix-capture'/(opt+'-result.json'))
    inp=ROOT/'incremental-integrated20'/(opt+'-input.txt');fixture=dest/'accepted-template-input.txt';fixture.write_bytes(inp.read_bytes())
    accepted=d.load(ROOT/'arrival-group-runtime-reference'/(opt+'-result.json'))
    assert sha(fixture)==accepted['input_sha256']
    for nsteps in (16,32,64,128):
        old=original['runs'][str(nsteps)];capsule=Path(old['input']);assert sha(capsule)==old['input_sha256']
        out=dest/str(nsteps);out.mkdir();trial=command([exe,fixture,'prefix',capsule,out],out)
        r['runs'][str(nsteps)]=dict(input=str(capsule),input_sha256=sha(capsule),trial=trial);persist()
        assert trial['returncode']==0 and trial['seconds']<20,trial
        assert (out/'roundtrip.bin').read_bytes()==capsule.read_bytes()
        assert (out/'component.bin').read_bytes()==(Path(original['folder'])/str(nsteps)/'component.bin').read_bytes()
    r.update(all_native_roundtrips_exact=True,all_original_component_bytes_exact=True,fixture_sha256=sha(fixture),
        model_period_invocations=0,production_changed=False,full_macro_goal_achieved=False)
    r.update(point_primitive_source=str(POINT),point_primitive_source_sha256=sha(POINT),
        point_primitive_not_in_current198closure=True,point_module_compiled_explicitly_in_generated_caller=True,
        scope=scope or 'Native reference point process only; normalized one-point values are not an accurate whole-wall quadrature or coupled future trajectory.')
    for path in (raw/(opt+'-result.json'),dest/'result.json'):path.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'FOUR_EXISTING_NATIVE_OWNERS_POINT_CONSTITUTIVE_AND_UNCHANGED_BYTES_PASS')
    return r

if __name__=='__main__':run(sys.argv[1])
