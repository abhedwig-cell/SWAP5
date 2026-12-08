"""Whole predecessor preserved except explicitly invertible shared components."""
import hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='8bbe16b51e120527b56809f884e9ebe76083215b';sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest()
def check():
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip();changes=subprocess.check_output(['git','diff','--name-status',BASE,head],cwd=ROOT).decode().splitlines();assert changes
 shared={'src/process/mod_dry_canopy_energy19.f90','src/process/mod_soil_canopy_energy20.f90'}
 for row in changes:
  status,path=row.split('\t')
  assert (status=='M' and path in shared) or (status=='A' and (path.startswith(('app/soil_energy22/','tests/nomacro_energy22/','integration/nomacro-energy22/')) or path=='.github/workflows/nomacro-energy22.yml')),row
 from app.soil_energy22.render_leaf import render as leaf
 from app.soil_energy22.render_coupled import render as coupled
 records={}
 for path,render in zip(sorted(shared),[leaf,coupled]):
  body,record=render();assert (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==body and record['complete_inverse'];records[path]=record
 from app.soil_energy22.render_application import generate
 for path in ('original_surface.f90','render.py','original_project.py'):
  body,record=generate(path);assert (ROOT/'app/soil_energy22'/path).read_bytes().replace(b'\r\n',b'\n')==body;records['app/soil_energy22/'+path]=record
 from app.soil_energy22.render_interception import source
 body,record=source();assert record['complete_inverse'] and record['public_and_private_declarations_literal'];records['corrected_original_meteo']=record
 return dict(status='CURRENT_E22_TWO_INVERTIBLE_COMPONENTS_AND_NEW_NAMED_ROUTE_PREDECESSOR_LITERAL_PASS',actual_head=head,base=BASE,changes=changes,checked_inverses=records,default_release_and_all_closed_owners_unchanged=True,original_B1_source_unchanged=True,whole_SWAP_energy_qualified=False,canonical_admitted=False,excluded_pair_actual_selections=0)
if __name__=='__main__':print(json.dumps(check(),indent=2))
