"""Opt-in neighbouring-representable resolution of a stalled CDE inverse.

Original stock equation, conserved CMSY, cell/column mass targets and exhaustion
bound stay unchanged. No state is added. Policy56 and its source stay intact.
"""
from pathlib import Path
import hashlib
POLICY='original-external-affine-cde-nearest-stock-polish57-v4'
H=lambda b:hashlib.sha256(b).hexdigest()


def require_project(project):
    if getattr(project,'soil_table_policy',None)!=POLICY:return None
    from external_coefficients55 import selection,number
    from experimental_project import one
    q=selection(project.input_directory,original_output=project.original_output)
    if q is None or q['selectors']['SWSOLU']!=1 or q['selectors'].get('SWSP')!=1 or q['bottom']!=1 or not project.solute or project.macro:
        raise ValueError('Neighbour stock policy requires external-table groundwater CDE with sorption1')
    text=(Path(project.input_directory)/'swap.swp').read_text(encoding='cp1252')
    exponent=number(one(text,'FREXP',r'[^!\r\n]+').strip());reference=number(one(text,'CREF',r'[^!\r\n]+').strip())
    if reference<=0 or not 0<exponent<2 or exponent!=1 and abs(exponent-1)<.001:
        raise ValueError('Neighbour stock policy requires original qualified CREF/FREXP domain')
    return dict(declared_FREXP=exponent,declared_CREF=reference)


def changes():
    use='      use ieee_arithmetic,only:ieee_is_finite\n      use MOD_swap_base,       only: swinco, swhea\n'
    stop='                        if(abs(theta(i)*cml(i)+bdenskfcref(i)*(cml(i)/cref)**frexp-cmsy(i))*dz(i) &\n'
    block='''                        if(cml(i)==old.or.coefficient56_iterations==256)then
                           block
                              real(8)::candidate57,best57,error57,trial_error57,lower57,upper57
                              integer::direction57,offset57
                              best57=cml(i)
                              error57=abs(theta(i)*best57+bdenskfcref(i)*(best57/cref)**frexp-cmsy(i))*dz(i)
                              if(error57>1d-12/dble(numnod))then
                                 lower57=cml(i);upper57=cml(i)
                                 do offset57=1,4
                                  lower57=ieee_next_after(lower57,0d0)
                                  upper57=ieee_next_after(upper57,huge(upper57))
                                  do direction57=1,2
                                    if(direction57==1)then
                                       candidate57=lower57
                                    else
                                       candidate57=upper57
                                    end if
                                    if(ieee_is_finite(candidate57).and.candidate57>=0d0)then
                                       trial_error57=abs(theta(i)*candidate57+bdenskfcref(i)*(candidate57/cref)**frexp-cmsy(i))*dz(i)
                                       if(ieee_is_finite(trial_error57).and.trial_error57<error57)then
                                          best57=candidate57;error57=trial_error57
                                       end if
                                    end if
                                  end do
                                  if(error57<=1d-12/dble(numnod))exit
                                 end do
                                 if(error57<=1d-12/dble(numnod))then
                                    write(*,'(a,1x,i0,4(1x,es26.18e3))')'COEFFICIENT57_NEAREST_STOCK',i,cml(i),best57,error57,1d-12/dble(numnod)
                                    cml(i)=best57
                                 end if
                              end if
                           end block
                        end if
'''
    return [(use,use.replace('ieee_is_finite','ieee_is_finite,ieee_next_after')),(stop,block+stop)]


def source(parent):
    from coefficient56_chemical_state import parent as native_parent,source as native_source
    from coefficient56_sorption_polish import source as original_polish
    # Build order supplies the original constitutive witness on B0. Reconstruct
    # the exact existing56 polished witness, then add only the stated fallback.
    text=native_source(original_polish(native_parent(parent)))
    for before,after in changes():
        if text.count(before)!=1 or after in text:raise ValueError('Foreign neighbour CDE preimage')
        text=text.replace(before,after,1)
    return text


def parent(text):
    text=text.replace('\r\n','\n');actual=text
    for before,after in reversed(changes()):
        if text.count(after)!=1:raise ValueError('Foreign neighbour CDE source')
        text=text.replace(after,before,1)
    from coefficient56_chemical_state import parent as native_parent,source as native_source
    from coefficient56_sorption_polish import parent as original_parent
    original=native_source(original_parent(native_parent(text)))
    if source(original)!=actual:raise ValueError('Changed CDE outside declared neighbour policy')
    return original


def metadata(project):
    selected=require_project(project)
    if selected is None:return None
    from coefficient56_sorption_polish import PARENT_LF_SHA256,MASS_TARGET,ITERATION_LIMIT
    return dict(policy=POLICY,**selected,backend_sha256=H(Path(__file__).read_bytes()),original_complete_parent_LF_sha256=PARENT_LF_SHA256,nonlinear_column_mass_target_mg_cm2=MASS_TARGET,numerical_cell_target='1e-12/numnod after multiplication by actual dz',iteration_limit=ITERATION_LIMIT,acceptance_limit_mg_cm2=1e-10,stagnation_condition='original CML unchanged or final allowed fixed-point iteration256, and original residual above target',candidate_rule='evaluate up to four finite nonnegative neighbours in each direction in increasing distance; stop at first distance meeting unchanged residual target',nearest_neighbours_per_direction=4,conserved_CMSY_modified=False,physical_equations_changed=False,new_physical_store=False,nonfinite_negative_or_exhausted_trial_refused=True)


def apply_build(output,project,patched):
    if require_project(project) is None:return patched
    if 'solute' not in patched:raise ValueError('Neighbour policy requires original dense CDE')
    path=Path(output)/'solute.f90';path.write_text(source(path.read_text(encoding='cp1252')),encoding='cp1252')
    return patched


def validate_sources(bundle,project):
    if require_project(project) is not None:parent((Path(bundle)/'solute.f90').read_text(encoding='cp1252'))
