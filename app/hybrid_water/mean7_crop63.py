"""Explicit crop/reference input contract; source-only until owning qualification."""
from pathlib import Path
import hashlib,json,re
CONTROL='mean7-crop-reference.json'
SCHEMA='swap5-mean7-crop-reference-63-v1'
REFERENCE={1:('maize.crp','SWGERM',2,'original-simple-crop-v1','2fe2fd36d0d6901775278ee7288d04d95db09b3c1fc3b20b7ee00b7dcbc8aa33'),2:('grass.crp','SWTSUM',1,'corrected-root-mass-concentration-kg-m3-mean7-v1','d7caaba0c75ff39c3637469840210b22eeec13045974e6c7199c2d63a566a616')}
H=lambda b:hashlib.sha256(b).hexdigest()
def selection(directory,selectors=None,original_output=True):
 directory=Path(directory);path=directory/CONTROL
 if not path.exists():return None
 if path.is_symlink() or not path.is_file() or path.stat().st_size>4096:raise ValueError('Foreign mean7 crop reference input')
 from experimental_project import switches,crop_entries
 text=(directory/'swap.swp').read_text(encoding='cp1252');selected=switches(text) if selectors is None else selectors
 domain=dict(SWMACRO={0},SWTILL={0},SWKIMPL={0},SWKMEAN={7},SWCROP={1},SWHEA={1},SWCALT={1,2},SWDRA={1},SWBOTB={6},SWSOLU={0,1,2},SWHYST={0},SWSNOW={0},SWFROST={0},SWIRFIX={0})
 from mean7_crop_boundary66 import boundary_domain as crop_boundary_domain
 from mean7_snow_crop68 import boundary_domain as snow_crop_domain
 from mean7_snow_boundary69 import boundary_domain as snow_boundary_domain
 snow_boundary=snow_boundary_domain(selected,original_output)
 snow_crop=snow_boundary if snow_boundary is not None else snow_crop_domain(selected,original_output)
 composed=snow_crop if snow_crop is not None else crop_boundary_domain(selected,original_output)
 if snow_crop is not None:domain['SWSNOW']={1}
 if composed is not None:domain.update(SWDRA={composed['drainage']},SWBOTB={composed['bottom']})
 if original_output is False or any(selected.get(k,0 if k=='SWTILL' else None) not in v for k,v in domain.items()):raise ValueError('Outside bounded mean7 crop63 composition')
 raw=path.read_bytes()
 try:q=json.loads(raw)
 except (ValueError,UnicodeError) as error:raise ValueError('Invalid mean7 crop reference JSON') from error
 keys={'schema','reference_policy','crop_file','crop_type','original_crop_sha256','timing_override','role'}
 if not isinstance(q,dict) or set(q)!=keys or q['schema']!=SCHEMA or type(q['crop_type']) is not int or q['crop_type'] not in REFERENCE:raise ValueError('Foreign mean7 crop reference schema')
 filename,selector,original,policy,pin=REFERENCE[q['crop_type']]
 if (q['crop_file']!=filename or q['reference_policy']!=policy or q['original_crop_sha256']!=pin or q['role']!='LABELLED_SYNTHETIC_SOFTWARE_FIXTURE_NOT_FIELD_CALIBRATION' or q['timing_override']!=dict(selector=selector,original=original,value=0)):
  raise ValueError('Foreign mean7 crop/reference/timing selection')
 entries=crop_entries(text)
 if entries!=[(Path(filename).stem,str(q['crop_type']))]:raise ValueError('Mean7 crop63 requires its single explicit crop occurrence')
 if q['crop_type']==2 and selected['SWCALT']!=2:raise ValueError('Original physical oxygen2 crop requires numerical heat')
 crop=directory/filename
 if not crop.is_file() or crop.is_symlink():raise ValueError('Missing actual mean7 crop source input')
 current=crop.read_bytes();body=current.decode('cp1252');pattern=r'(?m)^([ \t]*'+selector+r'[ \t]*=[ \t]*)0(?=[ \t]*(?:!|$))'
 restored,count=re.subn(pattern,lambda m:m[1]+str(original),body)
 if count!=1 or H(restored.encode('cp1252'))!=pin:raise ValueError('Changed original crop beyond explicit immediate-emergence fixture switch')
 return dict(policy='explicit-crop-root-heat-mean7-63-v1',reference_policy=policy,crop_type=q['crop_type'],crop_file=filename,actual_crop_sha256=H(current),original_crop_sha256=pin,input_control=CONTROL,input_control_sha256=H(raw),timing_override=q['timing_override'],historical_field_calibration=False,new_physical_inventory=False,source_only_not_runtime_qualified=True)

