"""Affected public private-B1 interface, declared full energy and own cold restart."""
import argparse,json,pathlib,subprocess,sys,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science104.current_application import main as application
from tests.nomacro_science71.git_bytes import RetainedArchive,H
from app.soil_energy08 import original_project as public
LOCAL104=dict(data='630405e46cb25e3f336b53375c2ab93ffaf43a81',path='integration/nomacro-science104/RAW/SCIENCE104_LOCAL_CURRENT_SOIL_SURFACE_ENERGY_NATIVE_AND_ORIGINAL_REFUSALS_V1.zip',sha256='5c2897f152d155013a1972bbcd7158f763bcf112185e44db60aea7176df08c8f')

def main(bundle,case,forcing,out,compare_local104=False):
 assert out.is_dir() and not any(out.iterdir());meta=json.loads((bundle/'BUILD.json').read_bytes());opt=meta['optimization'];binding=public.identity(bundle,case,forcing,surface_energy=True)
 assert binding['build']['private_B1_rollback']['contract']=='warm-numeric-B1-private-transaction105-v1'
 r=dict(status='BEFORE_SELECTED_CURRENT_PUBLIC105',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),optimization=opt,private_transaction=binding['build']['private_B1_rollback'],whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',all_private_water_crop_rollback_qualified=False,excluded_pair_actual_selections=0)
 def save():(out/'CURRENT105.json').write_text(json.dumps(r,indent=2)+'\n')
 save()
 try:
  d=out/'public';d.mkdir();application(bundle,case,forcing,d);q=json.loads((d/'CURRENT104.json').read_bytes());assert q['status']=='CURRENT_PUBLIC_SURFACE104_COMPLETE_FIXED_ORIGIN_SOIL_SKIN_ENERGY_AND_NATIVE_COLD_PASS'
  r.update(declared_soil_massless_bare_surface_full_energy_and_native_cold=q,physical_trace_preservation={})
  if compare_local104:
   a=RetainedArchive(LOCAL104);oldmeta=json.loads(a.read('local-'+opt+'/build/energy/BUILD.json'));assert meta['compiler_sha256']==oldmeta['compiler_sha256']
   for name in ['donor_flags','kernel_flags']:assert meta['parent_BUILD']['identity'][name]==oldmeta['parent_BUILD']['identity'][name]
   for path,pin in oldmeta['sources'].items():assert meta['sources'][path]==pin
   for kind in ['full','cold']:
    for file in ['energy08-trace.txt','energy16-surface.txt']:
     logical='local-'+opt+'/observation/'+kind+'/original/'+file;before=a.read(logical);after=(d/kind/'original'/file).read_bytes();assert before==after,('Physical thermal trajectory changed',opt,kind,file)
     r['physical_trace_preservation'][logical]=dict(retained=LOCAL104,locator=a.read_rows[logical],bytes=len(before),sha256=H(before),current_exact=True)
  r.update(status='SELECTED_CURRENT_PUBLIC105_FULL_DECLARED_ENERGY_OWN_NATIVE_COLD_AND_BOUND_PRIVATE_BACKEND_PASS',actual_model_child_processes=q['actual_model_child_processes'],logical_model_calls=q['logical_model_calls'],compiler_executions=q['compiler_executions'],current_local104_trace_preservation_selected=compare_local104)
  assert r['actual_model_child_processes']==4 and r['compiler_executions']==0;save();print(r['status']);return r
 except BaseException as e:
  r.update(status='SELECTED_CURRENT_PUBLIC105_ORIGINAL_FAILURE_NOT_QUALIFIED',exception=type(e).__name__,message=str(e));(out/'ORIGINAL_EXCEPTION105.txt').write_text(traceback.format_exc());save();raise

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=pathlib.Path,required=True);p.add_argument('--case',type=pathlib.Path,required=True);p.add_argument('--forcing',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--compare-local104',action='store_true');a=p.parse_args();main(a.bundle,a.case,a.forcing,a.output,a.compare_local104)
