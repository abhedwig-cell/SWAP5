"""Strict crop/reference and existing lower-boundary66 parameter composition."""
from pathlib import Path
import hashlib
POLICY='original-explicit-mean7-crop-lower-boundary-composition66-v1'
PAIRS={(1,1),(1,2),(1,5),(1,8),(0,6)}

def boundary_domain(s,original_output=True):
 if s.get('SWKMEAN')!=7 or s.get('SWCROP')!=1 or (s.get('SWDRA'),s.get('SWBOTB')) not in PAIRS:return None
 domain=dict(SWMACRO={0},SWTILL={0},SWKIMPL={0},SWSOPHY={0},SWSOLU={0,1,2},SWHYST={0},SWSNOW={0},SWFROST={0},SWHEA={1},SWCALT={1,2},SWCROP={1},SWMETDETAIL={0},SWBBCFILE={0},SWDISCRVERT={0},SWBR={0},SWIRFIX={0})
 if original_output is False or any(s.get(k,0 if k in ('SWTILL','SWBR') else None) not in v for k,v in domain.items()):raise ValueError('Outside bounded mean7 crop/lower-boundary66 composition')
 return dict(bottom=s['SWBOTB'],drainage=s['SWDRA'],kind='age' if s['SWSOLU']==2 else 'cde' if s['SWSOLU']==1 else 'water',swhea=1,swcalt=s['SWCALT'])

def selection(directory,selectors=None,original_output=True):
 from experimental_project import switches
 directory=Path(directory);s=switches((directory/'swap.swp').read_text(encoding='cp1252')) if selectors is None else selectors
 selected=boundary_domain(s,original_output)
 if selected is None:return None
 from mean7_crop63 import selection as crop_reference
 crop=crop_reference(directory,s,original_output)
 if crop is None:raise ValueError('Crop boundary66 requires its explicit original/corrected crop63 reference control')
 return dict(policy=POLICY,**selected,crop_reference=crop,parameter_owner='original-static-MOD_Kavg_Szym',dynamic_state_owner='existing-original-managed-crop-root-thermal-groundwater-and-constituent-owners',new_physical_inventory=False,native_components_redesigned=False,source_only_not_runtime_qualified=True)

def project_selection(project):
 if not project.input_directory or project.macro:return None
 return selection(project.input_directory,original_output=project.original_output)

def metadata(project):
 q=project_selection(project)
 if q is None:return None
 from mean7_thermal_boundary65 import macro_parent
 return dict(**q,source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),existing_dispatch_source_sha256=hashlib.sha256(Path(__file__).with_name('mean7_thermal_boundary65.py').read_bytes()).hexdigest(),existing_macro_parent=macro_parent(project),build_identity_owner='mean7_crop_boundary66',immutable_input_owner='existing complete mean7 matrix, explicit crop reference and project input binding')

# NEVER MERGE crop-boundary66 source ownership negative
