"""Explicit numerical stock closure for the original CDE fixed-point inverse."""
from pathlib import Path
import hashlib,re

POLICY='original-external-affine-cde-nonlinear-stock-polish56-v1'
PARENT_LF_SHA256='1a769b34177db432e968909be7ef052b6516fcbf9e16fcc2e7ac39bce18696d4'
ORIGINAL_DATA='488b73cdd0f9abd456813118429a31898135a32a'
MASS_TARGET=1e-12
ITERATION_LIMIT=256
H=lambda b:hashlib.sha256(b).hexdigest()


def require_project(project):
    if getattr(project,'soil_table_policy',None)!=POLICY:return None
    from external_coefficients55 import selection,number
    from experimental_project import one
    q=selection(project.input_directory,original_output=project.original_output)
    if q is None or q['selectors']['SWSOLU']!=1 or q['selectors'].get('SWSP')!=1 or not project.solute:
        raise ValueError('Sorption stock policy requires explicit coefficient56 CDE with sorption1')
    text=(Path(project.input_directory)/'swap.swp').read_text(encoding='cp1252')
    exponent=number(one(text,'FREXP',r'[^!\r\n]+').strip());reference=number(one(text,'CREF',r'[^!\r\n]+').strip())
    if reference<=0 or not 0<exponent<2 or exponent!=1 and abs(exponent-1)<.001:
        raise ValueError('Unqualified original fixed-point domain: require positive CREF, exact linear or genuinely nonlinear exponent0..2')
    return dict(declared_FREXP=exponent,declared_CREF=reference)


def changes():
    use='      use MOD_swap_base,       only: swinco, swhea\n'
    declaration='      integer                             :: level,i,ipos\n'
    loop='                     do while (differ)\n'
    stop='                        if (abs(cml(i)-old) < rer*cml(i)) differ = .FALSE.\n'
    return [(use,'      use ieee_arithmetic,only:ieee_is_finite\n'+use),
            (declaration,declaration+'      integer                             :: coefficient56_iterations\n'),
            (loop,'                     coefficient56_iterations=0\n'+loop+
             '                        coefficient56_iterations=coefficient56_iterations+1\n'
             "                        if(coefficient56_iterations>256)error stop 'Coefficient56 CDE stock inverse exhausted'\n"),
            (stop,"                        if(.not.ieee_is_finite(cml(i)).or.cml(i)<0d0)error stop 'Coefficient56 nonfinite/negative CDE inverse'\n"
             '                        if(abs(theta(i)*cml(i)+bdenskfcref(i)*(cml(i)/cref)**frexp-cmsy(i))*dz(i) &\n'
             '                           <=1d-12/dble(numnod))differ=.FALSE.\n')]


def source(parent):
    text=parent.decode('cp1252') if isinstance(parent,bytes) else parent
    text=text.replace('\r\n','\n');assert H(text.encode('cp1252'))==PARENT_LF_SHA256,'Foreign complete original dense CDE parent'
    for before,after in changes():
        assert text.count(before)==1 and after not in text
        text=text.replace(before,after,1)
    return text


def parent(text):
    text=text.replace('\r\n','\n');actual=text
    for before,after in reversed(changes()):
        if text.count(after)!=1:raise ValueError('Foreign complete coefficient56 CDE stock inverse source')
        text=text.replace(after,before,1)
    if H(text.encode('cp1252'))!=PARENT_LF_SHA256 or source(text)!=actual:
        raise ValueError('Changed original CDE outside declared stock inverse correction')
    return text


def metadata(project):
    selected=require_project(project)
    if selected is None:return None
    return dict(policy=POLICY,**selected,original_data=ORIGINAL_DATA,original_complete_emitted_parent_LF_sha256=PARENT_LF_SHA256,
                original_relative_stopping_target=1e-3,nonlinear_column_mass_target_mg_cm2=MASS_TARGET,
                numerical_cell_target='1e-12/numnod after multiplication by actual dz',iteration_limit=ITERATION_LIMIT,
                nonfinite_negative_or_exhausted_trial_refused=True,original_fixed_point_formula_unchanged=True,
                physical_equations_changed=False,new_physical_store=False,acceptance_limit_mg_cm2=1e-10,
                backend_sha256=H(Path(__file__).read_bytes()))


def apply_build(output,project,patched):
    if require_project(project) is None:return patched
    if 'solute' not in patched:raise ValueError('Sorption polish requires existing original dense CDE source')
    path=Path(output)/'solute.f90';path.write_text(source(path.read_bytes()),encoding='cp1252')
    return patched


def validate_sources(bundle,project):
    from coefficient56_chemical import enabled
    if not enabled(project):return
    text=(Path(bundle)/'solute.f90').read_text(encoding='cp1252')
    from coefficient56_chemical_state import parent as native_parent
    text=native_parent(text)
    if require_project(project) is not None:parent(text)
    elif H(text.encode('cp1252'))!=PARENT_LF_SHA256:
        raise ValueError('Foreign original coefficient56 B0 dense CDE source')
