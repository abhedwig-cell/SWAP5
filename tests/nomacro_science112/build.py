"""Build only the affected E26 wrappers over exact current literal108 objects."""
import argparse,json,os,pathlib,subprocess,sys,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from app.soil_energy26 import original_project as literal
from app.soil_energy112 import original_project as selected

def build(out,cache,provider,opt):
 assert out.is_dir() and not any(out.iterdir());actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');prepared=json.loads((cache/'PREPARED112.json').read_bytes());assert prepared['compiler_executions']==prepared['model_executions']==0 and prepared['routes'][opt]['optimization']==opt
 case=cache/'application/case';forcing=cache/'application/energy26.dat';switches=literal.preflight(case,forcing);assert switches['SWMACRO']==0 and switches['SWBOTB']==6 and switches.get('SWTILL',0)==0
 report=dict(status='BEFORE_CURRENT_PUBLIC112_PAIRED_BUILD',actual_source=actor,optimization=opt,selectors=switches,actual_compiles=0,actual_links=0,actual_archives=0,other_processes=0,model_executions=0,events=[],original108_parent_or_provider_modified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():(out/'BUILD_EXECUTION112.json').write_text(json.dumps(report,indent=2)+'\n')
 original=subprocess.Popen
 def observed(*args,**kwargs):
  argv=list(map(str,args[0] if args else kwargs['args']));name=pathlib.Path(argv[0]).stem.lower();key='actual_compiles' if name in ['gfortran','gcc'] and '-c' in argv else 'actual_links' if name in ['gfortran','gcc'] and '-o' in argv else 'actual_archives' if name=='ar' else 'other_processes';event=dict(argv=argv,cwd=str(kwargs.get('cwd',os.getcwd())),status='BEFORE_PROCESS');report['events'].append(event);report[key]+=1;save()
  if name in ['energy26-donor','day_kernel','callback']:report['model_executions']+=1;save();raise AssertionError('Model invoked by build-only gate')
  q=original(*args,**kwargs);event.update(status='PROCESS_STARTED',pid=q.pid);save();return q
 save();subprocess.Popen=observed
 try:
  routes={}
  for name,model in [('literal',literal),('selected',selected)]:
   meta=model.build(cache/opt/'parent',provider,cache/opt/'literal24',out/name,opt,cache/'producer-inputs/case',case,forcing)
   routes[name]=dict(BUILD_sha256=H((out/name/'BUILD.json').read_bytes()),actual_build_source=meta['actual_source'],compiler_sha256=meta['compiler_sha256'],donor_sha256=meta['donor_sha256'],kernel_sha256=meta['kernel_sha256'],numerical_policy=meta['numerical_policy']);save()
  a=json.loads((out/'literal/BUILD.json').read_bytes());b=json.loads((out/'selected/BUILD.json').read_bytes());assert a['kernel_sha256']==b['kernel_sha256'] and a['sources']==b['sources'] and a['parent_BUILD']==b['parent_BUILD'] and a['compiler_sha256']==b['compiler_sha256'] and a['numerical_policy']==b['numerical_policy']=='ENERGY17_WATER_CLOSURE_V1'
  selected.backend.validate(out/'selected',b['private_B1_rollback']);assert not b['original_archive_or_provider_modified'] and not b['production_default_E26_modified'] and b['derived_original_numeric_B1_units_compiled']==1
  assert H((provider/'swap-obj/temperature.o').read_bytes())==b['private_B1_rollback']['original_provider_temperature_object_sha256'] and report['model_executions']==0 and report['actual_compiles']==11 and report['actual_links']==2
  report.update(status='CURRENT_PUBLIC112_LITERAL_AND_SELECTED_BUILDS_IDENTITY_AND_ARTIFACT_BINDING_PASS_NO_MODEL',routes=routes,unchanged_parent_or_components_compiled=0,derived_original_numeric_B1_units_compiled=1,selected_changed_wrapper_units_compiled=5,literal_control_wrapper_units_compiled=5);save();print(json.dumps({k:report[k] for k in ['status','optimization','actual_compiles','actual_links','actual_archives','model_executions']}));return report
 except BaseException as e:
  report.update(status='CURRENT_PUBLIC112_ORIGINAL_BUILD_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e));save();(out/'ORIGINAL_BUILD_EXCEPTION112.txt').write_text(traceback.format_exc());raise
 finally:subprocess.Popen=original

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--cache',type=pathlib.Path,required=True);p.add_argument('--provider-build',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.output.resolve(),a.cache.resolve(),a.provider_build.resolve(),a.opt)
