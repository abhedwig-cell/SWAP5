"""One actual current-host provider, two affected root optimization contexts, no old period replay."""
import argparse,json,os,pathlib,platform,shutil,subprocess,sys,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H
from tests.nomacro_science103.native_scope import scope
from tests.nomacro_science103.prepare import prepare
from tests.nomacro_science102.build_public import build
from tests.nomacro_science103.first_application import run
from tests.nomacro_science103.read_application import read
from tests.nomacro_science103.followup import follow
from tests.nomacro_science103.read_controls import controls
from tests.nomacro_science102.application import native
from app.soil_energy08.protocol import frames
def main(output,preflight=False):
 output.mkdir(parents=True,exist_ok=False);result=dict(status='BEFORE_NATIVE103_SOURCE_PREFLIGHT',actual_host={k:os.environ.get(k) for k in ['RUNNER_OS','RUNNER_ARCH','ImageOS','ImageVersion','GITHUB_RUN_ID','GITHUB_SHA']},platform=platform.platform(),python=sys.version,contexts={},compiler_identity_queries=[],whole_crop_energy_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',production_default_B1_patch_selected=False,excluded_pair_actual_selections=0)
 def save():(output/'NATIVE103.json').write_text(json.dumps(result,indent=2)+'\n')
 save()
 try:
  actor,selection,proof=scope();result.update(actual_source=actor,source_preflight=proof);save()
  if preflight:result['status']='NATIVE103_SOURCE_PREFLIGHT_PASS_NO_COMPILERS_OR_MODELS';save();print(result['status']);return
  fc=pathlib.Path(shutil.which('gfortran')).resolve();runtime={}
  if os.name=='nt':runtime={str(p.resolve()):H(p.read_bytes()) for p in fc.parent.glob('*.dll')}
  else:
   for name in ['libgfortran.so','libquadmath.so','libgcc_s.so.1']:
    cmd=[str(fc),'-print-file-name='+name];p=subprocess.run(cmd,capture_output=True,check=True);index=len(result['compiler_identity_queries']);(output/('identity'+str(index)+'.stdout')).write_bytes(p.stdout);(output/('identity'+str(index)+'.stderr')).write_bytes(p.stderr);result['compiler_identity_queries'].append(dict(argv=cmd,returncode=p.returncode));lib=pathlib.Path(p.stdout.decode().strip()).resolve();assert lib.is_file();runtime[str(lib)]=H(lib.read_bytes())
  compiler_sha=H(fc.read_bytes());result['compiler_sha256']=compiler_sha;result['current_native_runtime_sha256']=runtime;save()
  def same_context():assert H(fc.read_bytes())==compiler_sha and all(H(pathlib.Path(p).read_bytes())==sha for p,sha in runtime.items()),'Current native toolchain/runtime changed within provider reuse'
  cache=output/'inputs';cache.mkdir();prepare(cache);case=cache/'active-root';forcing=cache/'forcing.dat';provider_root=output/'provider-build';provider_root.mkdir();same_context();build('provider',provider_root,'O2',None,None);provider=provider_root/'provider'
  for opt in ['O0','O2']:
   same_context();root=output/opt;root.mkdir();bundle=root/'build';bundle.mkdir();build('parent',bundle,opt,provider,case);same_context();build('energy',bundle,opt,provider,case)
   first=root/'first';first.mkdir();application=run(bundle/'energy',case,forcing,first);report=root/'INDEPENDENT_ROOT103.json';independent=read(first,case,bundle,report)
   followup=root/'followup';followup.mkdir();continuation=follow(bundle/'energy',case,forcing,first,report,followup);negative=root/'independent-controls';negative.mkdir();c=controls(first,case,negative)
   result['contexts'][opt]=dict(status='NATIVE103_ACTUAL_ACTIVE_ROOT_SOIL_SENSIBLE_NATIVE_COLD_AND_OUTER_TRANSACTIONS_PASS',application=application,independent=independent,followup=continuation,controls=c,logical_public_model_calls=application['logical_public_model_calls']+continuation['logical_public_model_calls'],actual_model_child_processes=application['actual_model_child_processes']+continuation['actual_model_child_processes'],observed_accepted_frames=sum(len(list(frames(p))) for p in first.rglob('energy08-trace.txt'))+sum(len(list(frames(p))) for p in followup.rglob('energy08-trace.txt')),same_current_host_provider_reused=True,archival_cross_host_product_ABI_reuse=False);same_context();save()
  a=output/'O0/first/full';b=output/'O2/first/full';aa=native(a/'accepted-column-1-day-2.zip');bb=native(b/'accepted-column-1-day-2.zip');fa=list(frames(a/'original/energy08-trace.txt'));fb=list(frames(b/'original/energy08-trace.txt'));result['cross_opt_native']={k:dict(bytes=len(v),exact=v==bb[k],O0_sha256=H(v),O2_sha256=H(bb[k])) for k,v in aa.items()};result['cross_opt_accepted_frame_pairs']=min(len(fa),len(fb));result['cross_opt_exact_frame_pairs']=sum(a==b for a,b in zip(fa,fb));result['cross_opt_unequal_frame_pairs']=sum(a!=b for a,b in zip(fa,fb));result['cross_opt_unpaired_frames']=abs(len(fa)-len(fb));assert scope()[0]==actor;result.update(status='NATIVE103_TWO_CURRENT_HOST_ACTIVE_ROOT_OPTIMIZATION_CONTEXTS_PASS',all_original_bytes_retained_in_artifact=True,all_cold_and_direct_retry_own_context_exact=True,all_general_promotions_unselected=True);save();print(result['status'])
 except BaseException as e:result.update(status='NATIVE103_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,message=str(e));(output/'ORIGINAL_EXCEPTION.txt').write_text(traceback.format_exc());save();raise
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.preflight_only)
