"""Prospective92 literal physical/input closure; no closed scientific owner replay."""
import json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,blobs
BASE='c013693f5d055cbe460d38e2ef746f29d327c0a4'
DRIVER='tests/nomacro_science92/temporal_joint_driver92.f90'
SELECT='tests/nomacro_science92/SELECT_LOCAL92_V1.json'
def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace')
 for p in ['src','app','reference']:assert git('rev-parse',actor+':'+p)==git('rev-parse',BASE+':'+p)
 old=json.loads(git('show',BASE+':tests/nomacro_science90/SELECT_LOCAL90_V1.json'))['source_sha256'];old.pop('tests/nomacro_science90/persistent_joint_driver90.f90');assert len(old)==44
 selection=json.loads(git('show',actor+':'+SELECT));sources=selection['source_sha256'];assert set(sources)==set(old)|{DRIVER} and all(sources[p]==sha for p,sha in old.items())
 assert sources=={p:H(b) for p,b in blobs(actor,sources).items()}
 assert selection['refinements']==[1,2,4,8] and selection['scenarios']==['frozen','mixed'] and selection['optimizations']==['O0','O2'] and selection['selected_compiles_per_opt']==selection['selected_links_per_opt']==1
 assert selection['selected_reused_objects_per_opt']==44 and selection['selected_model_processes_per_opt']==8 and selection['selected_committed_intervals_per_opt']==90
 for filename in ['DRIVER_DERIVATION92_V1.json','ENERGY_READER_DERIVATION92_V1.json','NATIVE_READER_DERIVATION92_V1.json']:
  d=json.loads(git('show',actor+':tests/nomacro_science92/'+filename));raw=git('show',BASE+':'+d['original_path'])
  if filename.startswith('ENERGY'):raw=raw[raw.index(b'def soil_leaf_balance('):raw.index(b'def inventory(')];assert H(raw)==d['original_function_sha256']
  elif filename.startswith('NATIVE'):raw=raw[raw.index(b'def joint_balance('):raw.index(b'def main(')];assert H(raw)==d['original_function_sha256']
  else:assert H(raw)==d['original_sha256']
  text=raw.decode()
  for row in d['replacements']:assert text.count(row['old'])==row['count'];text=text.replace(row['old'],row['new'],row['count'])
  current=git('show',actor+':'+d['new_path'])
  if filename.startswith(('ENERGY','NATIVE')):
   start=b'def soil_leaf_balance92(' if filename.startswith('ENERGY') else b'def joint_balance92('
   assert current[current.index(start):]==text.encode() and H(current)==d['new_whole_sha256']
  else:assert current==text.encode() and H(current)==d['new_sha256']==sources[DRIVER]
 assert all(H(b)==selection['literal_reader_dependency_sha256'][p] for p,b in blobs(actor,selection['literal_reader_dependency_sha256']).items())
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 return actor,selection
