"""Exact default-source inverse for adding an opt-in numerical signature only."""
from pathlib import Path
import hashlib,subprocess
R=Path(__file__).resolve().parents[2];PATH='app/hybrid_water/external_coefficients55.py'
SOURCE='385bf58c4b5ec757dc2475fed8042b1444afd7fa'
BINDING_BEFORE=" return H(json.dumps(dict(inputs=list(project.input_inventory),policy=POLICY,nodes=project.nodes),sort_keys=True,separators=(',',':')).encode())\n"
BINDING_AFTER=" details=dict(inputs=list(project.input_inventory),policy=POLICY,nodes=project.nodes)\n numerical=getattr(project,'water_polish_policy','strict-water-always-polish-v1')\n if numerical!='strict-water-always-polish-v1':details['water_polish_policy']=numerical\n return H(json.dumps(details,sort_keys=True,separators=(',',':')).encode())\n"
GUARD_BEFORE=" if identity.get('external_coefficient55')!=expected:raise ValueError('Foreign external coefficient55 policy/provider')\n"
GUARD_AFTER=" if identity.get('external_coefficient55')!=expected:\n  from coefficient55_polish_source_bridge import unchanged_metadata\n  if not unchanged_metadata(identity.get('external_coefficient55'),expected,project):raise ValueError('Foreign external coefficient55 policy/provider')\n"

def unchanged_metadata(actual,expected,project):
 from external_coefficients55 import enabled
 if not enabled(project) or project.water_polish_policy!='strict-water-always-polish-v1' or not isinstance(actual,dict) or not isinstance(expected,dict):return False
 original=subprocess.check_output(['git','show',SOURCE+':'+PATH],cwd=R)
 assert original.count(BINDING_BEFORE.encode())==original.count(GUARD_BEFORE.encode())==1
 current=(R/PATH).read_bytes().replace(b'\r\n',b'\n')
 assert current==original.replace(BINDING_BEFORE.encode(),BINDING_AFTER.encode(),1).replace(GUARD_BEFORE.encode(),GUARD_AFTER.encode(),1),'Changed default coefficient provider beyond explicit numerical signature/source-reader bridge'
 retained={hashlib.sha256(original).hexdigest(),hashlib.sha256(original.replace(b'\n',b'\r\n')).hexdigest()}
 if actual.get('backend_sha256') not in retained:return False
 return dict(expected,backend_sha256=actual['backend_sha256'])==actual


DEFAULT_SOURCE='73006c6b1655b324412f60417ac2cc4f950bffdf'

