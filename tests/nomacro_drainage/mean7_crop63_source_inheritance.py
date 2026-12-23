"""Exact bounded crop63 composition delta against genuinely admitted thermal62."""
from pathlib import Path
import hashlib,subprocess
PARENT='b55c81c0e1f9a23c02f519f166abfbf492c02b8f'
REVIEWED='4ef62f267b2b37be99aa9403f7cb84342202d55e'
PREFIX='app/hybrid_water/'
PROGRAM_FILES={PREFIX+n for n in ('daily_host.py','experimental_project.py','mean7_constituents61.py','mean7_crop63.py','mean7_crop63_native_guard.py','mean7_dispatch61.py','mean7_table60.py')}
H=lambda b:hashlib.sha256(b).hexdigest()


def production(repository=None):
 R=Path(repository) if repository else Path(__file__).resolve().parents[2]
 g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=g('rev-parse','HEAD').decode().strip()
 assert set(g('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines())==PROGRAM_FILES
 edits={
 'daily_host.py':[("    from mean7_crop63 import project_selection as crop63_selection\n    crop63=crop63_selection(project)\n    if crop63 is not None:build_identity['mean7_crop63']=crop63\n",'')],
 'experimental_project.py':[("    from mean7_crop63 import selection as crop63_selection\n    if crop63_selection(directory,selected,original_output) is not None:\n        root_controls.update(SWGERM={None,0,2},SWTSUM={None,0,1})\n",'')],
 'mean7_table60.py':[("    from mean7_crop63 import selection as crop_selection\n    crop63=crop_selection(directory,selected,original_output)\n    if crop63 is not None:domain['SWCROP']={1}\n",'')],
 'mean7_constituents61.py':[(" from mean7_crop63 import selection as crop_selection\n crop63=crop_selection(directory,s,original_output)\n if crop63 is not None:domain['SWCROP']={1}\n",'')],
 'mean7_dispatch61.py':[
  (' from mean7_crop63 import apply_build as crop_build\n patched=crop_build(output,reference,project,patched)\n',''),
  (' patched=thermal_build(output,project,patched)\n from mean7_crop63_native_guard import apply_build as crop_guard\n return crop_guard(output,project,patched)\n',' return thermal_build(output,project,patched)\n'),
  (" from mean7_crop63 import project_selection\n if project_selection(project) is not None:\n  # Invert the outer crop layer before validating its exact thermal parent.\n  # Reapplying the thermal day splice around an unremoved crop day splice\n  # would otherwise reverse their order and reject the genuine postimage.\n  from pathlib import Path\n  from mean7_crop63_native_guard import parent as crop_parent\n  from mean7_thermal62_native_guard import parent as thermal_parent\n  thermal_parent(crop_parent((Path(bundle)/'swap.f90').read_text(encoding='cp1252')))\n else:validate_thermal_sources(bundle,project)\n from mean7_crop63 import validate_bundle as validate_crop\n validate_crop(bundle,reference,project,identity)\n from mean7_crop63_native_guard import validate_sources as validate_crop_guard\n validate_crop_guard(bundle,project)\n",' validate_thermal_sources(bundle,project)\n')]
 }
 rows={}
 for path in sorted(PROGRAM_FILES):
  raw=g('cat-file','blob','HEAD:'+path);assert raw==g('cat-file','blob',REVIEWED+':'+path)
  name=Path(path).name
  if name not in edits:
   assert subprocess.run(['git','cat-file','-e',PARENT+':'+path],cwd=R,capture_output=True).returncode!=0
   rows[path]=dict(sha256=H(raw),new_module=True,role='Explicit authentic crop/reference input and existing accepted root-units composition' if name=='mean7_crop63.py' else 'Read-only restored and day-return finite crop/root owner boundary; no state writes or new store')
   continue
  old=g('cat-file','blob',PARENT+':'+path);restored=raw;changes=[]
  for new,prior in edits[name]:
   new,prior=new.encode(),prior.encode();assert restored.count(new)==1,(name,new)
   restored=restored.replace(new,prior,1);changes.append(dict(new_fragment=new.decode(),parent_fragment=prior.decode()))
  assert restored==old,name
  rows[path]=dict(sha256=H(raw),parent_sha256=H(old),exact_literal_replacements=changes,whole_parent_inverse_exact=True)
 patch='reference/swap-4.3.1/patches/NOMACRO-ROOT-MASS-CONCENTRATION-01/source.py'
 assert g('cat-file','blob','HEAD:'+patch)==g('cat-file','blob','63a6b5741dbd9ddb551025f4aceedfa32794f131:'+patch)
 assert not g('diff','--name-only',PARENT,'HEAD','--','src','tools','reference')
 assert g('rev-parse','HEAD').decode().strip()==head
 return dict(status='CURRENT63_EXACT_REVIEWED_EXPLICIT_CROP_REFERENCE_AND_READONLY_ROOT_STATE_GATE_WHOLE_THERMAL62_PARENT_SOURCE_INVERSES_PASS',
             actual_candidate=head,actual_parent=PARENT,actual_reviewed_production_source=REVIEWED,production_files=rows,
             whole_src_tools_reference_unchanged=True,new_crop_or_heat_equations_implemented=False,
             accepted_named_root_mass_concentration_reference_composed=True,original_root_reference_defect_not_relabelled_as_correct=True,
             new_physical_stores=False,native_layout_changed=False,heat_energy_PDE_equivalence_claimed=False,
             old_SOURCE_BUILD_checkpoint_or_reader_identity_rebound=False,acceptance_limits_relaxed=False,
             excluded_tillage9_model_or_negative_selections=0,compiler_executions=0,model_executions=0,canonical_admission=False)
