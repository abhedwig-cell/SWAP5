"""Identity-bound public composition of the unchanged105 B1/current instantaneous bridge."""
import json,pathlib,subprocess
from app.soil_energy105 import private_source
from app.soil_energy105.backend import LEGACY_FLAGS
from app.soil_energy110.bridge_source import render as bridge
H=private_source.H

def prepare(provider,output,compiler,commands):
 body,inverse=private_source.render();selected,selected_inverse=bridge();p=output/'private_b1_temperature.f90';p.write_bytes(body)
 cmd=[str(compiler),*LEGACY_FLAGS,'-I',str(provider/'swap-obj'),'-I',str(provider/'ttutil-obj'),'-J',str(output),'-c',str(p),'-o',str(output/'private_b1_temperature.o')];commands.append(cmd);q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60)
 (output/'private_b1_temperature.stdout').write_bytes(q.stdout);(output/'private_b1_temperature.stderr').write_bytes(q.stderr)
 if q.returncode:raise RuntimeError('Selected instantaneous-canopy B1 compile failed: '+q.stderr.decode(errors='replace'))
 return dict(contract='instantaneous-canopy-numeric-B1-private-transaction110-v1',legacy_flags=LEGACY_FLAGS,compiler_sha256=H(pathlib.Path(compiler).read_bytes()),original_provider_temperature_object_sha256=H((provider/'swap-obj/temperature.o').read_bytes()),derived_B1_source_sha256=H(body),derived_B1_object_sha256=H((output/'private_b1_temperature.o').read_bytes()),derived_B1_module_sha256=H((output/'mod_soiltemperature.mod').read_bytes()),selected_bridge_source_sha256=H(selected),B1_source_inverse=inverse,bridge_source_inverse=selected_inverse,original_archive_or_provider_modified=False,physical_equations_parameters_or_acceptance_limits_changed=False,cold_process_private_memory_equality=False,all_private_water_crop_state_qualified=False)

def validate(bundle,record):
 if record['contract']!='instantaneous-canopy-numeric-B1-private-transaction110-v1' or record['legacy_flags']!=LEGACY_FLAGS or record['original_archive_or_provider_modified'] is not False or record['physical_equations_parameters_or_acceptance_limits_changed'] is not False:raise ValueError('Unknown or altered explicit instantaneous-canopy private transaction')
 expected={'private_b1_temperature.f90':record['derived_B1_source_sha256'],'private_b1_temperature.o':record['derived_B1_object_sha256'],'mod_soiltemperature.mod':record['derived_B1_module_sha256'],'energy22_temperature.f90':record['selected_bridge_source_sha256'],'energy22_temperature.o':record['bridge_object_sha256']}
 if record['B1_source_inverse']['original_member_sha256']!=private_source.MEMBER_SHA:raise ValueError('Foreign original B1 source identity')
 for n,sha in expected.items():
  if H((bundle/n).read_bytes())!=sha:raise ValueError('Selected private thermal artifact changed: '+n)
