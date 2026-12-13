"""Explicit numeric B1 transaction backend; the original provider stays immutable."""
import subprocess
from . import private_source,bridge_source

H=private_source.H
LEGACY_FLAGS=['-O2','-cpp','-Dlinux','-finit-local-zero','-ffree-line-length-none','-fallow-argument-mismatch','-ffp-contract=off','-march=x86-64','-mtune=generic']

def prepare(provider,output,compiler,commands):
 original=provider/'swap-obj/temperature.o'
 body,inverse=private_source.render();bridge,bridge_inverse=bridge_source.render()
 bridge_inverse={**bridge_inverse,'default_public_bridge_not_yet_replaced':False,'selected_generated_bridge_built':True,'unselected_default_bridge_source_modified':False}
 path=output/'private_b1_temperature.f90';path.write_bytes(body)
 (output/'selected_private_temperature.f90').write_bytes(bridge)
 command=[str(compiler),*LEGACY_FLAGS,'-I',str(provider/'swap-obj'),'-I',str(provider/'ttutil-obj'),'-J',str(output),'-c',str(path),'-o',str(output/'private_b1_temperature.o')]
 commands.append(command);q=subprocess.run(command,cwd=output,capture_output=True,timeout=45)
 (output/'private_b1_temperature.stdout').write_bytes(q.stdout);(output/'private_b1_temperature.stderr').write_bytes(q.stderr)
 if q.returncode:raise RuntimeError('Private B1 compilation failed: '+q.stderr.decode(errors='replace'))
 return dict(contract='warm-numeric-B1-private-transaction105-v1',legacy_flags=LEGACY_FLAGS,original_provider_temperature_object_sha256=H(original.read_bytes()),derived_B1_object_sha256=H((output/'private_b1_temperature.o').read_bytes()),derived_B1_source_sha256=H(body),selected_bridge_source_sha256=H(bridge),B1_source_inverse=inverse,bridge_source_inverse=bridge_inverse,scope='SWCALT2 task2 same-process private persistent workspace; original allocation shapes and initialization generation must match',original_archive_or_provider_modified=False,cold_process_private_memory_equality=False,all_private_water_crop_state_qualified=False)

def validate(bundle,record):
 if record['contract']!='warm-numeric-B1-private-transaction105-v1':raise ValueError('Unknown private B1 transaction contract')
 # Runtime consumes the identity-bound build; it needs no Git/source generation.
 expected={'private_b1_temperature.f90':record['derived_B1_source_sha256'],'selected_private_temperature.f90':record['selected_bridge_source_sha256'],'private_b1_temperature.o':record['derived_B1_object_sha256'],'original_temperature.o':record['bridge_object_sha256']}
 if record['B1_source_inverse']['original_member_sha256']!=private_source.MEMBER_SHA or record['B1_source_inverse']['observed_source_sha256']!=record['derived_B1_source_sha256'] or record['bridge_source_inverse']['selected_bridge_sha256']!=record['selected_bridge_source_sha256'] or record['legacy_flags']!=LEGACY_FLAGS:raise ValueError('Private B1 generated source or build recipe changed')
 for name,pin in expected.items():
  if H((bundle/name).read_bytes())!=pin:raise ValueError('Private B1 bundle changed: '+name)
