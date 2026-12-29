"""Current composed source scope, checked inverses and actual macro dependency preservation."""
import hashlib,io,json,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));BASE='ddf0016abd58355020553e1738301700d71d5428';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all')
 head=git('rev-parse','HEAD').decode().strip();changes=git('diff','--name-status',BASE,head).decode().splitlines();shared={'src/process/mod_dry_canopy_energy19.f90','src/process/mod_soil_canopy_energy20.f90','app/soil_energy22/components.py'}
 for row in changes:
  status,path=row.split('\t');assert (status=='M' and path in shared) or (status=='A' and (path.startswith(('app/soil_energy24/','tests/nomacro_energy24/','integration/nomacro-energy24/')) or path=='.github/workflows/nomacro-energy24.yml')),row
 from app.soil_energy24.render_leaf import render as leaf
 from app.soil_energy24.render_coupled import render as coupled
 from app.soil_energy24.render_original import surface
 from app.soil_energy24.render_application import render as application
 from app.soil_energy24.render_interception import source as interception
 inverse={}
 for path,method in [('src/process/mod_dry_canopy_energy19.f90',leaf),('src/process/mod_soil_canopy_energy20.f90',coupled),('app/soil_energy24/original_surface.f90',surface),('app/soil_energy24/original_project.py',application)]:
  b,i=method();assert (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==b and i['complete_inverse'];inverse[path]=i
 assert (ROOT/'app/soil_energy22/components.py').read_bytes().replace(b'\r\n',b'\n')==git('cat-file','blob','e66285e9ccfedbbdf2bdfd8a5b0f08986078b248:app/soil_energy22/components.py')
 for path in sorted(shared-{'app/soil_energy22/components.py'}):
  record=inverse[path];assert H(git('cat-file','blob',BASE+':'+path))==record['original_sha256']
 _,inverse['named_Rutter_meteo']=interception()
 raw=git('cat-file','blob',BASE+':integration/macro-wet12/CACHED_RAW.zip');assert H(raw)=='9bbf1d0fc4a1ae5b4fe3d0f52aee071685672add29caddd1a1cecdf30ca2e583';z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
 mf=json.loads(z.read('manifest.json'))['files'];cached={}
 for row in mf:
  b=z.read(row['member']);assert H(b)==row['sha256'] and len(b)==row['bytes'];cached[row['path']]=b
 rows=[row for opt in ('O0','O2') for row in json.loads(cached[opt+'-build004/result.json'])['compile']];names=sorted({row['source'] for row in rows});packed=subprocess.check_output(['git','cat-file','--batch'],input=''.join('HEAD:'+p+'\n' for p in names).encode(),cwd=ROOT);bodies={};offset=0
 for name in names:
  end=packed.index(b'\n',offset);header=packed[offset:end].split();assert len(header)==3 and header[1]==b'blob';n=int(header[2]);offset=end+1;bodies[name]=packed[offset:offset+n];offset+=n+1
 for row in rows:
  b=bodies[row['source']];assert row['source_sha256'] in {H(b),H(b.replace(b'\n',b'\r\n'))} and row['command']['returncode']==0
 assert not shared.intersection(names)
 return dict(status='CURRENT_E24_COMPOSED_CANONICAL_SCOPE_AND_ACTUAL_MACRO_COMPILED_DEPENDENCIES_PASS',actual_head=head,base=BASE,changes=changes,checked_inverses=inverse,macro_dependency_sources_literal=len(names),macro_original_raw_members_read=len(mf),macro_old_owner_replayed=False,old_energy_owners_replayed=False,old_compiled_source_identity_projected=False,compiler_executions=0,model_executions=0,default_original_provider_and_archive_literal=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
if __name__=='__main__':print(json.dumps(check(),indent=2))
