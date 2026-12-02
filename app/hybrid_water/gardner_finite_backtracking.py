"""Explicit finite exponential trial and safeguarded Newton merit backtracking.

This owner changes numerical trial selection only. Original constitutive
functions, all acceptance criteria and rollback stay literal. The local numerical
Jacobian uses zero retention capacity on the original flat lower branch.
All bracket variables are local to one Newton iteration; no retained state.
"""
from pathlib import Path
import hashlib
POLICY='original-gardner-finite-trial-local-budget-jacobian-v4'
MODULE='hybrid_gardner_finite_backtracking'
NATIVE='hybrid_gardner_finite_native'
NATIVE_TAG=b'S5GFB044'


def source():
    return """module hybrid_gardner_finite_backtracking
  use iso_fortran_env,only:real128
  use ieee_arithmetic,only:ieee_is_finite
  implicit none
  private
  public::representable_exponential_trial,finite_newton_trial,merit_bracket_next,retention_jacobian_capacity
contains
  logical function representable_exponential_trial(head,layer,models,cofgen) result(valid)
    real(8),intent(in)::head(:),cofgen(:,:)
    integer,intent(in)::layer(:),models(:)
    integer::i
    real(real128)::alpha,range,ksat,scale,argument,bound
    real(8)::rounded_argument
    valid=.false.
    if(size(head)<1)return
    if(size(layer)/=size(head).or.size(cofgen,2)<size(head).or.size(cofgen,1)<4)return
    if(any(.not.ieee_is_finite(head)))return
    do i=1,size(head)
      if(layer(i)<1.or.layer(i)>size(models))return
      if(models(layer(i))/=2)cycle
      if(any(.not.ieee_is_finite(cofgen(1:4,i))))return
      alpha=real(cofgen(4,i),real128)
      range=real(cofgen(2,i),real128)-real(cofgen(1,i),real128)
      ksat=real(cofgen(3,i),real128)
      if(alpha<=0.or.range<=0.or.ksat<0)return
      ! Exact binary64 operand product fits113-bit real128 before rounding.
      argument=alpha*real(head(i),real128)
      if(abs(argument)>real(huge(1d0),real128))return
      rounded_argument=real(argument,8)
      ! Cover original retention, capacity, conductivity and derivative factors.
      scale=max(1.0_real128,abs(range),abs(alpha*range),abs(ksat),abs(alpha*ksat))
      ! Exact shortcut: log(huge/scale)>=0, so a nonpositive argument passes.
      if(rounded_argument<=0d0.and.scale<=real(huge(1d0),real128))cycle
      bound=log(real(huge(1d0),real128)/scale)
      if(real(rounded_argument,real128)>bound)return
    end do
    valid=.true.
  end function

  subroutine finite_newton_trial(previous,direction,layer,models,cofgen,factor,head,upper,valid,halvings)
    real(8),intent(in)::previous(:),direction(:),cofgen(:,:)
    integer,intent(in)::layer(:),models(:)
    real(8),intent(inout)::factor,head(:),upper
    logical,intent(out)::valid
    integer,intent(out)::halvings
    real(8)::next
    valid=.false.;halvings=0
    if(size(head)/=size(previous).or.size(head)/=size(direction))return
    if(any(.not.ieee_is_finite(previous)).or.any(.not.ieee_is_finite(direction)))return
    if(.not.ieee_is_finite(factor).or.factor<=0d0.or.factor>1d0)return
    do
      if(representable_exponential_trial(head,layer,models,cofgen))then
        valid=.true.;return
      endif
      upper=min(upper,factor)
      next=0.5d0*factor
      if(next<=0d0.or.next==factor)then
        head=previous;return
      endif
      factor=next;halvings=halvings+1
      ! Literal original binary64 Newton proposal; no head/stock correction.
      head=previous-factor*direction
    enddo
  end subroutine

  real(8) function retention_jacobian_capacity(model,actual_theta,residual_theta,original_capacity) result(value)
    integer,intent(in)::model
    real(8),intent(in)::actual_theta,residual_theta,original_capacity
    real(8)::original_retention_floor
    value=original_capacity
    if(model/=2)return
    ! Literal default-real constant from the original watcon MAX branch.
    original_retention_floor=real(1.0000001,8)*residual_theta
    if(actual_theta==original_retention_floor)value=0d0
  end function

  subroutine merit_bracket_next(original_mass,trial_mass,trial_merit,lower,upper,factor)
    real(8),intent(in)::original_mass,trial_mass,trial_merit
    real(8),intent(inout)::lower,upper,factor
    real(8)::next
    if(.not.ieee_is_finite(trial_merit).or..not.ieee_is_finite(trial_mass))then
      upper=min(upper,factor)
    elseif(ieee_is_finite(original_mass).and.original_mass/=0d0.and.trial_mass/=0d0)then
      if(sign(1d0,trial_mass)/=sign(1d0,original_mass))then
        upper=min(upper,factor)
      else
        lower=max(lower,factor)
      endif
    else
      factor=factor/3d0;return
    endif
    next=lower+0.5d0*(upper-lower)
    if(lower>=upper.or.next<=lower.or.next>=upper.or.next==factor)then
      factor=factor/3d0
    else
      factor=next
    endif
  end subroutine
end module
"""


