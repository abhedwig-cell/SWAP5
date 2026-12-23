"""Count actual paired public builds; execute no model during preparation."""
import argparse,json,os,pathlib,subprocess,sys,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science102.build_public import build as parent_build
from tests.nomacro_science108.components import prepare
from app.soil_energy24 import original_project as literal
from app.soil_energy108 import original_project as selected

def build(provider,out,opt,case,forcing):
 assert out.is_dir() and not any(out.iterdir());actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');switches=literal.preflight(case,forcing);assert switches.get('SWTILL',0)==0 and switches['SWMACRO']==0 and switches['SWBOTB']==6
 report=dict(status='BEFORE_CURRENT_PUBLIC108_PAIRED_BUILD',actual_source=actor,optimization=opt,selectors=switches,actual_compiles=0,actual_links=0,actual_archives=0,other_processes=0,model_executions=0,events=[],whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():(out/'BUILD_EXECUTION108.json').write_text(json.dumps(report,indent=2)+'\n')
 previous=subprocess.Popen
 def observed(*args,**kwargs):
  argv=list(map(str,args[0] if args else kwargs['args']));name=pathlib.Path(argv[0]).stem.lower();key='actual_compiles' if name in ['gfortran','gcc'] and '-c' in argv else 'actual_links' if name in ['gfortran','gcc'] and '-o' in argv else 'actual_archives' if name=='ar' else 'other_processes'
  e=dict(argv=argv,cwd=str(kwargs.get('cwd',os.getcwd())),status='BEFORE_PROCESS');report['events'].append(e);report[key]+=1;save()
  if name in ['energy24-donor','day_kernel','callback']:report['model_executions']+=1;save();raise AssertionError('Model invoked by build-only gate')
  q=previous(*args,**kwargs);e.update(status='PROCESS_STARTED',pid=q.pid);save();return q
 save();subprocess.Popen=observed
 try:
  components=out/'components';c=prepare(components,opt);report['component_receipt']=c;save();parent=out/'parent-build';parent.mkdir();parent_build('parent',parent,opt,provider,case)
  reports={}
  for name,model in [('literal',literal),('selected',selected)]:
   meta=model.build(parent/'parent',provider/'build',out/name,opt,case,forcing,components=components);reports[name]=dict(BUILD_sha256=H((out/name/'BUILD.json').read_bytes()),actual_build_source=meta['actual_source'],compiler_sha256=meta['compiler_sha256'],donor_sha256=meta['donor_sha256'],kernel_sha256=meta['kernel_sha256'],legacy_B1_sources_changed=meta['legacy_B1_sources_changed']);save()
  a=json.loads((out/'literal/BUILD.json').read_bytes());b=json.loads((out/'selected/BUILD.json').read_bytes());assert a['kernel_sha256']==b['kernel_sha256'] and a['sources']==b['sources'] and a['parent_BUILD']==b['parent_BUILD'] and a['compiler_sha256']==b['compiler_sha256'];assert not a['legacy_B1_sources_changed'] and b['legacy_B1_sources_changed'];selected.backend.validate(out/'selected',b['private_B1_rollback'])
  assert not b['original_archive_or_provider_modified'] and not b['production_default_E24_modified'] and report['model_executions']==0
  report.update(status='CURRENT_PUBLIC108_LITERAL_AND_SELECTED_BUILDS_IDENTITY_AND_ARTIFACT_BINDING_PASS_NO_MODEL',routes=reports,original_provider_temperature_unchanged=H((provider/'build/swap-obj/temperature.o').read_bytes())==b['original_temperature_object_sha256']);save();print(json.dumps({k:report[k] for k in ['status','optimization','actual_compiles','actual_links','actual_archives','model_executions']}));return report
 except BaseException as e:
  report.update(status='CURRENT_PUBLIC108_ORIGINAL_BUILD_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e));(out/'ORIGINAL_BUILD_EXCEPTION108.txt').write_text(traceback.format_exc());save();raise
 finally:subprocess.Popen=previous

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--provider',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--case',type=pathlib.Path,required=True);p.add_argument('--forcing',type=pathlib.Path,required=True);a=p.parse_args();build(a.provider.resolve(),a.output.resolve(),a.opt,a.case.resolve(),a.forcing.resolve())
