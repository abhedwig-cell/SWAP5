"""Byte-preserve a bounded selected raw batch; no scientific PASS inference."""
import argparse,hashlib,json,zipfile
from pathlib import Path
from run import ROOT,sha
from preserve_representative import RAW,CENTRAL

def main():
 p=argparse.ArgumentParser();p.add_argument('--name',required=True);p.add_argument('--patterns',nargs='+',required=True);a=p.parse_args()
 assert a.name.startswith('PRIORITY04_')and '/'not in a.name and '\\'not in a.name
 files={}
 for pattern in a.patterns:
  found=list(RAW.glob(pattern));assert found,pattern
  for directory in found:
   for path in directory.rglob('*'):
    if path.is_file():files['raw/'+path.relative_to(RAW).as_posix()]=path
 # Preserve actual generated/recompiled source bytes and their small includes.
 for label,path in list(files.items()):
  if path.name!='result.json':continue
  d=json.loads(path.read_text())
  for record in d.get('records',[]):
   for name,expected in record.get('inputs',{}).items():
    source=ROOT/name
    assert source.is_file()and sha(source)==expected,name
    files['producer/'+expected+'/'+source.name]=source
  for row in d.get('objects',[]):
   name=row.get('compiled_snapshot')
   if not name:continue
   source=Path(name)
   assert source.exists()and sha(source)==row['source_sha256'],name
   files['producer/'+sha(source)+'/'+source.name]=source
   for include in source.parent.glob('*.inc'):
    files['producer/'+sha(include)+'/'+include.name]=include
 for name in ('src/runtime/mod_fmr_macropore_core_profile.f90','src/process/macropore/mod_ppa_wu05a6_saturated_exchange_rate.f90','src/process/macropore/mod_ppa_wu05a15_exchange_derivative.f90','tests/macro_core/andelst.py','tests/macro_core/andelst_initial_case.f90','integration/macro-core-priority04/PERIOD_RESIDUAL_CONTRACT.md','integration/macro-core-priority04/SATURATED_EQUILIBRIUM_CONTRACT.md'):
  files['source/'+name]=ROOT/name
 for name in ('tests/macro_core/perched_bottom_contract.inc','integration/macro-core-priority04/PERCHED_MATRIX_PHASE_CONTRACT.md','src/process/macropore/mod_ppa_wu05a6_rate_bundle.f90','src/process/macropore/mod_ppa_wu05a6_saturated_sources.f90'):
  files['source/'+name]=ROOT/name
 for name in ('tests/macro_core/independent_application.py','tests/macro_core/independent_application.inc','integration/macro-core-priority04/INDEPENDENT_APPLICATION_CONTRACT.md'):
  files['source/'+name]=ROOT/name
 for name in ('src/runtime/mod_macropore_single_column_runtime.f90','integration/macro-core-priority04/SOURCE_WINDOW_PROPOSAL_CONTRACT.md','tests/macro_core/source_window_lifecycle.py','tests/macro_core/original_refusal_diagnostic.py'):
  files['source/'+name]=ROOT/name
 for name in ('src/adapter/mod_fmr_macropore_restart_container.f90','src/adapter/mod_fmr_macropore_surface_restart_file.f90','src/runtime/mod_fmr_production_application_bootstrap.f90','src/runtime/mod_fmr_serialized_multiswap_runtime.f90','src/runtime/mod_fmr_serialized_reference_backend.f90','tests/macro_core/andelst_bootstrap_probe.inc','tests/macro_core/original_fixed_crop_forcing.f90','tests/macro_core/certified_native_controls.py','tests/macro_core/certified_original_period.py','tests/macro_core/inclusive_period_component.py','integration/macro-core-priority04/HARVEST_ENDPOINT_CONTRACT.md','integration/macro-core-priority04/CERTIFIED_NATIVE_CONTRACT.md'):
  files['source/'+name]=ROOT/name
 target=CENTRAL/(a.name+'_EVIDENCE.zip');manifest=[];bodies=set()
 for name in ('src/process/macropore/mod_macropore_hydraulic_wall_exchange.f90','src/process/macropore/mod_macropore_hydraulic_wall_rates.f90','src/process/macropore/mod_ppa_wu05a6_sorptivity_rate.f90','tests/macro_core/hydraulic_wall_component.py','tests/macro_core/hydraulic_wall_component.f90','tests/macro_core/certified_boundary_cold.py','integration/macro-core-priority04/HYDRAULIC_WALL_CONTRACT.md'):
  files['source/'+name]=ROOT/name
 for name in ('tests/macro_core/portable_core.py','tests/macro_core/verify_portable_ci.py','tests/macro_core/package_portable_core.py','tests/macro_core/run.py','tests/macro_core/representative_core.py','tests/macro_core/groundwater_drainage_contract.inc','integration/macro-core-priority04/PORTABLE_CORE_CONTRACT.md','.github/workflows/optional-macro-core-portable.yml'):
  files['source/'+name]=ROOT/name
 for name in ('tests/macro_core/matrix_phase_short.py','tests/macro_core/groundwater_topology_contract.py','tests/macro_core/package_matrix_phase.py','src/solver/mod_b111_profile_groundwater_projection.f90','integration/macro-core-priority04/GROUNDWATER_TOPOLOGY_CONTRACT.md'):
  files['source/'+name]=ROOT/name
 for name in ('tests/macro_core/certified_final_window.py','tests/macro_core/hydraulic_grid_check.py','tests/macro_core/package_hydraulic_full.py','tests/macro_core/canonical_feedback.py','tests/macro_core/canonical_bootstrap.py'):
  files['source/'+name]=ROOT/name
 for name in ('tests/macro_core/verify_macro_science_archive.py','integration/macro-core-priority04/ADMISSION_INPUTS.json','integration/macro-core-priority04/RELEASE_SCOPE.md'):
  files['source/'+name]=ROOT/name
 missing=[str(path)for path in files.values()if not path.is_file()]
 assert not missing,missing
 with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,path in sorted(files.items()):
   b=path.read_bytes();h=hashlib.sha256(b).hexdigest();member='bodies/'+h
   if h not in bodies:z.writestr(member,b);bodies.add(h)
   manifest.append(dict(path=name,bytes=len(b),sha256=h,member=member))
  z.writestr('manifest.json',json.dumps(dict(files=manifest),indent=2)+'\n')
 with zipfile.ZipFile(target)as z:
  for row in manifest:
   b=z.read(row['member']);assert len(b)==row['bytes']and hashlib.sha256(b).hexdigest()==row['sha256']
 receipt=dict(archive=target.name,bytes=target.stat().st_size,sha256=sha(target),files=len(files),all_bodies_verified=True,scope='Storage proof only; original scientific positive/negative/censor roles in the raw receipts retained, no automatic qualification.')
 (CENTRAL/(a.name+'_STORAGE_RECEIPT.json')).write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
if __name__=='__main__':main()