def native_source():
    return """module hybrid_gardner_finite_native
  implicit none
  private
  public::gardner_numerical_checkpoint
contains
  subroutine gardner_numerical_checkpoint(unit,restoring)
    integer,intent(in)::unit
    logical,intent(in)::restoring
    character(len=8),parameter::identity='S5GFB044'
    character(len=8)::observed
    integer::ios
    if(restoring)then
      read(unit,iostat=ios)observed
      if(ios/=0)error stop 'Missing Gardner finite trial numerical identity'
      if(observed/=identity)error stop 'Foreign Gardner finite trial numerical identity'
    else
      write(unit)identity
    endif
  end subroutine
end module
"""


def validate_native(raw,project):
    if require_project(project) is None:return
    if not raw.endswith(NATIVE_TAG):raise ValueError('Foreign or incomplete Gardner finite trial native identity')


def describe(directory,original_output,time_step_policy,nodes):
    if original_output is not True or time_step_policy!='original-adaptive-day-seed-v1' or nodes!=34:return None
    import re
    from experimental_project import switches
    from implicit_hydraulic_state import _models_from_grid
    text=(Path(directory)/'swap.swp').read_text(encoding='cp1252');selected=switches(text)
    fixed=dict(SWMACRO=0,SWSOPHY=0,SWHYST=0,SWKIMPL=0,SWKMEAN=1,SWBOTB=9,SWDRA=0,SWBR=0,SWFROST=0,SWSNOW=1,SWHEA=1,SWCALT=2,SWMETDETAIL=0)
    if any(selected.get(k)!=v for k,v in fixed.items()) or selected.get('SWSOLU') not in (0,1):return None
    active='\n'.join(line.split('!',1)[0] for line in text.splitlines() if not line.lstrip().startswith('*'))
    rows=re.findall(r'(?mi)^[ \t]*IHWCKMODEL[ \t]*=[ \t]*([^\r\n]*)',active)
    if len(rows)!=1 or re.fullmatch(r'[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*',rows[0]) is None:return None
    models=_models_from_grid(active,list(map(int,rows[0].split())))
    if models not in ([2,2],[2,1]):return None
    return dict(models=models,solute=selected['SWSOLU'],nodes=nodes,original_selectors=fixed)


def require_project(project):
    if project.water_polish_policy!=POLICY:return None
    item=describe(project.input_directory,project.original_output,project.time_step_policy,project.nodes)
    if project.macro or project.age or item is None:
        raise ValueError('Gardner finite trial requires bounded original explicit model2 Snow paired9 water/CDE')
    return item


