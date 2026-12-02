"""Private fresh source ownership: exact direct preparation and binding controls."""
import json
import sys
from pathlib import Path
from run_science03 import command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_saturated_material import build as component_build

RAW=PREVIOUS.parent/'source-receipt';RAW.mkdir(exist_ok=True)
PROBE=Path(__file__).with_name('science03_source_receipt_probe.f90')
DECL='''  type(arrival_source_evaluation_t)::evaluation,gold,empty_evaluation,copy_evaluation
  type(grown_arrival_context_t)::evaluation_context,other_context,empty_context
  type(material_age_cache_build_t)::evaluation_build,other_build
  type(arrival_source_result_t)::minted,fresh_source,consumed,bad_result
  type(arrival_preparation_t)::ordinary_prepared,owned_prepared,late_prepared
  type(arrival_preparation_report_t)::ordinary_report,owned_report,late_report
  type(macropore_continuation_state_t)::ordinary_left,ordinary_right,owned_left,owned_right
  type(soil_water_physical_state_t)::ordinary_lmatrix,ordinary_rmatrix,owned_lmatrix,owned_rmatrix
  real(real64)::point_day,point_wet,point_theta(2),point_increment(2),native_mass,point_h(2)
  real(real64)::ordinary_values(9),owned_values(9)
  integer::mint_end,binding_work,test_case
'''
MAIN='''
  point_day=1.00000910517328068d0
  big=request;big%step_duration=point_day-accepted%material_history%accepted_day
  point_h=[0d0,request%base_state%pressure_head(2)]
  call request%evaluation%constitutive%evaluate(point_h,point_theta,k,capacity,dk)
  call request%evaluation%constitutive%evaluate_water_content_increment(point_h,request%base_state%pressure_head, &
    point_theta,request%base_state%water_content,point_increment)
  native_mass=sum(accepted%material_history%matrix_reference_volume_cm*point_increment)
  point_wet=(accepted%water_domain_cp(1,1)+(big%step_duration-native_mass))/accepted%volume_domain_cp(1,1)* &
    config%height_cm(1)
  call prepare_grown_arrival_context(accepted,config,1,accepted%material_history%accepted_day+request%step_duration, &
    evaluation_context,evaluation_build,20000)
  call check(evaluation_build%valid,'source context')
  call mint_arrival_source_evaluation(big,accepted,config,evaluation_context,1,point_day,point_wet,1d0,1.5d0,xn,wn, &
    evaluation_build%work_used,20000,minted,evaluation)
  call check(minted%valid.and.evaluation%ready(),'fresh source receipt minted')
  mint_end=evaluation_build%work_used+minted%work_used;gold=evaluation
  call evaluate_grown_arrival_front_source(accepted,config,1,point_day,point_wet,1d0,1.5d0,xn,wn, &
    fresh_source,20000,evaluation_context)
  call check(fresh_source%valid.and.same_physics(minted,fresh_source),'mint uses exact fresh native source')
  call consume_arrival_source_evaluation(evaluation,big,accepted,config,evaluation_context,1,point_day,point_wet, &
    1d0,1.5d0,xn,wn,mint_end,20000-mint_end,consumed,binding_work)
  call check(consumed%valid.and..not.evaluation%ready().and.binding_work==5,'one consumed paid source')
  call check(same_physics(minted,consumed),'consumed source exact')
  do test_case=1,35
    call bad_binding(test_case)
  enddo
  copy_evaluation=gold
  call mint_arrival_source_evaluation(big,accepted,config,evaluation_context,1,point_day,point_wet,1d0,1.5d0,xn,wn, &
    evaluation_build%work_used,mint_end-1,bad_result,copy_evaluation)
  call check(.not.bad_result%valid.and.bad_result%status==2.and..not.copy_evaluation%ready(), &
    'genuine late mint invalidates prior receipt')
  call prepare_static_prefix_arrival(big,accepted,geometry,config,1d0,[1.5d0,1.5d0],[.33d0,.33d0],xn,wn, &
    sat,mint_end,ordinary_prepared,ordinary_report,20000,evaluation_context)
  copy_evaluation=gold
  call prepare_static_prefix_arrival(big,accepted,geometry,config,1d0,[1.5d0,1.5d0],[.33d0,.33d0],xn,wn, &
    sat,mint_end,owned_prepared,owned_report,20000,evaluation_context,copy_evaluation)
  call check(ordinary_report%valid.and.owned_report%valid.and..not.copy_evaluation%ready(),'both preparations valid')
  call ordinary_prepared%snapshot(ordinary_left,ordinary_right,ordinary_lmatrix,ordinary_rmatrix, &
    ordinary_values(1:2),ordinary_values(3:4),ordinary_values(5:6),ordinary_values(7),ordinary_values(8),ok)
  call check(ok,'ordinary snapshots')
  call owned_prepared%snapshot(owned_left,owned_right,owned_lmatrix,owned_rmatrix, &
    owned_values(1:2),owned_values(3:4),owned_values(5:6),owned_values(7),owned_values(8),ok)
  call check(ok,'owned snapshots')
  ordinary_values(9)=ordinary_report%left_source_error_cm;owned_values(9)=owned_report%left_source_error_cm
  call check(ordinary_left%same_values(owned_left).and.ordinary_right%same_values(owned_right),'exact macro owners')
  call check(all(transfer(ordinary_values,[0_int64],9)==transfer(owned_values,[0_int64],9)), &
    'exact source, rows, raw reference, closure and independent inventory')
  call check(all(transfer([ordinary_lmatrix%pressure_head,ordinary_rmatrix%pressure_head, &
      ordinary_lmatrix%water_content,ordinary_rmatrix%water_content,ordinary_lmatrix%ponding_depth, &
      ordinary_rmatrix%ponding_depth,ordinary_lmatrix%groundwater_level,ordinary_rmatrix%groundwater_level], &
      [0_int64],12)==transfer([owned_lmatrix%pressure_head,owned_rmatrix%pressure_head, &
      owned_lmatrix%water_content,owned_rmatrix%water_content,owned_lmatrix%ponding_depth, &
      owned_rmatrix%ponding_depth,owned_lmatrix%groundwater_level,owned_rmatrix%groundwater_level], &
      [0_int64],12)),'exact matrix owner bits')
  copy_evaluation=gold;cap=owned_report%work_used-1
  call prepare_static_prefix_arrival(big,accepted,geometry,config,1d0,[1.5d0,1.5d0],[.33d0,.33d0],xn,wn, &
    sat,mint_end,late_prepared,late_report,cap,evaluation_context,copy_evaluation)
  call check(.not.late_report%valid.and.late_report%status==2.and.late_report%work_used==cap+1.and. &
    .not.late_prepared%ready().and..not.copy_evaluation%ready(),'genuine late preparation no candidate/receipt')
  call check(accepted%same_values(snapshot),'all source ownership probes preserve original authority')
  write(*,'(A,5I8,3ES27.17)')'SOURCE_RECEIPT_PASS ',evaluation_build%work_used,minted%work_used, &
    ordinary_report%work_used,owned_report%work_used,cap,minted%rate,minted%reference,minted%rate_error
'''
HELPERS='''
  subroutine check(condition,label)
    logical,intent(in)::condition
    character(*),intent(in)::label
    if(.not.condition)then
      write(*,*)'SOURCE_RECEIPT_FAIL ',label
      error stop 1
    endif
  end subroutine
  logical function same_physics(a,b) result(equal)
    type(arrival_source_result_t),intent(in)::a,b
    real(real64)::x(6),y(6)
    x=[a%rate,a%reference,a%rate_error,a%old_excess,a%young_excess,a%past_crossing_margin]
    y=[b%rate,b%reference,b%rate_error,b%old_excess,b%young_excess,b%past_crossing_margin]
    equal=all(transfer(x,[0_int64],6)==transfer(y,[0_int64],6))
  end function
  subroutine bad_binding(which)
    integer,intent(in)::which
    type(arrival_source_evaluation_t)::receipt
    type(arrival_source_result_t)::result
    type(macropore_continuation_state_t)::owner
    type(soil_water_solve_request_t)::r
    type(soil_water_parameter_set_t),target::wrong_parameters
    type(macropore_history_reference_config_t)::cfg
    type(grown_arrival_context_t)::context
    type(macropore_geometry_result_t)::wrong_geometry
    type(arrival_preparation_t)::prepared
    type(arrival_preparation_report_t)::report
    real(real64),allocatable::x(:),w(:)
    real(real64)::day,wet,kh,shape
    integer::prefix,n,budget,work
    receipt=gold;owner=accepted;r=big;cfg=config;context=evaluation_context
    x=xn;w=wn;day=point_day;wet=point_wet;kh=1;shape=1.5d0;prefix=mint_end;n=1;budget=20000-mint_end
    select case(which)
    case(1);receipt=empty_evaluation
    case(2);owner%water_domain_cp(1,1)=nearest(owner%water_domain_cp(1,1),1d0)
    case(3);wrong_parameters=parameters;wrong_parameters%parameter_set_id=parameters%parameter_set_id+1;r%parameters=>wrong_parameters
    case(4);r%base_state%pressure_head(1)=nearest(r%base_state%pressure_head(1),1d0)
    case(5);r%base_state%water_content(1)=nearest(r%base_state%water_content(1),1d0)
    case(6);r%base_state%groundwater_level=nearest(r%base_state%groundwater_level,1d0)
    case(7);r%base_state%ponding_depth=nearest(r%base_state%ponding_depth,1d0)
    case(8);n=2
    case(9);owner%material_history%lineage_id=owner%material_history%lineage_id+1
    case(10);owner%material_history%revision=owner%material_history%revision+1
    case(11);owner%material_history%activation_epoch(1)=2
    case(12);cfg%physics_identity=cfg%physics_identity+1
    case(13);cfg%source_rule_identity=cfg%source_rule_identity+1
    case(14);cfg%sorptivity_alpha(1)=nearest(cfg%sorptivity_alpha(1),1d0)
    case(15);day=nearest(day,1d0)
    case(16);wet=nearest(wet,1d0)
    case(17);kh=nearest(kh,1d0)
    case(18);shape=nearest(shape,1d0)
    case(19);x(1)=nearest(x(1),1d0)
    case(20);w(1)=nearest(w(1),1d0)
    case(21);x=x(:size(x)-1)
    case(22);cfg%nominal_wall_fraction(1,1)=nearest(cfg%nominal_wall_fraction(1,1),-1d0)
    case(23);context=empty_context
    case(24)
      call prepare_grown_arrival_context(accepted,config,1,accepted%material_history%accepted_day+ &
        2*request%step_duration,context,other_build,20000)
      call check(other_build%valid,'different valid horizon constructor')
    case(25);prefix=mint_end-1
    case(26);prefix=0
    case(27);receipt=evaluation
    case(28);budget=4
    case(29)
      wrong_geometry=geometry;wrong_geometry%top_node=2
      call prepare_static_prefix_arrival(r,owner,wrong_geometry,cfg,1d0,[1.5d0,1.5d0],[.33d0,.33d0],x,w, &
        sat,prefix,prepared,report,20000,context,receipt)
      call check(.not.report%valid.and..not.receipt%ready(),'early native failure invalidates input receipt')
      write(*,*)'SOURCE_RECEIPT_BINDING_REFUSED ',which
      return
    case(30);cfg%source_nodes(1)=nearest(cfg%source_nodes(1),1d0)
    case(31);cfg%source_weights(1)=nearest(cfg%source_weights(1),1d0)
    case(32);cfg%source_nodes=cfg%source_nodes(:size(cfg%source_nodes)-1)
    case(33);w=w(:size(w)-1)
    case(34);owner%material_history%physics_identity=owner%material_history%physics_identity+1
    case(35);owner%material_history%source_rule_identity=owner%material_history%source_rule_identity+1
    end select
    call consume_arrival_source_evaluation(receipt,r,owner,cfg,context,n,day,wet,kh,shape,x,w,prefix,budget,result,work)
    call check(.not.result%valid.and..not.receipt%ready(),'wrong key/budget/consumption refuses')
    if(which==28)call check(result%status==2.and.work==5,'late binding budget refusal')
    write(*,*)'SOURCE_RECEIPT_BINDING_REFUSED ',which,work
  end subroutine
'''