def compatible_source_file(name,actual_sha,project):
 """Retain genuine default builds only across these exact opt-in additions.

 The full current file must be the pinned parent plus the enumerated changes.
 This neither edits BUILD nor authorizes the new policy using an old build.
 """
 from external_coefficients55 import enabled
 if not enabled(project):return False
 from coefficient55_water_polish import POLICY as RETRY_POLICY
 if project.water_polish_policy not in ('strict-water-always-polish-v1',RETRY_POLICY):return False
 if name=='daily_host.py':
  changes=[
   ('WATER_POLISH_POLICIES = (ALWAYS_WATER_POLISH, INTERIOR_WATER_POLISH, RIA12_WATER_POLISH, RIA12_AQUIFER_STOCK_PRECISION_V2, TILLAGE48_WATER_POLISH, TILLAGE48_POND_POLISH, TILLAGE48_CAUCHY_POLISH)\n',
    'from coefficient55_water_polish import POLICY as COEFFICIENT55_WATER_POLISH\nWATER_POLISH_POLICIES = (ALWAYS_WATER_POLISH, INTERIOR_WATER_POLISH, RIA12_WATER_POLISH, RIA12_AQUIFER_STOCK_PRECISION_V2, TILLAGE48_WATER_POLISH, TILLAGE48_POND_POLISH, TILLAGE48_CAUCHY_POLISH,COEFFICIENT55_WATER_POLISH)\n'),
   ('    patched=coefficient_build(output,donor_build,project,patched)\n',
    '    patched=coefficient_build(output,donor_build,project,patched)\n    from coefficient55_water_polish import apply_build as coefficient_polish_build\n    patched=coefficient_polish_build(output,donor_build,project,patched)\n'),
   ("    if coefficient is not None:build_identity['external_coefficient55']=coefficient\n",
    "    if coefficient is not None:build_identity['external_coefficient55']=coefficient\n    from coefficient55_water_polish import metadata as coefficient_polish_metadata\n    coefficient_polish=coefficient_polish_metadata(project)\n    if coefficient_polish is not None:build_identity['coefficient55_water_polish']=coefficient_polish\n")]
 elif name=='experimental_project.py':
  changes=[
   ('    from daily_host import ALWAYS_WATER_POLISH, RIA12_WATER_POLISH, RIA12_AQUIFER_STOCK_PRECISION_V2, TILLAGE48_WATER_POLISH, TILLAGE48_POND_POLISH, TILLAGE48_CAUCHY_POLISH\n',
    '    from daily_host import ALWAYS_WATER_POLISH, RIA12_WATER_POLISH, RIA12_AQUIFER_STOCK_PRECISION_V2, TILLAGE48_WATER_POLISH, TILLAGE48_POND_POLISH, TILLAGE48_CAUCHY_POLISH,COEFFICIENT55_WATER_POLISH\n'),
   ('    if polish not in (ALWAYS_WATER_POLISH, RIA12_WATER_POLISH, RIA12_AQUIFER_STOCK_PRECISION_V2, TILLAGE48_WATER_POLISH, TILLAGE48_POND_POLISH, TILLAGE48_CAUCHY_POLISH):\n',
    '    if polish not in (ALWAYS_WATER_POLISH, RIA12_WATER_POLISH, RIA12_AQUIFER_STOCK_PRECISION_V2, TILLAGE48_WATER_POLISH, TILLAGE48_POND_POLISH, TILLAGE48_CAUCHY_POLISH,COEFFICIENT55_WATER_POLISH):\n'),
   ('    coefficient_enabled(project)\n    return project\n',
    '    coefficient_enabled(project)\n    from coefficient55_water_polish import require_project as require_coefficient_polish\n    require_coefficient_polish(project)\n    return project\n')]
 else:return False
 original_source=DEFAULT_SOURCE
 if project.water_polish_policy==RETRY_POLICY:
  original_source='cb6156017e8be286336b3c7b90dfd9f836ff3654'
  changes=[]
 if name=='daily_host.py':
  changes += [
   ('from coefficient55_water_polish import POLICY as COEFFICIENT55_WATER_POLISH\n',
    'from coefficient55_water_polish import POLICY as COEFFICIENT55_WATER_POLISH\nfrom coefficient55_affine_polish import POLICY as COEFFICIENT55_AFFINE_POLISH\n'),
   ('TILLAGE48_CAUCHY_POLISH,COEFFICIENT55_WATER_POLISH)\n','TILLAGE48_CAUCHY_POLISH,COEFFICIENT55_WATER_POLISH,COEFFICIENT55_AFFINE_POLISH)\n'),
   ('    patched=coefficient_polish_build(output,donor_build,project,patched)\n',
    '    patched=coefficient_polish_build(output,donor_build,project,patched)\n    from coefficient55_affine_polish import apply_build as coefficient_affine_build\n    patched=coefficient_affine_build(output,donor_build,project,patched)\n'),
   ("    if coefficient_polish is not None:build_identity['coefficient55_water_polish']=coefficient_polish\n",
    "    if coefficient_polish is not None:build_identity['coefficient55_water_polish']=coefficient_polish\n    from coefficient55_affine_polish import metadata as coefficient_affine_metadata\n    coefficient_affine=coefficient_affine_metadata(project)\n    if coefficient_affine is not None:build_identity['coefficient55_affine_polish']=coefficient_affine\n")]
 else:
  changes += [
   ('TILLAGE48_CAUCHY_POLISH,COEFFICIENT55_WATER_POLISH\n','TILLAGE48_CAUCHY_POLISH,COEFFICIENT55_WATER_POLISH,COEFFICIENT55_AFFINE_POLISH\n'),
   ('TILLAGE48_CAUCHY_POLISH,COEFFICIENT55_WATER_POLISH):\n','TILLAGE48_CAUCHY_POLISH,COEFFICIENT55_WATER_POLISH,COEFFICIENT55_AFFINE_POLISH):\n'),
   ('    require_coefficient_polish(project)\n    return project\n',
    '    require_coefficient_polish(project)\n    from coefficient55_affine_polish import require_project as require_coefficient_affine\n    require_coefficient_affine(project)\n    return project\n')]
 path='app/hybrid_water/'+name
 original=subprocess.check_output(['git','show',original_source+':'+path],cwd=R)
 retained={hashlib.sha256(original).hexdigest(),hashlib.sha256(original.replace(b'\n',b'\r\n')).hexdigest()}
 if actual_sha not in retained:return False
 reconstructed=original
 for before,after in changes:
  if reconstructed.count(before.encode())!=1:return False
  reconstructed=reconstructed.replace(before.encode(),after.encode(),1)
 return (R/path).read_bytes().replace(b'\r\n',b'\n')==reconstructed
