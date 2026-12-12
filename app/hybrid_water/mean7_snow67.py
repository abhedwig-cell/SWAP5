"""Bounded source composition of existing Snow state and immutable mean7 inputs.

This selects existing owners. It adds no conductivity law or physical state and
does not establish runtime/scientific qualification.
"""
from pathlib import Path
import hashlib

POLICY='original-explicit-mean7-snow-groundwater-composition67-v1'
PARENTS={
 'water':dict(codec='S5WGI000',sha256='99e1d0b84d20161fa83662d586eec873ef4b4b7712d6ae8f2a195974b8f659ec'),
 'cde':dict(codec='S5GTC001',sha256='38a7460e326417924944de0593ee1ffa7d7bff79ff51a54e7a4c819358e79a3a')}


def selection(directory,selectors=None,original_output=True):
 from experimental_project import switches
 s=switches((Path(directory)/'swap.swp').read_text(encoding='cp1252')) if selectors is None else selectors
 if s.get('SWKMEAN')!=7 or s.get('SWSNOW')!=1:return None
 from mean7_snow_boundary69 import selection as snow_boundary_selection
 snow_boundary=snow_boundary_selection(directory,s,original_output)
 if snow_boundary is not None:return snow_boundary
 if s.get('SWCROP')==1:
  from mean7_snow_crop68 import selection as snow_crop_selection
  return snow_crop_selection(directory,s,original_output)
 domain=dict(SWMACRO={0},SWTILL={0},SWKIMPL={0},SWSOPHY={0},SWSOLU={0,1},SWHYST={0},SWSNOW={1},SWFROST={0},SWHEA={1},SWCALT={2},SWCROP={0},SWMETDETAIL={0},SWBBCFILE={0},SWDISCRVERT={0},SWBR={0},SWIRFIX={0},SWDRA={1},SWBOTB={1})
 if original_output is False or any(s.get(k,0 if k in ('SWTILL','SWBR') else None) not in v for k,v in domain.items()):
  raise ValueError('Outside bounded mean7 Snow67 composition')
 return dict(policy=POLICY,bottom=1,drainage=1,kind='cde' if s['SWSOLU'] else 'water',swhea=1,swcalt=2,
  parameter_owner='original-static-MOD_Kavg_Szym',dynamic_state_owner='existing-original-Snow-thermal-groundwater-and-constituent-owners',
  new_physical_inventory=False,native_components_redesigned=False,source_only_not_runtime_qualified=True)


def project_selection(project):
 if not project.input_directory or project.macro:return None
 return selection(project.input_directory,original_output=project.original_output)


def macro_parent(project):
 q=project_selection(project)
 return None if q is None else dict(PARENTS[q['kind']])


def native_magic(project):
 q=project_selection(project)
 if q is None:return None
 if q['kind']=='water':
  from mean7_table60_native import MAGIC
  return MAGIC
 from mean7_constituents61_native import CODECS
 return CODECS[q['kind']]


def metadata(project):
 q=project_selection(project)
 if q is None:return None
 return dict(**q,build_identity_owner='mean7_snow67',source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
  existing_macro_parent=macro_parent(project),immutable_input_owner='existing complete mean7 matrix and project input binding',
  snow_cache_owner='original heacon/heacap/tetop/tebot checkpoint; previous accepted thermal coefficients retained')
