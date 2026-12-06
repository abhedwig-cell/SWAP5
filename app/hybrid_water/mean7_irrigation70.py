"""Strict existing mean7/fixed-irrigation composition; source selection is not qualification."""
from pathlib import Path
import hashlib
POLICY='original-explicit-mean7-fixed-irrigation-composition70-v1'
CDE_PARENT='a18531a6ac349102bf8c6d265fc98aa4ff1d9fd4c59072728bba628cda8d1713'
H=lambda b:hashlib.sha256(b).hexdigest()

def selection(directory,selectors=None,original_output=True):
 from experimental_project import switches
 directory=Path(directory)
 s=switches((directory/'swap.swp').read_text(encoding='cp1252')) if selectors is None else selectors
 if (s.get('SWKMEAN'),s.get('SWIRFIX'))!=(7,1):return None
 domain=dict(SWMACRO={0},SWTILL={0},SWKIMPL={0},SWSOPHY={0},SWSOLU={0,1,2},SWHYST={0},SWSNOW={0},SWFROST={0},SWHEA={0},SWCALT={1,2},SWCROP={0},SWDRA={1},SWBOTB={6},SWBBCFILE={0},SWMETDETAIL={0},SWDISCRVERT={0},SWBR={0},SWIRGFIL={0,1})
 if original_output is False or any(s.get(k,0 if k in ('SWTILL','SWBR') else None) not in v for k,v in domain.items()):raise ValueError('Outside bounded mean7 fixed-irrigation70 composition')
 if s['SWSOLU'] and (s.get('SWSP'),s.get('SWDC'))!=(0,0):raise ValueError('Mean7 fixed-irrigation70 selects conservative CDE or original AGE only')
 return dict(policy=POLICY,kind='age' if s['SWSOLU']==2 else 'cde' if s['SWSOLU']==1 else 'water',external=s['SWIRGFIL'],parameter_owner='original-static-MOD_Kavg_Szym',dynamic_state_owner='existing-original-water-irrigation-and-constituent-owners',new_physical_inventory=False,native_components_redesigned=False,source_only_not_runtime_qualified=True)

def project_selection(project):
 if not project.input_directory or project.macro:return None
 return selection(project.input_directory,original_output=project.original_output)

def metadata(project):
 q=project_selection(project)
 return None if q is None else dict(**q,source_sha256=H(Path(__file__).read_bytes()),immutable_input_owner='existing complete mean7 matrix and full project input binding',whole_original_CDE_parent_LF_sha256=CDE_PARENT if q['kind']=='cde' else None)

def cde_source(text):
 from mean7_constituents61_chemical_state import changes
 text=text.replace('\r\n','\n')
 if H(text.encode('cp1252'))!=CDE_PARENT:raise ValueError('Foreign complete original fixed-irrigation70 CDE parent')
 for before,after in changes():
  if text.count(before)!=1 or after in text:raise ValueError('Foreign fixed-irrigation70 read-only CDE preimage')
  text=text.replace(before,after,1)
 return text

def cde_parent(text):
 from mean7_constituents61_chemical_state import changes
 actual=text.replace('\r\n','\n');text=actual
 for before,after in reversed(changes()):
  if text.count(after)!=1:raise ValueError('Foreign fixed-irrigation70 read-only CDE witness')
  text=text.replace(after,before,1)
 if H(text.encode('cp1252'))!=CDE_PARENT or cde_source(text)!=actual:raise ValueError('Changed original fixed-irrigation70 CDE beyond read-only witness')
 return text
