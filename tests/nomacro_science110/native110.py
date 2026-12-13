"""Affected current bare/Braden/Gash compositions only, native O0/O2."""
import argparse,json,os,pathlib,subprocess,sys,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science110 import native_reuse
from tests.nomacro_science110.build import build
from tests.nomacro_science110.application import main as application
from tests.nomacro_science110.rollback import main as rollback
from tests.nomacro_science110.bare_rollback import main as bare_rollback
from tests.nomacro_science110.bare_application import main as bare_application
from tests.nomacro_science105.public_build import build as bare_build

def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');s=json.loads((R/'tests/nomacro_science110/SELECT_NATIVE110.json').read_bytes())
 if os.environ.get('GITHUB_ACTIONS')=='true':git('fetch','--no-tags','--filter=blob:none','origin',*s['fetch_refs'])
 assert git('show','-s','--format=%P',actor).decode().split()==[s['qualified_parent']]
 assert git('diff','--name-only',s['qualified_parent'],actor).decode().splitlines()==['tests/nomacro_science110/SELECT_NATIVE110.json']
 changed=git('diff','--name-only',s['baseline'],actor).decode().splitlines();assert all(p.startswith(('app/soil_energy110/','tests/nomacro_science110/','integration/nomacro-science110/')) or p=='.github/workflows/nomacro-science110.yml' for p in changed)
 values=blobs(actor,s['source_sha256'])
 for p,sha in s['source_sha256'].items():assert H(values[p])==sha and (R/p).read_bytes().replace(b'\r\n',b'\n')==values[p].replace(b'\r\n',b'\n'),p
 return actor,s

def main(out,preflight=False):
 assert out.is_dir() and not any(out.iterdir());actor=git('rev-parse','HEAD').decode().strip();report=dict(status='BEFORE_NATIVE110_SOURCE_PREFLIGHT',actual_source=actor,baseline='dd7c2283dc603f8f0fe4c389eee7660d19447c16',contexts={},whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical110_admitted=False,excluded_pair_actual_selections=0)
 def save():(out/'NATIVE110.json').write_text(json.dumps(report,indent=2)+'\n')
 save()
 try:
  actor,s=scope();report.update(status='NATIVE110_CURRENT_SOURCE_PREFLIGHT_PASS_NO_COMPILERS_OR_MODELS',baseline=s['baseline']);save()
  if preflight:print(report['status']);return
  inputs=out/'inputs';report['actual_original_input_custody']=native_reuse.inputs(inputs);save();reader,reuse=native_reuse.prepare(out/'accepted-native104-cache',inputs/'bare/case');report['actual_provider_parent_custody']=reuse;save();cache=out/'accepted-native104-cache';provider=cache/'provider'
  # Read actual accepted E20 producer before its current component/source guard.
  from app.soil_energy21.components import archive
  _,_,old,_=archive('O0',reuse['custody']['actual_compiler_sha256'])
  if os.environ.get('GITHUB_ACTIONS')=='true':git('fetch','--no-tags','--filter=blob:none','origin',old['actual_source'])
  for opt in ['O0','O2']:
   root=out/opt;root.mkdir();report['contexts'][opt]={};save()
   for law,name in [(1,'Braden'),(2,'Gash')]:
    folder=root/name;folder.mkdir();bundle=folder/'build';bundle.mkdir();case=inputs/name/'case';forcing=inputs/name/'energy22.dat';build(provider,bundle,opt,case,forcing)
    small=folder/'rollback';small.mkdir();rb=rollback(bundle,provider,small,case,law)
    public=folder/'public';public.mkdir();q=application(bundle,case,forcing,public)
    report['contexts'][opt][name]=dict(public_status=q['status'],rollback_status=rb['status'],actual_law=law,books={kind:{k:v for k,v in book.items() if k!='observer_inverse'} for kind,book in q['routes']['selected']['books'].items()},private_contexts={k:{n:v for n,v in row.items() if n!='public_results_inputs_traces_exact_to_literal'} for k,row in rb['contexts'].items()});save()
   bare=root/'bare';bare.mkdir();bundle=bare/'build';bundle.mkdir();case=inputs/'bare/case';forcing=inputs/'bare/energy16.dat';bare_build(cache/('parent-'+opt),provider,bundle,opt,case)
   small=bare/'rollback';small.mkdir();rb=bare_rollback(bundle,provider,small,cache/('literal-'+opt),case)
   public=bare/'public';public.mkdir();q=bare_application(bundle/'energy',case,forcing,public,literal_reader=reader,literal_prefix=opt+'/observation/',literal_custody=reuse['custody'])
   report['contexts'][opt]['bare']=dict(public_status=q['status'],rollback_status=rb['status'],books={kind:{k:v for k,v in q['independent_'+kind].items() if k!='prefixes'} for kind in ['full','cold']},literal_periods_reexecuted=0,original_parent_compiles=0,private_contexts={k:{n:v for n,v in row.items() if n!='public_results_inputs_traces_exact_to_literal'} for k,row in rb['contexts'].items()});save()
  assert scope()[0]==actor;report.update(status='NATIVE110_CURRENT_HOST_SIX_WARM_PUBLIC_DECLARED_ENERGY_ALLOCATED_PRIVATE_LITERAL_PRESERVATION_AND_OWN_COLD_PASS',unrelated_original_periods_reexecuted=0,universal_cross_host_bitwise_qualified=False);save();print(report['status'])
 except BaseException as e:report.update(status='NATIVE110_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e));(out/'ORIGINAL_EXCEPTION110.txt').write_text(traceback.format_exc());save();raise

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();a.output.mkdir(exist_ok=True);main(a.output.resolve(),a.preflight_only)
