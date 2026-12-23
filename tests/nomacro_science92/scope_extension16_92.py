"""One independently selected finer grid; literal base44 and all original92 inputs."""
import json
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science92.source_scope92 import scope as base_scope
DRIVER='tests/nomacro_science92/extension16_driver92.f90'
BASE92='fe089201a7e9efe736b15a888583c464a76abe34'
def scope():
 actor,original=base_scope();selection=json.loads(git('show',actor+':tests/nomacro_science92/SELECT_EXTENSION16_92_V1.json'))
 expected=dict(original['source_sha256']);expected.pop('tests/nomacro_science92/temporal_joint_driver92.f90');raw=git('show',BASE92+':tests/nomacro_science92/temporal_joint_driver92.f90');assert raw.count(b'refinement==[1,2,4,8]')==1
 expected[DRIVER]=H(raw.replace(b'refinement==[1,2,4,8]',b'refinement==[16]',1));assert selection['source_sha256']==expected=={p:H(b) for p,b in blobs(actor,expected).items()}
 assert selection['literal_reader_dependency_sha256']==original['literal_reader_dependency_sha256'] and selection['refinements']==[16] and selection['scenarios']==['frozen','mixed'] and selection['optimizations']==['O0','O2']
 assert selection['selected_compiles_per_opt']==selection['selected_links_per_opt']==1 and selection['selected_reused_objects_per_opt']==44 and selection['selected_model_processes_per_opt']==2 and selection['selected_committed_intervals_per_opt']==96 and selection['selected_new_joint_trial_intervals_total']==192 and selection['original_profiles_repeated']==0
 d=json.loads(git('show',actor+':tests/nomacro_science92/EXTENSION16_DERIVATIONS92_V1.json'));assert len(d['derivations'])==4
 for row in d['derivations']:
  assert row['original_ref']==BASE92;before=git('show',BASE92+':'+row['original_path']);assert H(before)==row['original_sha256'];text=before.decode()
  for change in row['replacements']:assert text.count(change['old'])==change['count'];text=text.replace(change['old'],change['new'],change['count'])
  now=git('show',actor+':'+row['new_path']);assert text.encode()==now and H(now)==row['new_sha256']
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');return actor,selection
