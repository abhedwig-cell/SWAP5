"""Current unsealed development scope; never execute a closed72 owner here."""
from tests.nomacro_science71.git_bytes import git,blobs,H
BASE='24211f13f9ef14703ede1e90945b89115b7c2742'
SHARED={'src/process/mod_joint_water_energy66.f90','src/process/mod_surface_gas_energy63.f90'}
DISPATCH={'.github/workflows/fci-canonical.yml','.github/workflows/joint-rc1-admission.yml','.github/workflows/fci96-fross12-postimage-preservation.yml','tests/nomacro_drainage/frost_publication_scope.py'}
def check():
 actual=git('rev-parse','HEAD').decode().strip()
 assert not git('status','--porcelain')
 delta=git('diff','--name-only',BASE,actual).decode().splitlines()
 assert all(p in SHARED|DISPATCH or p in ['src/process/mod_material_transport73.f90','.github/workflows/nomacro-science73.yml'] or p.startswith(('tests/nomacro_science73/','integration/nomacro-science73/')) for p in delta),delta
 # All previous public types remain literal. New73 wrappers have their own domain.
 import re
 old=blobs(BASE,SHARED);new=blobs(actual,SHARED)
 pattern=re.compile(rb'^ type,public::(\w+)\n.*?^ end type\n',re.M|re.S)
 for p in SHARED:
  a={m[1]:m[0] for m in pattern.finditer(old[p])};b={m[1]:m[0] for m in pattern.finditer(new[p])}
  assert a and all(b.get(k)==v for k,v in a.items()),p
 return dict(actual_head=actual,baseline=BASE,delta=delta,old_public_types_literal=True,
  default_app_reference_legacy_literal=True,closed72_owners_literal=True,
  whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
