"""Instrument the real public provider/parent/energy builders; execute no model."""
import argparse,json,os,pathlib,subprocess,sys,time,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R));sys.path.insert(0,str(R/'app/hybrid_water'))
from tests.nomacro_science71.git_bytes import H,git
from app.soil_energy08 import original_project as public

def build(phase,out,opt,provider,case):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 assert out.is_dir();record_path=out/('BUILD_'+phase.upper()+'_EXECUTION102.json');assert not record_path.exists()
 r=dict(status='BEFORE_PUBLIC102_BUILD',phase=phase,actual_source=actor,optimization=opt,source_sha256={p:H((R/p).read_bytes()) for p in ['tests/nomacro_science102/build_public.py','app/soil_energy08/original_project.py','app/soil_energy08/water_acceptance.py']},actual_compiles=0,actual_links=0,actual_archives=0,other_processes=0,events=[],model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():record_path.write_text(json.dumps(r,indent=2)+'\n')
 original_run=subprocess.run
 def observed_run(*args,**kwargs):
  cmd=args[0] if args else kwargs['args'];cmd=list(map(str,cmd)) if not isinstance(cmd,str) else [cmd]
  n=len(r['events']);event=dict(argv=cmd,cwd=str(kwargs.get('cwd',os.getcwd())),status='BEFORE_PROCESS');r['events'].append(event);save();start=time.monotonic()
  compiler=pathlib.Path(cmd[0]).stem.lower() in ['gfortran','gcc']
  key='actual_compiles' if compiler and '-c' in cmd else 'actual_links' if compiler and '-o' in cmd else 'actual_archives' if pathlib.Path(cmd[0]).stem.lower()=='ar' else 'other_processes'
  r[key]+=1;save()
  try:p=original_run(*args,**kwargs)
  except Exception as e:event.update(status='PROCESS_EXCEPTION',exception=type(e).__name__,seconds=time.monotonic()-start);save();raise
  event.update(status='PROCESS_RETURNED',returncode=p.returncode,seconds=time.monotonic()-start)
  for field in ['stdout','stderr']:
   body=getattr(p,field,None)
   if body is not None:
    body=body.encode('utf8') if isinstance(body,str) else body;name=f'{phase}-command{n:03d}.{field}';(out/name).write_bytes(body);event[field]=dict(path=name,bytes=len(body),sha256=H(body))
  save();return p
 save();subprocess.run=observed_run
 try:
  if phase=='provider':
   import user_prepare
   result=user_prepare.prepare(out/'provider');assert result['original_model_executions']==0
   r['provider_arithmetic_profile']=result['floating_point_profile'];r['provider_compiler_identity']=result['toolchain']
   r['fresh_provider_reason']='Public application requires gnu-x86_64-separate-ops-v1 flags; science101 original95 products use a different recorded flag profile. No equivalence or ABI substitution is asserted.'
  elif phase=='parent':
   from tools.solute import run_water
   argv=sys.argv;sys.argv=['run_water.py','--model','HYBRID_NOMACRO_WATER','--experimental-project',str(case),'--original-output','--experimental-soil-table-policy','original-tspack-v1','--reference-work',str(provider),'--build-only','--kernel-opt',opt,'--donor-opt',opt,'--output',str(out/'parent')]
   try:result=run_water.main()
   finally:sys.argv=argv
   assert result in (None,0)
  else:
   result=public.build(out/'parent',provider/'build',out/'energy',opt,case,water_acceptance='energy-cell-stock-v1')
   r['water_acceptance']=result['water_acceptance'];assert result['legacy_B1_sources_changed'] is False
  r['status']='PUBLIC102_BUILD_COMPLETE_NO_MODEL';save()
 except BaseException as e:
  r.update(status='PUBLIC102_BUILD_REFUSAL_NOT_QUALIFIED',exception=type(e).__name__,message=str(e));(out/(phase+'-exception.txt')).write_text(traceback.format_exc());save();raise
 finally:subprocess.run=original_run
 assert git('rev-parse','HEAD').decode().strip()==actor and not git('status','--porcelain')
 print(json.dumps({k:r[k] for k in ['status','phase','actual_source','actual_compiles','actual_links','actual_archives','other_processes','model_executions']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--phase',choices=['provider','parent','energy'],required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--provider',type=pathlib.Path);p.add_argument('--case',type=pathlib.Path);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.phase,a.output.resolve(),a.opt,a.provider.resolve() if a.provider else None,a.case.resolve() if a.case else None)
