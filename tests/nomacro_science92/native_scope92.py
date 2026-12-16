"""One current four-native campaign; literal44 units and locally qualified body."""
import json
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science92.source_scope92 import scope as local_scope
DRIVER='tests/nomacro_science92/native_temporal_driver92.f90'
BASE92='fe089201a7e9efe736b15a888583c464a76abe34'
def scope():
 actor,original=local_scope();sel=json.loads(git('show',actor+':tests/nomacro_science92/SELECT_NATIVE92.json'));expected=dict(original['source_sha256']);expected.pop('tests/nomacro_science92/temporal_joint_driver92.f90')
 before=git('show',BASE92+':tests/nomacro_science92/temporal_joint_driver92.f90');assert before.count(b'refinement==[1,2,4,8]')==1
 expected[DRIVER]=H(before.replace(b'refinement==[1,2,4,8]',b'refinement==[1,2,4,8,16]',1));assert sel['source_sha256']==expected=={p:H(b) for p,b in blobs(actor,expected).items()}
 assert sel['literal_reader_dependency_sha256']==original['literal_reader_dependency_sha256'] and sel['refinements']==[1,2,4,8,16] and sel['scenarios']==['frozen','mixed'] and sel['optimizations']==['O0','O2']
 assert sel['selected_fresh_compiles_per_context']==45 and sel['selected_links_per_context']==1 and sel['selected_model_processes_per_context']==10 and sel['selected_committed_intervals_per_context']==186
 assert sel['selected_native_contexts']==4 and sel['selected_native_new_joint_intervals_total']==744 and sel['old_separate_baseline_periods_repeated']==0 and not sel['historical_compiler_product_ABI_reuse']
 for context,row in sel['original_native90_flags']['contexts'].items():assert row['flags']==['-'+context.split('-')[-1],'-std=f2008','-ffree-line-length-none','-fopenmp','-fcheck=all','-fbacktrace','-ffpe-trap=invalid,zero,overflow']
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');return actor,sel
