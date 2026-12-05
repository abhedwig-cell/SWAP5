"""Explicit stock stopping policy for the unchanged original Freundlich inverse."""
from pathlib import Path
import hashlib,re
from coefficient56_sorption_polish import changes as previous_changes
PARENT_LF_SHA256='1a769b34177db432e968909be7ef052b6516fcbf9e16fcc2e7ac39bce18696d4'
H=lambda b:hashlib.sha256(b).hexdigest()


def changes():
 return [(a.replace('coefficient56_','mean7inverse61_').replace('Coefficient56','Mean7 constituent61'),
          b.replace('coefficient56_','mean7inverse61_').replace('Coefficient56','Mean7 constituent61')) for a,b in previous_changes()]


def source(text):
 text=text.decode('cp1252') if isinstance(text,bytes) else text
 text=text.replace('\r\n','\n')
 if H(text.encode('cp1252'))!=PARENT_LF_SHA256:raise ValueError('Foreign complete mean7 CDE inverse parent')
 for before,after in changes():
  if text.count(before)!=1 or after in text:raise ValueError('Foreign mean7 CDE inverse preimage')
  text=text.replace(before,after,1)
 return text


def parent(text):
 text=text.replace('\r\n','\n');actual=text
 for before,after in reversed(changes()):
  if text.count(after)!=1:raise ValueError('Foreign complete mean7 CDE stock inverse')
  text=text.replace(after,before,1)
 if H(text.encode('cp1252'))!=PARENT_LF_SHA256 or source(text)!=actual:raise ValueError('Changed original mean7 CDE beyond declared inverse stopping policy')
 return text


def metadata(project):
 from mean7_constituents61_native import enabled
 from experimental_project import switches
 if not project.solute or not enabled(project):return None
 text=(Path(project.input_directory)/'swap.swp').read_text(encoding='cp1252')
 if switches(text)['SWSP']==0:return None
 def scalar(key):
  found=re.findall(r'(?mi)^[ \t]*'+key+r'[ \t]*=[ \t]*([^!\r\n]+)',text)
  if len(found)!=1 or len(found[0].split())!=1:raise ValueError('Ambiguous mean7 CDE inverse parameter '+key)
  return float(found[0].strip().replace('D','e').replace('d','e'))
 if scalar('FREXP')!=0.9 or scalar('CREF')!=1.0:raise ValueError('Outside first mean7 CDE stock inverse parameter domain')
 import coefficient56_sorption_polish as original_policy
 return dict(policy='original-explicit-mean7-CDE-stock-inverse61-v1',backend_sha256=H(Path(__file__).read_bytes()),
  original_stopping_correction_source_sha256=H(Path(original_policy.__file__).read_bytes()),
  complete_original_parent_LF_sha256=PARENT_LF_SHA256,declared_FREXP=0.9,declared_CREF=1.0,
  original_fixed_point_formula_unchanged=True,original_relative_stop_replaced=True,
  cell_stock_target_mg_cm2='1e-12/numnod',iteration_limit=256,
  acceptance_stock_limit_mg_cm2='1e-10',nonfinite_negative_and_exhausted_trials_refused=True,
  physical_equations_changed=False,new_physical_store=False)
