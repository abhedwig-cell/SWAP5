"""Read-only CML/CMSY consistency on the existing original CDE owner."""
from pathlib import Path
import hashlib
from coefficient56_chemical_state import changes as previous_changes
H=lambda b:hashlib.sha256(b).hexdigest()
PARENT='1a769b34177db432e968909be7ef052b6516fcbf9e16fcc2e7ac39bce18696d4'


def changes():
 def own(text):return text.replace('case(56)','case(61)').replace('solute_CDE(56)','solute_CDE(61)').replace('coefficient56_','mean7stock61_').replace('Foreign coefficient56 CDE constitutive state','Foreign mean7 constituent61 CDE constitutive state')
 return [(own(before),own(after)) for before,after in previous_changes()]


def source(text):
 text=text.replace('\r\n','\n')
 if H(text.encode('cp1252'))!=PARENT:
  from mean7_constituents61_sorption_polish import parent as inverse_parent
  inverse_parent(text)
 for before,after in changes():
  if text.count(before)!=1 or after in text:raise ValueError('Foreign mean7 CDE read-only stock witness preimage')
  text=text.replace(before,after,1)
 return text


def parent(text):
 text=text.replace('\r\n','\n');actual=text
 for before,after in reversed(changes()):
  if text.count(after)!=1:raise ValueError('Foreign mean7 CDE complete stock witness')
  text=text.replace(after,before,1)
 if source(text)!=actual:raise ValueError('Changed original mean7 CDE beyond read-only stock check')
 if H(text.encode('cp1252'))!=PARENT:
  from mean7_constituents61_sorption_polish import parent as inverse_parent
  text=inverse_parent(text)
 if H(text.encode('cp1252'))!=PARENT:raise ValueError('Foreign complete original mean7 CDE stock inverse')
 return text


def metadata(project):
 from mean7_constituents61_native import enabled
 if not project.solute or not enabled(project):return None
 import coefficient56_chemical_state as previous
 from mean7_constituents61_sorption_polish import metadata as inverse_metadata
 from mean7_snow_boundary69 import project_selection as snow_boundary_selection,CDE_PARENT
 from mean7_irrigation70 import project_selection as irrigation_selection,CDE_PARENT as IRRIGATION_CDE_PARENT
 exact_parent=IRRIGATION_CDE_PARENT if irrigation_selection(project) is not None else CDE_PARENT if snow_boundary_selection(project) is not None else PARENT
 return dict(policy='original-mean7-CDE61-read-only-native-constitutive-witness-v1',backend_sha256=H(Path(__file__).read_bytes()),original_checked_witness_sha256=H(Path(previous.__file__).read_bytes()),whole_original_CDE_parent_LF_sha256=exact_parent,original_state_owner='existing theta,CML,CMSY,dz',original_parameter_owner='original solute_CDE task1 saved bdenskfcref,cref,frexp',integrated_absolute_constitutive_limit_mg_cm2='1e-10',restore_before_readiness=True,publication_before_write=True,new_equations_or_stores=False,existing_values_modified=False,explicit_original_sorption_inverse_policy=inverse_metadata(project))


def apply_build(output,project,patched):
 if metadata(project) is None:return patched
 if 'solute' not in patched:raise ValueError('Mean7 CDE native stock check requires the original solute owner')
 path=Path(output)/'solute.f90';text=path.read_text(encoding='cp1252')
 from mean7_irrigation70 import project_selection as irrigation_selection,cde_source as irrigation_cde_source
 if irrigation_selection(project) is not None:
  path.write_text(irrigation_cde_source(text),encoding='cp1252');return patched
 from mean7_snow_boundary69 import project_selection as snow_boundary_selection,cde_source
 if snow_boundary_selection(project) is not None:
  path.write_text(cde_source(text),encoding='cp1252');return patched
 from mean7_constituents61_sorption_polish import metadata as inverse_metadata,source as inverse_source
 if inverse_metadata(project) is not None:text=inverse_source(text)
 path.write_text(source(text),encoding='cp1252');return patched


def validate_sources(bundle,project):
 from mean7_irrigation70 import project_selection as irrigation_selection,cde_parent as irrigation_cde_parent
 if project.solute and irrigation_selection(project) is not None:
  irrigation_cde_parent((Path(bundle)/'solute.f90').read_text(encoding='cp1252'));return
 from mean7_snow_boundary69 import project_selection as snow_boundary_selection,cde_parent
 if project.solute and snow_boundary_selection(project) is not None:
  cde_parent((Path(bundle)/'solute.f90').read_text(encoding='cp1252'));return
 if metadata(project) is not None:
  text=(Path(bundle)/'solute.f90').read_text(encoding='cp1252');original=parent(text)
  from mean7_constituents61_sorption_polish import metadata as inverse_metadata,source as inverse_source
  if inverse_metadata(project) is not None:original=inverse_source(original)
  if source(original)!=text:raise ValueError('Foreign exact mean7 CDE stock/inverse policy source')
