"""Compose accepted CDE stock/native laws with the original interval owner."""
from pathlib import Path
import hashlib,zipfile
POLICY='original-external-calendar-cde-native-stock-composition58-v1'
H=lambda b:hashlib.sha256(b).hexdigest()

def selected(project):
 if getattr(project,'soil_table_policy',None)!=POLICY:return None
 from coefficient58_calendar import selection
 q=selection(project)
 if q is None or q['kind']=='age' or not project.solute or project.macro:raise ValueError('Calendar58 CDE policy requires actual external-table CDE calendar')
 from external_coefficients55 import selection as inputs,number
 from experimental_project import one
 v=inputs(project.input_directory);reactive=v['selectors']['SWSP']==1
 text=(Path(project.input_directory)/'swap.swp').read_text(encoding='cp1252')
 if reactive:
  frexp=number(one(text,'FREXP',r'[^!\r\n]+').strip());cref=number(one(text,'CREF',r'[^!\r\n]+').strip())
  if cref<=0 or not 0<frexp<2 or frexp!=1 and abs(frexp-1)<.001:raise ValueError('Unqualified calendar58 CREF/FREXP domain')
 return dict(calendar=q,reactive=reactive,neighbours=reactive and v['bottom']==1)

def baseline():
 import cde_interval_source as interval
 archive=Path(__file__).resolve().parents[2]/'reference/swap-4.3.1/source-archives/SWAP.ZIP'
 with zipfile.ZipFile(archive) as z:raw=z.read('SWAP/solute.f90').replace(b'\r\n',b'\n')
 if H(raw)!=interval.ORIGINAL_SHA:raise ValueError('Changed actual original calendar58 CDE source')
 from coefficient58_original_cde_parent import source as accepted_parent
 return interval.source(accepted_parent(raw))

def edits(options):
 from coefficient56_sorption_polish import changes as stock
 from coefficient56_chemical_state import changes as witness
 from coefficient57_stagnation_polish import changes as nearest
 return (stock() if options['reactive'] else [])+witness()+(nearest() if options['neighbours'] else [])

def source(options):
 text=baseline()
 for before,after in edits(options):
  if text.count(before)!=1 or after in text:raise ValueError('Foreign calendar58 CDE composition preimage')
  text=text.replace(before,after,1)
 return text

def parent(text,options):
 text=text.replace('\r\n','\n');actual=text
 for before,after in reversed(edits(options)):
  if text.count(after)!=1:raise ValueError('Foreign complete calendar58 CDE source')
  text=text.replace(after,before,1)
 if text!=baseline() or source(options)!=actual:raise ValueError('Changed CDE outside declared original interval/stock/native composition58')
 return text

def metadata(project):
 q=selected(project)
 if q is None:return None
 from coefficient56_sorption_polish import MASS_TARGET,ITERATION_LIMIT
 return dict(policy=POLICY,**q,source_sha256=H(Path(__file__).read_bytes()),actual_original_interval_parent_LF_sha256=H(baseline().encode('cp1252')),exact_composition_edits_sha256=H(repr(edits(q)).encode()),original_CDE_and_private_interval_state_owners_retained=True,new_physical_store=False,physical_equations_changed=False,acceptance_limit_mg_cm2=1e-10,nonlinear_column_target_mg_cm2=MASS_TARGET,iteration_limit=ITERATION_LIMIT,existing56_witness_and_stock_edits_used_without_modification=True,existing57_neighbour_edits_only_for_already_supported_groundwater_domain=True)

def apply_build(output,project,patched):
 q=selected(project)
 if q is None:return patched
 path=Path(output)/'solute.f90'
 if 'solute' not in patched or path.read_text(encoding='cp1252')!=baseline():raise ValueError('Actual calendar58 source differs from pinned original interval emitter')
 path.write_text(source(q),encoding='cp1252');return patched

def validate_sources(bundle,project):
 q=selected(project)
 if q is not None:parent((Path(bundle)/'solute.f90').read_text(encoding='cp1252'),q)
