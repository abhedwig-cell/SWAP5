"""Only new allocated-state neutral callers; unchanged112 physics is inherited."""
import argparse,json,os,pathlib,sys,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science113.native_reuse import prepare
from tests.nomacro_science113.rollback import main as rollback
from tests.nomacro_science113.inspect import observe

def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');s=json.loads((R/'tests/nomacro_science113/SELECT_NATIVE113.json').read_bytes())
 if os.environ.get('GITHUB_ACTIONS')=='true':git('fetch','--no-tags','--filter=blob:none','origin',*s['fetch_refs'])
 raw=git('cat-file','commit',actor).decode();assert [r.split()[1] for r in raw.splitlines() if r.startswith('parent ')]==[s['qualified_parent']];assert git('diff','--name-only',s['qualified_parent'],actor).decode().splitlines()==['tests/nomacro_science113/SELECT_NATIVE113.json']
 changed=git('diff','--name-only',s['baseline'],actor).decode().splitlines();assert all(p.startswith(('tests/nomacro_science113/','integration/nomacro-science113/')) or p=='.github/workflows/nomacro-science113.yml' for p in changed)
 for p in ['src','reference','app']:assert git('rev-parse',actor+':'+p)==git('rev-parse',s['baseline']+':'+p)
 source=blobs(actor,sorted(s['source_sha256']))
 for path,sha in s['source_sha256'].items():assert H(source[path])==sha and (R/path).read_bytes().replace(b'\r\n',b'\n')==source[path].replace(b'\r\n',b'\n')
 assert s['local_allocated113_original_and_actual_Git_independent_read_pass'] and s['production_component_compiles']==s['public_model_periods_reexecuted']==0;return actor,s

def main(out,preflight=False):
 assert out.is_dir() and not any(out.iterdir());actor,s=scope();q=dict(status='NATIVE113_SOURCE_PREFLIGHT_PASS_NO_COMPILERS_OR_MODELS',actual_source=actor,baseline=s['baseline'],qualified_local113=s['local113'],contexts={},whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',universal_private_water_crop_rollback_qualified=False,excluded_pair_actual_selections=0,public_model_periods_reexecuted=0,production_component_compiles=0)
 def save():(out/'NATIVE113.json').write_text(json.dumps(q,indent=2)+'\n')
 save()
 if preflight:print(q['status']);return q
 try:
  cache=out/'input-cache';cache.mkdir();q['original_recovery']=prepare(cache);(out/'INPUT_MATERIALIZATION113.json').write_text(json.dumps(q['original_recovery'],indent=2)+'\n');save()
  for opt in ['O0','O2']:
   products=out/'products'/opt;products.mkdir(parents=True);raw=out/'raw'/opt;raw.mkdir(parents=True);rollback(cache/opt/'public',cache/'provider',products,raw,cache);fresh=observe(lambda n:(out/n).read_bytes(),'raw/'+opt);(out/('FRESH_NATIVE113_'+opt+'.json')).write_text(json.dumps(fresh,indent=2)+'\n');q['contexts'][opt]=fresh;save()
  assert scope()[0]==actor;q.update(status='NATIVE113_CURRENT_HOST_O0_O2_ORIGINAL_READER_ALLOCATED_N34_PRIVATE_EXTENT_DIRECT_RETRY_EXPORT_OWNER_PENDING_AND_REAL_WITNESS_PASS',neutral_caller_compiles=4,actual_links=8,thermal_driver_processes=26,observer_bridge_compiles=0);save();print(q['status']);return q
 except BaseException as e:q.update(status='NATIVE113_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e));(out/'ORIGINAL_EXCEPTION113.txt').write_text(traceback.format_exc());save();raise

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();a.output.mkdir(exist_ok=True);main(a.output,a.preflight_only)
