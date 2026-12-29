"""Independent actual-port prefix books for the two real callback branches."""
import argparse,json,pathlib,sys
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science102.evidence import LogicalPath
from tests.nomacro_science106.ledger import audit,render,D
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science107.callback import PUBLIC,SOURCE_PATHS
CONTROLS=['initial-stock','omit-canopy-storage','omit-vapor','reverse-vapor','rain-units','root-double','gas-omit']

def read(callback,out):
 assert out.is_dir() and not any(out.iterdir());producer=json.loads((callback/'CALLBACK107.json').read_bytes());assert producer['status']=='CURRENT_FINITE_CANOPY_CALLBACK107_LITERAL_PRIVATE_WITNESS_AND_INTERNAL_RESTORE_PASS'
 old=producer['actual_source'];paths=tuple(SOURCE_PATHS+['app/soil_energy107/bridge_source.py','app/soil_energy105/private_source.py','app/soil_energy24/render_original.py','tests/nomacro_science107/driver_source.py','tests/nomacro_science107/callback.py']);before=blobs(old,paths);current=blobs(git('rev-parse','HEAD').decode().strip(),paths);assert before==current
 result=dict(status='BEFORE_CURRENT_CALLBACK107_FRESH_PREFIX_READ',actual_reader_source=git('rev-parse','HEAD').decode().strip(),actual_binary_producer=old,optimization=producer['optimization'],compiled_dependency_bytes_literal=True,contexts={},model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 observer,inverse=render();(out/'PREFIX_OBSERVER106.py').write_bytes(observer);result['unchanged106_observer_inverse']=inverse
 def save():(out/'READ_CALLBACK107.json').write_text(json.dumps(result,indent=2)+'\n')
 save()
 for label in producer['contexts']:
  base=callback/'literal-original'/label
  for variant in ['old-compiled-observer','private-observed','private-corrected']:
   for name in PUBLIC:assert (callback/variant/label/name).read_bytes()==(base/name).read_bytes()
  directory=callback/'private-corrected'/label
  assert (directory/'PRIVATE_BEFORE.bin').read_bytes()==(directory/'PRIVATE_AFTER_REFUSAL.bin').read_bytes()
  assert (directory/'PRIVATE_DIRECT.bin').read_bytes()==(directory/'PRIVATE_RETRY.bin').read_bytes()
  for branch,indices in [('direct',[0,1]),('retry',[0,2])]:
   def material(name):
    raw=(directory/name).read_bytes()
    if name=='energy08-trace.txt':
     marker=b'ENERGY08_STEP';parts=raw.split(marker);assert parts[0]==b'' and len(parts)==4;return b''.join(marker+parts[i+1] for i in indices)
    if name=='energy24-surface.txt':
     rows=raw.splitlines(keepends=True);assert len(rows)==12;return b''.join(b''.join(rows[4*i:4*i+4]) for i in indices)
    return raw
   path=LogicalPath(material);book=audit(path,keep=True);assert book['frames']==book['prefix106']['prefix_count']==2
   assert book['prefix106']['global_liquid_diagnostic']['qualified']
   name=label+'-'+branch;(out/(name+'-BOOK107.json')).write_text(json.dumps(book,indent=2)+'\n');controls={}
   for control in CONTROLS:
    try:audit(path,control)
    except AssertionError as e:controls[control]=dict(status='INTERPRETATION_REFUSED',reason=e.args,raw_or_model_changed=False)
    else:controls[control]=dict(status='NOT_DISCRIMINATING_IN_THIS_CALLBACK_CONTEXT',scientific_PASS=False)
   result['contexts'][name]=dict(book=book,controls=controls,actual_selected_frame_indices=indices,second_frame_is_same_time_independent_direct_or_retry=True);save()
 result.update(status='CURRENT_CALLBACK107_FRESH_COMPLETE_DECLARED_PREFIX_ENERGY_AND_PRIVATE_ROLLBACK_READ_PASS',actual_energy_prefixes=sum(q['book']['frames'] for q in result['contexts'].values()),maximum_energy_prefix_J_cm2=str(max(D(q['book']['prefix106']['maximum_absolute_prefix_residual_J_cm2']) for q in result['contexts'].values())),control_refusals=sum(v['status']=='INTERPRETATION_REFUSED' for q in result['contexts'].values() for v in q['controls'].values()),non_discriminating_controls=[(k,c) for k,q in result['contexts'].items() for c,v in q['controls'].items() if v['status']!='INTERPRETATION_REFUSED']);save();print(json.dumps({k:result[k] for k in ['status','optimization','actual_energy_prefixes','maximum_energy_prefix_J_cm2','control_refusals','non_discriminating_controls']}))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--callback',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.callback,a.output)