def head_source(text):
    anchor='   implicit none';assert anchor in text
    text=text.replace(anchor,'   use '+MODULE+',only:finite_newton_trial,merit_bracket_next,retention_jacobian_capacity\n   use MOD_grid,only:layer\n   use MOD_MvG,only:iHWCKmodel\n'+anchor,1)
    anchor='   real(8)                          :: factmax, factmax1, sump, sum1, sumold, deviat, q1\n';assert text.count(anchor)==1
    text=text.replace(anchor,anchor+'   real(8)::gardner_lower,gardner_upper,gardner_mass_origin,gardner_trial_factor\n   integer::gardner_halvings\n   logical::gardner_trial_valid,gardner_domain_active\n   real(8),dimension(macp)::gardner_jacobian_capacity\n')
    anchor='!     incorporate Jacobian information in coefficient matrix elements';assert text.count(anchor)==1
    extra='      do i=1,NN\n         gardner_jacobian_capacity(i)=retention_jacobian_capacity(iHWCKmodel(layer(i)),theta(i),cofgen(1,i),dimoca(i))\n      enddo\n\n'
    text=text.replace(anchor,extra+anchor)
    start=text.index('subroutine jacobian_F');end=text.index('end subroutine jacobian_F',start)
    body=text[start:end];assert body.count('dimoca(i)')>=1
    text=text[:start]+body.replace('dimoca(', 'gardner_jacobian_capacity(')+text[end:]
    anchor='         budget_step=projected_water_residual()';assert text.count(anchor)==1
    text=text.replace(anchor,anchor+'\n         if(abs(budget_step)>1d-10*dt)flnonconv=.true.')
    anchor='      factor = 1.0d0';assert text.count(anchor)==1
    text=text.replace(anchor,anchor+'\n      gardner_lower=0d0;gardner_upper=1d0\n      gardner_mass_origin=sum(F(1:NN))\n      gardner_domain_active=.false.')
    anchor='            factmax1 = min(1.0d0, 1.0d0 / factmax)';assert text.count(anchor)==1
    text=text.replace(anchor,anchor+'\n            if(gardner_domain_active)factmax1=min(factor,factmax1)')
    anchor='!        update theta';assert text.count(anchor)==1
    extra="""         gardner_trial_factor=factor
         if(fldtmin.and.numbit>MaxIt)gardner_trial_factor=factmax1
         call finite_newton_trial(hold(1:NN),difh(1:NN),layer(1:NN),iHWCKmodel,cofgen(:,1:NN), &
              gardner_trial_factor,h(1:NN),gardner_upper,gardner_trial_valid,gardner_halvings)
         if(.not.gardner_trial_valid)error stop 'Unrepresentable original Gardner Newton direction'
         if(gardner_halvings>0)gardner_domain_active=.true.
         if(gardner_domain_active)factor=gardner_trial_factor
         if(gardner_halvings>0)write(*,'(a,2i8,3es25.17e3)') &
              'GARDNER_FINITE_DOMAIN_REFUSAL41',numbit,gardner_halvings,t1900,dt,factor

"""
    text=text.replace(anchor,extra+anchor)
    anchor='         factor = factor / 3.0d0';assert text.count(anchor)==1
    text=text.replace(anchor,'         if(gardner_domain_active)then\n            call merit_bracket_next(gardner_mass_origin,sum1,sump,gardner_lower,gardner_upper,factor)\n         else\n'+anchor+'\n         endif')
    return text


def macro_source(text):
    import re
    begin='    subroutine hybrid_macro_checkpoint(';end='    end subroutine hybrid_macro_checkpoint'
    assert text.count(begin)==text.count(end)==1
    lo=text.index(begin);hi=text.index(end,lo)+len(end);body=text[lo:hi]
    imports=re.findall(r'(?m)^      use MOD_grid, only: numnod(?:,dz)?$',body);assert len(imports)==1
    body=body.replace(imports[0],imports[0]+'\n      use '+NATIVE+',only:gardner_numerical_checkpoint')
    for flag,anchor in [('.true.','        read(unit,iostat=ios) trailing'),('.false.','      end if\n      close(unit)')]:
        assert body.count(anchor)==1
        body=body.replace(anchor,'        call gardner_numerical_checkpoint(unit,'+flag+')\n'+anchor)
    return text[:lo]+body+text[hi:]


