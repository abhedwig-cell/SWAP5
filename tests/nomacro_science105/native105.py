"""Own-host provider, O0/O2 literal callbacks and selected public private backend."""
import argparse,json,os,pathlib,shutil,subprocess,sys,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science105.native_scope import scope
from tests.nomacro_science105.inputs import prepare
from tests.nomacro_science105.callback import main as callbacks
from tests.nomacro_science105.public_build import build as energy_build
from tests.nomacro_science105.current_public import main as application
from tests.nomacro_science102.build_public import build
from tests.nomacro_science71.git_bytes import H

def main(out,preflight=False):
 assert out.is_dir() and not any(out.iterdir());r=dict(status='BEFORE_NATIVE105',contexts={},whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',all_private_water_crop_rollback_qualified=False,excluded_pair_actual_selections=0)
 def save():(out/'NATIVE105.json').write_text(json.dumps(r,indent=2)+'\n')
 save()
 try:
  actor,proof=scope();r.update(actual_source=actor,source_preflight=proof);save()
  if preflight:r['status']='NATIVE105_SOURCE_PREFLIGHT_PASS_NO_COMPILERS_OR_MODELS';save();print(r['status']);return
  fc=pathlib.Path(shutil.which('gfortran')).resolve();compiler_sha=H(fc.read_bytes());runtime={}
  if os.name=='nt':runtime={str(p.resolve()):H(p.read_bytes()) for p in fc.parent.glob('*.dll')}
  else:
   for name in ['libgfortran.so','libquadmath.so','libgcc_s.so.1']:
    q=subprocess.run([str(fc),'-print-file-name='+name],capture_output=True,check=True);i=len(runtime);(out/('identity'+str(i)+'.stdout')).write_bytes(q.stdout);(out/('identity'+str(i)+'.stderr')).write_bytes(q.stderr);p=pathlib.Path(q.stdout.decode().strip()).resolve();assert p.is_file();runtime[str(p)]=H(p.read_bytes())
  r.update(compiler_sha256=compiler_sha,current_native_runtime_sha256=runtime);save()
  def same():assert H(fc.read_bytes())==compiler_sha and all(H(pathlib.Path(p).read_bytes())==v for p,v in runtime.items())
  cache=out/'inputs';cache.mkdir();prepare(cache);case=cache/'bare-surface';forcing=cache/'energy16.dat';provider=out/'provider-build';provider.mkdir();same();build('provider',provider,'O2',None,None)
  for opt in ['O0','O2']:
   same();root=out/opt;root.mkdir();callback=root/'callback';callback.mkdir();callbacks(provider/'provider',callback,opt)
   parent=root/'parent-build';parent.mkdir();same();build('parent',parent,opt,provider/'provider',case)
   current=root/'selected-build';current.mkdir();same();energy_build(parent/'parent',provider/'provider',current,opt,case)
   observation=root/'observation';observation.mkdir();same();result=application(current/'energy',case,forcing,observation)
   c=json.loads((callback/'CALLBACK105.json').read_bytes());assert c['actual_thermal_driver_processes']==8 and result['actual_model_child_processes']==4
   r['contexts'][opt]=dict(callback=c,public=result,same_current_host_provider_reused=True,archival_cross_host_ABI_reuse=False);same();save()
  assert scope()[0]==actor;r.update(status='NATIVE105_TWO_CURRENT_HOST_PRIVATE_B1_RESTORE_LITERAL_CALLBACK_PRESERVATION_FULL_DECLARED_ENERGY_AND_COLD_PASS',actual_thermal_driver_processes=16,actual_public_model_child_processes=8,full_original_model_periods_reexecuted=0,new_affected_public_thermal_interface_periods=4,all_original_bytes_retained_in_artifact=True);save();print(r['status'])
 except BaseException as e:
  r.update(status='NATIVE105_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,message=str(e));(out/'ORIGINAL_EXCEPTION.txt').write_text(traceback.format_exc());save();raise

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();a.output.mkdir(exist_ok=True);main(a.output.resolve(),a.preflight_only)
