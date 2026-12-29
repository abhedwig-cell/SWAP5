"""Falsify source/admission boundaries without models or compilers."""
import json,pathlib,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy52 import current_scope as s,evidence as e
class Boundary(unittest.TestCase):
 def setUp(self):self.rows=s.tree('HEAD')
 def test_current(self):s.validate(self.rows,lambda p:s.blob('HEAD',p))
 def test_mutated_incumbent_source_and_closed_owner(self):
  for name in ['src/process/mod_soil_energy08.f90','src/process/mod_bare_surface_energy15.f90','src/process/mod_bare_atmosphere_soil45.f90','app/hybrid_water/source_identity.py','app/hybrid_water/macro_crop09.f90','tests/nomacro_energy51/verify.py']:
   with self.subTest(path=name):
    rows=dict(self.rows);rows[name]='100644 blob '+'0'*40
    with self.assertRaises(AssertionError):s.validate(rows,lambda p:s.blob('HEAD',p))
 def test_routes_changed(self):
  for name in [s.FCI,s.PUB,s.RC1]:
   with self.subTest(path=name):
    changed=s.blob('HEAD',name)+b'\n# changed route\n';rows=dict(self.rows);rows[name]=s.row_for(changed)
    with self.assertRaises(AssertionError):s.validate(rows,lambda p:changed if p==name else s.blob('HEAD',p))
 def test_old_native_workflow_changed(self):
  rows=dict(self.rows);rows['.github/workflows/nomacro-energy51.yml']='100644 blob '+'0'*40
  with self.assertRaises(AssertionError):s.validate(rows,lambda p:s.blob('HEAD',p))
 def test_unknown_production_addition(self):
  rows=dict(self.rows);rows['app/hybrid_water/unreviewed.f90']='100644 blob '+'0'*40
  with self.assertRaises(AssertionError):s.validate(rows,lambda p:s.blob('HEAD',p))
 def test_current_qualified_kernel_owner_contract_and_oracle_cannot_change(self):
  z,mf=e.compact();deps=json.loads(z.read('SCIENTIFIC_DEPENDENCIES.json'));e.validate_dependencies(self.rows,deps)
  for name in ['src/process/mod_terminal_explicit_soil52.f90','app/soil_energy52/owner.f90','app/soil_energy52/runtime.f90','tests/nomacro_energy52/ORIGINAL_WATER_PROSPECTIVE_V1.json','reference/soil-energy08/oracle.py','tests/nomacro_energy52/native_words.py']:
   with self.subTest(path=name):
    rows=dict(self.rows);rows[name]='100644 blob '+'0'*40
    with self.assertRaises(AssertionError):e.validate_dependencies(rows,deps)
if __name__=='__main__':unittest.main(verbosity=2)
