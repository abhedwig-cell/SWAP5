"""Read-only CDE constitutive witness using the original initialized parameters."""
from pathlib import Path
import hashlib

H=lambda b:hashlib.sha256(b).hexdigest()


def changes():
    default="      case default\n         call swap_error ('Solute', 'Illegal value for TASK')\n"
    witness="""      case(56)
         block
            use ieee_arithmetic,only:ieee_is_finite
            real(8)::coefficient56_residual,coefficient56_expected
            integer::coefficient56_node
            if(.not.allocated(bdenskfcref))error stop 'Foreign coefficient56 CDE constitutive state'
            if(.not.ieee_is_finite(cref).or.cref<=0d0.or..not.ieee_is_finite(frexp)) &
               error stop 'Foreign coefficient56 CDE constitutive state'
            coefficient56_residual=0d0
            do coefficient56_node=1,numnod
               if(.not.ieee_is_finite(cml(coefficient56_node)).or.cml(coefficient56_node)<0d0.or. &
                  .not.ieee_is_finite(theta(coefficient56_node)).or.theta(coefficient56_node)<0d0.or. &
                  .not.ieee_is_finite(bdenskfcref(coefficient56_node)).or. &
                  .not.ieee_is_finite(cmsy(coefficient56_node)).or. &
                  .not.ieee_is_finite(dz(coefficient56_node)).or.dz(coefficient56_node)<=0d0) &
                  error stop 'Foreign coefficient56 CDE constitutive state'
               coefficient56_expected=theta(coefficient56_node)*cml(coefficient56_node)+ &
                  bdenskfcref(coefficient56_node)*(cml(coefficient56_node)/cref)**frexp
               if(.not.ieee_is_finite(coefficient56_expected)) &
                  error stop 'Foreign coefficient56 CDE constitutive state'
               coefficient56_residual=coefficient56_residual+ &
                  abs(coefficient56_expected-cmsy(coefficient56_node))*dz(coefficient56_node)
            end do
            if(.not.ieee_is_finite(coefficient56_residual).or.coefficient56_residual>1d-10) &
               error stop 'Foreign coefficient56 CDE constitutive state'
         end block

"""
    read="      if(abs(sum(cmsy(1:numnod)*dz(1:numnod))+csurf-sampro)>1d-10)error stop 'Unbalanced Hupsel solute state'\n"
    write='      write(unit) cmsy(1:numnod),csurf,sampro\n'
    return [(default,witness+default),(read,read+'      call solute_CDE(56)\n'),
            (write,'      call solute_CDE(56)\n'+write)]


def require_parent(text):
    from coefficient56_sorption_polish import PARENT_LF_SHA256,parent
    if H(text.encode('cp1252'))!=PARENT_LF_SHA256:parent(text)


def source(text):
    text=text.replace('\r\n','\n');require_parent(text)
    for before,after in changes():
        if text.count(before)!=1 or after in text:raise ValueError('Foreign CDE56 native witness preimage')
        text=text.replace(before,after,1)
    return text


def parent(text):
    text=text.replace('\r\n','\n');actual=text
    for before,after in reversed(changes()):
        if text.count(after)!=1:raise ValueError('Foreign complete CDE56 native witness source')
        text=text.replace(after,before,1)
    require_parent(text)
    if source(text)!=actual:raise ValueError('Changed CDE56 outside declared native witness')
    return text


def metadata(project):
    from coefficient56_chemical import enabled
    if not enabled(project):return None
    return dict(policy='original-cde56-read-only-native-constitutive-witness-v1',
                original_parameter_owner='solute_CDE task1 saved bdenskfcref,cref,frexp',
                original_state_owner='existing theta,CML,CMSY,dz',
                integrated_absolute_constitutive_limit_mg_cm2=1e-10,
                restore_before_readiness=True,publication_before_write=True,
                physical_equations_changed=False,new_physical_store=False,
                existing_values_modified=False,backend_sha256=H(Path(__file__).read_bytes()))


def apply_build(output,project,patched):
    if metadata(project) is None:return patched
    if 'solute' not in patched:raise ValueError('CDE56 witness requires existing original dense CDE')
    path=Path(output)/'solute.f90';path.write_text(source(path.read_text(encoding='cp1252')),encoding='cp1252')
    return patched


def validate_sources(bundle,project):
    if metadata(project) is not None:parent((Path(bundle)/'solute.f90').read_text(encoding='cp1252'))
