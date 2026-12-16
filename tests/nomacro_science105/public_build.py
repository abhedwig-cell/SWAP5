"""Count the actual selected public energy build, without model execution."""
import json,os,pathlib,subprocess,traceback
from app.soil_energy08 import original_project as public
from app.soil_energy105.backend import validate
H=public.H

def build(parent,provider,out,opt,case):
 assert out.is_dir() and not any(out.iterdir())
 actor=subprocess.check_output(['git','rev-parse','HEAD'],cwd=public.ROOT).decode().strip();assert not subprocess.check_output(['git','status','--porcelain'],cwd=public.ROOT)
 r=dict(status='BEFORE_SELECTED_PUBLIC105_BUILD',actual_source=actor,optimization=opt,actual_compiles=0,actual_links=0,other_processes=0,model_executions=0,events=[])
 def save():(out/'BUILD_EXECUTION105.json').write_text(json.dumps(r,indent=2)+'\n')
 old=subprocess.Popen
 def observed(*args,**kwargs):
  argv=args[0] if args else kwargs['args'];argv=list(map(str,argv));name=pathlib.Path(argv[0]).stem.lower();key='actual_compiles' if name in ['gfortran','gcc'] and '-c' in argv else 'actual_links' if name in ['gfortran','gcc'] and '-o' in argv else 'other_processes'
  event=dict(argv=argv,cwd=str(kwargs.get('cwd',os.getcwd())),status='BEFORE_PROCESS');r['events'].append(event);r[key]+=1;save()
  if name in ['energy08-donor','day_kernel','callback']:r['model_executions']+=1;save();raise AssertionError('Model execution in build-only gate')
  p=old(*args,**kwargs);event.update(status='PROCESS_STARTED',pid=p.pid);save();return p
 save();subprocess.Popen=observed
 try:
  meta=public.build(parent,provider/'build',out/'energy',opt,case,water_acceptance='energy-cell-stock-v1',private_b1_rollback=True)
  assert meta['legacy_B1_sources_changed'] and meta['existing_legacy_objects_recompiled'] and meta['original_archive_or_provider_modified'] is False
  validate(out/'energy',meta['private_B1_rollback'])
  assert r['actual_compiles']==16 and r['actual_links']==1 and r['model_executions']==0
  r.update(status='SELECTED_PUBLIC105_BUILD_IDENTITY_AND_ARTIFACT_BINDING_PASS_NO_MODEL',private_B1_rollback=meta['private_B1_rollback'],BUILD_sha256=H((out/'energy/BUILD.json').read_bytes()));save();print(r['status']);return meta
 except BaseException as e:
  r.update(status='SELECTED_PUBLIC105_ORIGINAL_BUILD_FAILURE_NOT_QUALIFIED',exception=type(e).__name__,message=str(e));(out/'ORIGINAL_BUILD_EXCEPTION.txt').write_text(traceback.format_exc());save();raise
 finally:subprocess.Popen=old

