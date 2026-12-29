"""Bounded thermal/lower-boundary mean7 composition of existing state owners."""
from pathlib import Path
import hashlib
POLICY='original-explicit-mean7-thermal-lower-boundary-composition65-v1'
PAIRS={(1,1),(1,2),(1,5),(1,8),(0,6)}
PARENTS={
 'water-numerical':dict(codec='S5EGW001',sha256='b56ed9c4836dfd918d70b4ba4ed522e3406c8c989319f78728197300e953b4b3'),
 'cde':dict(codec='S5GWC001',sha256='a9812be3548678f4f45fae1dc33a235bae70b383ef295f60415c641e4443f4ec'),
 'age':dict(codec='S5GAO001',sha256='4f6c534f96b27f8ff1cddab1583c01ec9d25a1a78b0e491f1f3c15c40c240703')}


def selection(directory,selectors=None,original_output=True):
 from experimental_project import switches
 directory=Path(directory);s=switches((directory/'swap.swp').read_text(encoding='cp1252')) if selectors is None else selectors
 from mean7_snow_boundary69 import selection as snow_boundary_selection
 snow_boundary=snow_boundary_selection(directory,s,original_output)
 if snow_boundary is not None:return snow_boundary
 if s.get('SWKMEAN')!=7 or s.get('SWHEA')!=1 or (s.get('SWDRA'),s.get('SWBOTB')) not in PAIRS:return None
 from mean7_snow67 import selection as snow_selection
 snow=snow_selection(directory,s,original_output)
 if snow is not None:return snow
 if s.get('SWCROP')==1:
  from mean7_crop_boundary66 import selection as crop_boundary_selection
  return crop_boundary_selection(directory,s,original_output)
 domain=dict(SWMACRO={0},SWTILL={0},SWKIMPL={0},SWSOPHY={0},SWSOLU={0,1,2},SWHYST={0},SWSNOW={0},SWFROST={0},SWHEA={1},SWCALT={1,2},SWCROP={0},SWMETDETAIL={0},SWBBCFILE={0},SWDISCRVERT={0},SWBR={0},SWIRFIX={0})
 if original_output is False or any(s.get(k,0 if k in ('SWTILL','SWBR') else None) not in v for k,v in domain.items()):raise ValueError('Outside bounded mean7 thermal/lower-boundary65 composition')
 return dict(policy=POLICY,bottom=s['SWBOTB'],drainage=s['SWDRA'],kind='age' if s['SWSOLU']==2 else 'cde' if s['SWSOLU']==1 else 'water',swhea=1,swcalt=s['SWCALT'],parameter_owner='original-static-MOD_Kavg_Szym',dynamic_state_owner='existing-original-thermal-groundwater-and-constituent-owners',new_physical_inventory=False,native_components_redesigned=False,source_only_not_runtime_qualified=True)


def project_selection(project):
 if not project.input_directory or project.macro:return None
 return selection(project.input_directory,original_output=project.original_output)


def macro_parent(project):
 q=project_selection(project)
 if q is not None and q['policy']=='original-explicit-mean7-snow-crop-lower-boundary-composition69-v1':
  from mean7_snow_boundary69 import macro_parent as snow_boundary_parent
  return snow_boundary_parent(project)
 if q is None or q['bottom']!=1:return None
 if q['policy'] in ('original-explicit-mean7-snow-groundwater-composition67-v1','original-explicit-mean7-snow-crop-groundwater-composition68-v1'):
  from mean7_snow67 import macro_parent as snow_parent
  return snow_parent(project)
 if q['kind']=='water':return PARENTS['water-numerical'] if q['swcalt']==2 else None
 return PARENTS[q['kind']]


def native_magic(project):
 q=project_selection(project)
 if q is None or q['bottom']!=1:return None
 if q['kind']=='water':
  from mean7_table60_native import MAGIC
  return MAGIC
 from mean7_constituents61_native import CODECS
 return CODECS[q['kind']]


def metadata(project):
 q=project_selection(project)
 if q is None:return None
 if q['policy']=='original-explicit-mean7-snow-crop-lower-boundary-composition69-v1':
  from mean7_snow_boundary69 import metadata as snow_boundary_metadata
  return snow_boundary_metadata(project)
 if q['policy']=='original-explicit-mean7-snow-crop-groundwater-composition68-v1':
  from mean7_snow_crop68 import metadata as snow_crop_metadata
  return snow_crop_metadata(project)
 if q['policy'] in ('original-explicit-mean7-snow-groundwater-composition67-v1','original-explicit-mean7-snow-crop-groundwater-composition68-v1'):
  from mean7_snow67 import metadata as snow_metadata
  return snow_metadata(project)
 if q['policy']=='original-explicit-mean7-crop-lower-boundary-composition66-v1':
  from mean7_crop_boundary66 import metadata as crop_boundary_metadata
  return crop_boundary_metadata(project)
 return dict(**q,source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),existing_macro_parent=macro_parent(project),immutable_input_owner='existing complete mean7 matrix and project input binding')