def project_selection(project):
 if not project.input_directory:return None
 return selection(project.input_directory,original_output=project.original_output)

def expected_crop_source(reference,project):
 q=project_selection(project)
 if q is None:return None
 import importlib.util,io,zipfile
 root=Path(__file__).resolve().parents[2]
 raw=(Path(reference)/'build/swap-selected/MOD_cropdevelopment.f90').read_bytes()
 manifest=json.loads((root/'reference/swap-4.3.1/patches/NOMACRO-ROOT-MASS-CONCENTRATION-01/manifest.json').read_bytes())
 archive=(Path(reference)/'distribution/SWAP_4.3.1/tools/SWAP/source/SWAP.ZIP').read_bytes()
 if H(archive)!=manifest['original_archive_sha256']:raise ValueError('Foreign original crop source archive')
 with zipfile.ZipFile(io.BytesIO(archive)) as z:original=z.read('SWAP/MOD_cropdevelopment.f90')
 if H(original)!=manifest['original_module_sha256']:raise ValueError('Foreign original crop source for explicit reference63')
 original_text=original.decode('cp1252').replace('\r\n','\n')
 prepared,count=re.subn(r'(?ms)^!DEC\$ IF DEFINED \(multiswap\)\n.*?^!DEC\$ END IF\n','',original_text)
 text=raw.decode('cp1252').replace('\r\n','\n')
 if count!=3 or text!=prepared:raise ValueError('Foreign prepared crop source beyond exact inactive multiswap-block removal')
 old='            siccaploss = siccaploss + sicact'
 if text.count(old)!=1:raise ValueError('Foreign original crop management seam')
 text=text.replace(old,old+'\n            sicact = 0d0\n            siccap = 0d0',1)
 if q['crop_type']==2:
  path=root/'reference/swap-4.3.1/patches/NOMACRO-ROOT-MASS-CONCENTRATION-01/source.py'
  spec=importlib.util.spec_from_file_location('mean7_crop63_exact_root_units',path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
  text=module.source(text)
 return text

def apply_build(output,reference,project,patched):
 expected=expected_crop_source(reference,project)
 if expected is None:return patched
 path=Path(output)/'MOD_cropdevelopment.f90'
 if 'MOD_cropdevelopment' not in patched or not path.is_file():raise ValueError('Crop63 requires existing managed crop state owner')
 # Only the two accepted dimensional corrections differ from the existing
 # managed source, and only for the explicit WOFOST reference input.
 q=project_selection(project);actual=path.read_text(encoding='cp1252')
 if q['crop_type']==2:
  restored=expected.replace('wroot_node(1) / dz(1) - wroot_node_top(2)','wroot_node(1) / dz(1) - wroot_node_top(2) / dz(2)',1).replace('wroot_node_top(1:noddrz) * 1.0d-4 / 1.0d-2','wroot_node_top(1:noddrz) * 1.0d-4 / (1.0d-2 * dz(1:noddrz))',1)
  if actual!=restored:raise ValueError('Foreign managed crop source beyond explicit root units reference')
 elif actual!=expected:raise ValueError('Changed original simple-crop managed source')
 path.write_text(expected,encoding='cp1252');return patched

def validate_bundle(bundle,reference,project,identity):
 q=project_selection(project)
 if identity.get('mean7_crop63')!=q:raise ValueError('Foreign crop63 physical reference/input identity')
 if q is not None and (Path(bundle)/'MOD_cropdevelopment.f90').read_text(encoding='cp1252')!=expected_crop_source(reference,project):raise ValueError('Changed actual crop63 physical reference source')
