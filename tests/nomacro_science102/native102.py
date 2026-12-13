"""One host-native public provider, two optimization contexts and affected gates."""
import argparse,json,os,pathlib,platform,shutil,subprocess,sys,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science102.native_scope import scope
from tests.nomacro_science102.prepare import prepare
from tests.nomacro_science102.build_public import build
from tests.nomacro_science102.build_probe import build as build_probe
from tests.nomacro_science102.application import qualification,physical,native
from tests.nomacro_science102.run_probe import run as run_probe
from tests.nomacro_science102.read_controls import controls
from app.soil_energy08.protocol import frames

def main(output,preflight=False):
 output.mkdir(parents=True,exist_ok=False);result=dict(status='BEFORE_NATIVE102_SOURCE_PREFLIGHT',actual_host={k:os.environ.get(k) for k in ['RUNNER_OS','RUNNER_ARCH','ImageOS','ImageVersion','GITHUB_RUN_ID','GITHUB_SHA']},platform=platform.platform(),python=sys.version,contexts={},compiler_identity_queries=[],whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 def save():(output/'NATIVE102.json').write_text(json.dumps(result,indent=2)+'\n')
 save()
 try:
  actor,selection,proof=scope();result.update(actual_source=actor,source_preflight=proof);save()
  if preflight:result['status']='NATIVE102_SOURCE_PREFLIGHT_PASS_NO_COMPILERS_OR_MODELS';save();print(result['status']);return
  fc=pathlib.Path(shutil.which('gfortran')).resolve();runtime={}
  if os.name=='nt':runtime={str(p.resolve()):H(p.read_bytes()) for p in fc.parent.glob('*.dll')}
  else:
   for name in ['libgfortran.so','libquadmath.so','libgcc_s.so.1']:
    cmd=[str(fc),'-print-file-name='+name];p=subprocess.run(cmd,capture_output=True,check=True);index=len(result['compiler_identity_queries']);(output/('identity'+str(index)+'.stdout')).write_bytes(p.stdout);(output/('identity'+str(index)+'.stderr')).write_bytes(p.stderr);result['compiler_identity_queries'].append(dict(argv=cmd,returncode=p.returncode));lib=pathlib.Path(p.stdout.decode().strip()).resolve();assert lib.is_file();runtime[str(lib)]=H(lib.read_bytes())
  compiler_sha=H(fc.read_bytes());result['compiler_sha256']=compiler_sha;result['current_native_runtime_sha256']=runtime;save()
  def same_context():
   assert H(fc.read_bytes())==compiler_sha and all(H(pathlib.Path(p).read_bytes())==sha for p,sha in runtime.items()),'Current native toolchain/runtime changed within provider reuse'
  cache=output/'inputs';cache.mkdir();prepared=prepare(cache);assert prepared['cases']['heat-reversal']['selectors']['SWTILL']==prepared['cases']['heat-reversal']['selectors']['SWMACRO']==0
  case=cache/'heat-reversal';forcing=cache/'forcing.dat';provider_root=output/'provider-build';provider_root.mkdir();same_context();build('provider',provider_root,'O2',None,None);provider=provider_root/'provider'
  for opt in ['O0','O2']:
   same_context();root=output/opt;root.mkdir();bundle_root=root/'build';bundle_root.mkdir();build('parent',bundle_root,opt,provider,case);same_context();build('energy',bundle_root,opt,provider,case)
   application=root/'application';application.mkdir();q=qualification(bundle_root/'energy',case,forcing,application)
   probe_root=root/'probe-build';probe_root.mkdir();build_probe(bundle_root/'energy',probe_root,opt);probe=root/'probe';probe.mkdir();p=run_probe(probe_root/'bundle',case,forcing,probe,application)
   negative=root/'independent-controls';negative.mkdir();c=controls(application/'full/original/energy08-trace.txt',case,negative)
   result['contexts'][opt]=dict(status='NATIVE102_CURRENT_PUBLIC_APPLICATION_ENERGY_CALLBACK_AND_CONTROLS_PASS',application=q,probe=p,independent_controls=c,fresh_original_origin=physical(application/'HOT_COLD_FIXED_ORIGINAL_TRACE.txt',case),observed_accepted_thermal_frames=sum(len(list(frames(x))) for x in application.rglob('energy08-trace.txt'))+len(list(frames(probe/'full/original/energy08-trace.txt'))),same_current_host_provider_reused=True,archival_cross_host_product_ABI_reuse=False)
   same_context();save()
  a=output/'O0/application';b=output/'O2/application';aa=native(a/'full/accepted-column-1-day-2.zip');bb=native(b/'full/accepted-column-1-day-2.zip');fa=list(frames(a/'full/original/energy08-trace.txt'));fb=list(frames(b/'full/original/energy08-trace.txt'));assert len(fa)==len(fb)
  result['cross_opt_native']={k:dict(bytes=len(v),exact=v==bb[k],O0_sha256=H(v),O2_sha256=H(bb[k])) for k,v in aa.items()};result['cross_opt_accepted_frame_pairs']=len(fa);result['cross_opt_exact_frame_pairs']=sum(a==b for a,b in zip(fa,fb));result['cross_opt_unequal_frame_pairs']=sum(a!=b for a,b in zip(fa,fb))
  assert scope()[0]==actor;result.update(status='NATIVE102_TWO_CURRENT_PUBLIC_OPTIMIZATION_CONTEXTS_PASS',all_original_bytes_retained_in_artifact=True,all_cold_and_direct_retry_own_context_exact=True,all_general_promotions_unselected=True);save();print(result['status'])
 except BaseException as e:result.update(status='NATIVE102_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,message=str(e));(output/'ORIGINAL_EXCEPTION.txt').write_text(traceback.format_exc());save();raise
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--preflight-only',action='store_true');p.add_argument('--resume-original-ubuntu',action='store_true');p.add_argument('--export',type=pathlib.Path);a=p.parse_args()
 if a.resume_original_ubuntu:
  if a.export is None or a.preflight_only:p.error('Ubuntu continuation requires --export and ordinary source preflight runs separately')
  from tests.nomacro_science102.resume_ubuntu102 import main as resume
  resume(a.output.resolve(),a.export.resolve())
 else:main(a.output.resolve(),a.preflight_only)
