"""Bounded explicit mean7 lower-boundary composition; existing dynamic owners only."""
from pathlib import Path
import hashlib
POLICY='original-explicit-mean7-lower-boundary-state-composition64-v1'
PAIRS={(1,1),(1,2),(1,5),(1,8),(0,6)}
PARENTS={'cde':dict(codec='S5GWC001',sha256='a9812be3548678f4f45fae1dc33a235bae70b383ef295f60415c641e4443f4ec'),
         'age':dict(codec='S5GAO001',sha256='4f6c534f96b27f8ff1cddab1583c01ec9d25a1a78b0e491f1f3c15c40c240703')}

def selection(directory,selectors=None,original_output=True):
 from experimental_project import switches
 directory=Path(directory);s=switches((directory/'swap.swp').read_text(encoding='cp1252')) if selectors is None else selectors
 if s.get('SWKMEAN')!=7 or (s.get('SWDRA'),s.get('SWBOTB')) not in PAIRS:return None
 domain=dict(SWMACRO={0},SWTILL={0},SWKIMPL={0},SWSOPHY={0},SWSOLU={0,1,2},SWHYST={0},SWSNOW={0},SWFROST={0},SWHEA={0},SWCALT={1,2},SWCROP={0},SWMETDETAIL={0},SWBBCFILE={0},SWDISCRVERT={0},SWBR={0},SWIRFIX={0})
 if original_output is False or any(s.get(k,0 if k in ('SWTILL','SWBR') else None) not in v for k,v in domain.items()):raise ValueError('Outside bounded mean7 lower-boundary64 composition')
 return dict(policy=POLICY,bottom=s['SWBOTB'],drainage=s['SWDRA'],kind='age' if s['SWSOLU']==2 else 'cde' if s['SWSOLU']==1 else 'water',swhea=0,swcalt=s['SWCALT'],parameter_owner='original-static-MOD_Kavg_Szym',dynamic_state_owner='existing-original-groundwater-hydraulic-and-constituent-owners' if s['SWBOTB']==1 and s['SWSOLU'] else 'existing-original-water-and-constituent-owners',new_physical_inventory=False,native_layout_changed=False,source_only_not_runtime_qualified=True)

def project_selection(project):
 if not project.input_directory or project.macro:return None
 return selection(project.input_directory,original_output=project.original_output)

def macro_parent(project):
 q=project_selection(project)
 return PARENTS[q['kind']] if q is not None and q['bottom']==1 and q['kind'] in PARENTS else None

def native_magic(project):
 q=project_selection(project)
 if q is None or q['bottom']!=1 or q['kind'] not in PARENTS:return None
 from mean7_constituents61_native import CODECS
 return CODECS[q['kind']]

def metadata(project):
 q=project_selection(project)
 if q is None:return None
 return dict(**q,source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),existing_macro_parent=macro_parent(project),immutable_input_owner='existing full mean7 input SHA256 binding, including actual complete swap.swp and original matrix bytes')

# NEVER MERGE boundary64 source ownership negative