def generated_probe():
    s=Path(__file__).with_name('science03_grown_interval_probe.f90').read_text()
    s=s.replace('program grown_interval_probe','program source_receipt_probe')
    s=s.replace('  call get_command_argument(1,path)',DECL+'  call get_command_argument(1,path)',1)
    a=s.index('  big=request;big%step_duration=2d0**(-17)');b=s.index('\ncontains\n',a)
    s=s[:a]+MAIN+s[b:]
    return s.replace('contains\n','contains\n'+HELPERS,1)


def build(opt):
    assert PROBE.read_text()==generated_probe()
    component_build(opt,PROBE.name,'worker-science03-source-receipt',RAW)


def route(opt):
    b=json.loads((RAW/(opt+'-build.json')).read_text());assert sha(b['executable'])==b['executable_sha256']
    source=PREVIOUS.parent/'grown-interval'/(opt+'-input.txt')
    p=RAW/(opt+'-input.txt');p.write_bytes(source.read_bytes())
    r=command([b['executable'],p,RAW],RAW)
    result=dict(native=r,input_sha256=sha(p),executable_sha256=sha(b['executable']),full_macro_goal_achieved=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,r['stdout'],r['stderr']);assert r['returncode']==0,r


if __name__=='__main__':
    if sys.argv[1]=='generate':PROBE.write_text(generated_probe())
    elif len(sys.argv)==2:build(sys.argv[1])
    else:route(sys.argv[1])
