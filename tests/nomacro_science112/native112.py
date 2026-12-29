"""Select only affected current E26 native public/private compositions."""
import argparse,json,os,pathlib,sys,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science112.native_reuse import prepare
from tests.nomacro_science112.build import build
from tests.nomacro_science112.application import run as application
from tests.nomacro_science112.rollback import main as rollback
from tests.nomacro_science112.inspect import binding,public,rollback as private_read

def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');s=json.loads((R/'tests/nomacro_science112/SELECT_NATIVE112.json').read_bytes())
 if os.environ.get('GITHUB_ACTIONS')=='true':git('fetch','--no-tags','--filter=blob:none','origin',*s['fetch_refs'])
 assert git('show','-s','--format=%P',actor).decode().split()==[s['qualified_parent']]
 assert git('diff','--name-only',s['qualified_parent'],actor).decode().splitlines()==['tests/nomacro_science112/SELECT_NATIVE112.json']
 changed=git('diff','--name-only',s['baseline'],actor).decode().splitlines();assert all(p.startswith(('app/soil_energy112/','tests/nomacro_science112/','integration/nomacro-science112/')) or p=='.github/workflows/nomacro-science112.yml' for p in changed)
 for p in ['src','reference','app/hybrid_water','app/soil_energy08','app/soil_energy26']:assert git('rev-parse',actor+':'+p)==git('rev-parse',s['baseline']+':'+p)
 values=blobs(actor,sorted(s['source_sha256']))
 for p,sha in s['source_sha256'].items():assert H(values[p])==sha and (R/p).read_bytes().replace(b'\r\n',b'\n')==values[p].replace(b'\r\n',b'\n'),p
 assert s['local112_retained_fresh_read_pass'] and s['original_E26_periods_reexecuted']==0
 return actor,s

def main(out,preflight=False):
 assert out.is_dir() and not any(out.iterdir());actor,s=scope();q=dict(status='NATIVE112_SOURCE_PREFLIGHT_PASS_NO_COMPILERS_OR_MODELS',actual_source=actor,baseline=s['baseline'],qualified_local112=s['local112'],contexts={},whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',universal_private_water_crop_rollback_qualified=False,excluded_pair_actual_selections=0,original_E26_periods_reexecuted=0)
 def save():(out/'NATIVE112.json').write_text(json.dumps(q,indent=2)+'\n')
 save()
 if preflight:print(q['status']);return q
 try:
  cache=out/'input-cache';cache.mkdir();host='Windows' if os.name=='nt' else 'Ubuntu';q['original_recovery']=prepare(cache,host);save()
  for opt in ['O0','O2']:
   root=out/opt;root.mkdir();bundle=root/'build';bundle.mkdir();build(bundle,cache,cache/'provider',opt)
   observations=root/'public';observations.mkdir();application(observations,bundle,cache)
   callbacks=root/'rollback';callbacks.mkdir();rollback(bundle,cache/'provider',callbacks,native_cache=cache)
   read=lambda n:(out/n).read_bytes();fresh=dict(binding=binding(read,opt+'/build','input-cache',opt),public=public(read,opt+'/public'),rollback=private_read(read,opt+'/rollback'));(root/'FRESH_NATIVE112.json').write_text(json.dumps(fresh,indent=2)+'\n');q['contexts'][opt]=fresh;save()
  assert scope()[0]==actor;q.update(status='NATIVE112_CURRENT_HOST_O0_O2_DECLARED_PUBLIC_ENERGY_NATIVE_LITERAL_PRESERVATION_PRIVATE_B1_EXPORT_OWNER_OLD_CALLER_AND_PENDING_WITNESS_PASS',actual_public_model_child_processes=32,actual_thermal_driver_processes=32,unrelated_original_periods_reexecuted=0,universal_cross_host_bitwise_qualified=False);save();print(q['status']);return q
 except BaseException as e:q.update(status='NATIVE112_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e));(out/'ORIGINAL_EXCEPTION112.txt').write_text(traceback.format_exc());save();raise

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();a.output.mkdir(exist_ok=True);main(a.output.resolve(),a.preflight_only)
