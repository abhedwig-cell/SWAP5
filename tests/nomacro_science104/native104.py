"""One current host provider, two affected public soil/surface contexts."""
import argparse,json,os,pathlib,shutil,subprocess,sys,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science104.native_scope import scope
from tests.nomacro_science104.prepare import prepare
from tests.nomacro_science104.current_application import main as application
from tests.nomacro_science102.build_public import build
from tests.nomacro_science71.git_bytes import H
def main(output,preflight=False):
 assert output.is_dir() and not any(output.iterdir());r=dict(status='BEFORE_NATIVE104',contexts={},whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 def save():(output/'NATIVE104.json').write_text(json.dumps(r,indent=2)+'\n')
 save()
 try:
  actor,selected,proof=scope();r.update(actual_source=actor,source_preflight=proof);save()
  if preflight:r['status']='NATIVE104_SOURCE_PREFLIGHT_PASS_NO_COMPILERS_OR_MODELS';save();print(r['status']);return
  fc=pathlib.Path(shutil.which('gfortran')).resolve();compiler_sha=H(fc.read_bytes());runtime={}
  if os.name=='nt':runtime={str(p.resolve()):H(p.read_bytes()) for p in fc.parent.glob('*.dll')}
  else:
   for name in ['libgfortran.so','libquadmath.so','libgcc_s.so.1']:
    cmd=[str(fc),'-print-file-name='+name];v=subprocess.run(cmd,capture_output=True,check=True);i=len(runtime);(output/('identity'+str(i)+'.stdout')).write_bytes(v.stdout);(output/('identity'+str(i)+'.stderr')).write_bytes(v.stderr);p=pathlib.Path(v.stdout.decode().strip()).resolve();assert p.is_file();runtime[str(p)]=H(p.read_bytes())
  r.update(compiler_sha256=compiler_sha,current_native_runtime_sha256=runtime);save()
  def same():assert H(fc.read_bytes())==compiler_sha and all(H(pathlib.Path(p).read_bytes())==v for p,v in runtime.items())
  cache=output/'inputs';cache.mkdir();prepare(cache);case=cache/'bare-surface';forcing=cache/'energy16.dat';provider=output/'provider-build';provider.mkdir();same();build('provider',provider,'O2',None,None)
  for opt in ['O0','O2']:
   same();root=output/opt;root.mkdir();bundle=root/'build';bundle.mkdir();build('parent',bundle,opt,provider/'provider',case);same();build('energy',bundle,opt,provider/'provider',case)
   observation=root/'observation';observation.mkdir();application(bundle/'energy',case,forcing,observation);q=json.loads((observation/'CURRENT104.json').read_bytes());assert q['actual_model_child_processes']==4 and q['logical_model_calls']==2 and q['compiler_executions']==0
   r['contexts'][opt]=dict(status=q['status'],full={k:v for k,v in q['independent_full'].items() if k!='prefixes'},cold={k:v for k,v in q['independent_cold'].items() if k!='prefixes'},actual_model_child_processes=4,logical_model_calls=2,complete_native=q['complete_native'],raw_physical_cold_suffix_exact=True,same_current_host_provider_reused=True,archival_cross_host_ABI_reuse=False);same();save()
  assert scope()[0]==actor;r.update(status='NATIVE104_TWO_CURRENT_HOST_PUBLIC_SOIL_SURFACE_FIXED_ORIGIN_ENERGY_AND_NATIVE_COLD_PASS',actual_model_child_processes=8,logical_model_calls=4,all_original_bytes_retained_in_artifact=True);save();print(r['status'])
 except BaseException as e:r.update(status='NATIVE104_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,message=str(e));(output/'ORIGINAL_EXCEPTION.txt').write_text(traceback.format_exc());save();raise
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();a.output.mkdir(exist_ok=True);main(a.output.resolve(),a.preflight_only)