def restore_head_source(text,project):
    if require_project(project) is None:return text
    candidate=text
    parts=['   use '+MODULE+',only:finite_newton_trial,merit_bracket_next,retention_jacobian_capacity\n','   use MOD_grid,only:layer\n','   use MOD_MvG,only:iHWCKmodel\n','   real(8)::gardner_lower,gardner_upper,gardner_mass_origin,gardner_trial_factor\n','   integer::gardner_halvings\n','   logical::gardner_trial_valid,gardner_domain_active\n','   real(8),dimension(macp)::gardner_jacobian_capacity\n','      gardner_lower=0d0;gardner_upper=1d0\n','      gardner_mass_origin=sum(F(1:NN))\n','      gardner_domain_active=.false.\n']
    for part in parts:
        if text.count(part)!=1:raise ValueError('Foreign complete Gardner numerical HeadCalc extension')
        text=text.replace(part,'')
    extra='      do i=1,NN\n         gardner_jacobian_capacity(i)=retention_jacobian_capacity(iHWCKmodel(layer(i)),theta(i),cofgen(1,i),dimoca(i))\n      enddo\n\n'
    if text.count(extra)!=1:raise ValueError('Foreign complete Gardner retention Jacobian seam')
    text=text.replace(extra,'')
    lo=text.index('subroutine jacobian_F');hi=text.index('end subroutine jacobian_F',lo)
    body=text[lo:hi]
    if body.count('gardner_jacobian_capacity(i)')<1:raise ValueError('Missing actual retention Jacobian capacity')
    text=text[:lo]+body.replace('gardner_jacobian_capacity(', 'dimoca(')+text[hi:]
    extra='         if(abs(budget_step)>1d-10*dt)flnonconv=.true.\n'
    if text.count(extra)!=1:raise ValueError('Foreign complete Gardner local budget guard')
    text=text.replace(extra,'')
    start='         gardner_trial_factor=factor'
    end='!        update theta'
    if text.count(start)!=1 or text.count(end)!=1:raise ValueError('Foreign complete Gardner finite trial seam')
    lo=text.index(start);hi=text.index(end,lo);text=text[:lo]+text[hi:]
    for after,before in [('            if(gardner_domain_active)factmax1=min(factor,factmax1)\n',''),('         if(gardner_domain_active)then\n            call merit_bracket_next(gardner_mass_origin,sum1,sump,gardner_lower,gardner_upper,factor)\n         else\n         factor = factor / 3.0d0\n         endif','         factor = factor / 3.0d0')]:
        if text.count(after)!=1:raise ValueError('Foreign complete Gardner numerical bracket body')
        text=text.replace(after,before)
    if head_source(text)!=candidate:raise ValueError('Incomplete Gardner numerical source roundtrip')
    return text


def restore_macro_source(text,project):
    if require_project(project) is None:return text
    candidate=text
    for part in ['      use '+NATIVE+',only:gardner_numerical_checkpoint\n',*['        call gardner_numerical_checkpoint(unit,'+flag+')\n' for flag in ['.true.','.false.']]]:
        if text.count(part)!=1:raise ValueError('Foreign complete Gardner numerical native extension')
        text=text.replace(part,'')
    if macro_source(text)!=candidate:raise ValueError('Incomplete Gardner native source roundtrip')
    return text


def apply_build(output,donor_build,project,patched):
    if require_project(project) is None:return patched
    output=Path(output)
    (output/(MODULE+'.f90')).write_text(source(),encoding='cp1252')
    (output/(NATIVE+'.f90')).write_text(native_source(),encoding='cp1252')
    for name,render in [('headcalc.f90',head_source),('macropore.f90',macro_source)]:
        path=output/name;path.write_text(render(path.read_text(encoding='cp1252')),encoding='cp1252')
    return [MODULE,NATIVE,*patched]


def metadata(project=None):
    domain=None if project is None else require_project(project)
    return dict(policy=POLICY,numerical_owner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),generated_component_sha256=hashlib.sha256(source().encode('cp1252')).hexdigest(),generated_native_identity_sha256=hashlib.sha256(native_source().encode('cp1252')).hexdigest(),native_identity=NATIVE_TAG.decode(),domain=domain,physical_equations_changed=False,original_thresholds_relaxed=False,additional_local_step_budget_bound_same_1e10_daily_rate=True,original_cumulative_budget_guard_unchanged=True,retained_state=False,whole_host_qualified=False,original_Jacobian_structure_preserved=True,Jacobian_only_exact_derivative_of_original_clamped_retention=True,original_global_dimoca_and_physical_functions_unmodified=True,nonpositive_exponent_shortcut_is_algebraically_equivalent=True,original_MaxBackTr_full_merit_evaluations_preserved=True,finite_domain_prechecks_do_not_evaluate_original_physics=True,ordinary_finite_backtracking_literal_unless_actual_domain_refusal=True,domain_bracket_flag_local_and_reset_per_Newton_iteration=True,late_DTMIN_original_cap_literal_unless_actual_domain_refusal=True,finite_trial_refusal_marker='GARDNER_FINITE_DOMAIN_REFUSAL41')
