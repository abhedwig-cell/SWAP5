"""One actual public Energy16 trajectory and own native cold; preserve all failures."""
import argparse,json,pathlib,subprocess,sys,traceback,zipfile
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science104.ledger import audit,H
from app.soil_energy08 import original_project as public
from app.soil_energy08.protocol import frames
def main(bundle,case,forcing,out):
 assert out.is_dir() and not any(out.iterdir());actor=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain'],cwd=R)
 selected=public.preflight(case,forcing,surface_energy=True);binding=public.identity(bundle,case,forcing,surface_energy=True)
 assert binding['build']['water_acceptance']['policy']=='energy-cell-stock-v1'
 r=dict(status='BEFORE_CURRENT_PUBLIC_SURFACE104',actual_execution_source=actor,script_sha256=H(pathlib.Path(__file__).read_bytes()),binding=binding,selectors=selected,logical_model_calls=0,actual_model_child_processes=0,compiler_executions=0,events=[],whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 def save():(out/'CURRENT104.json').write_text(json.dumps(r,indent=2)+'\n')
 old=subprocess.Popen
 def observed(*args,**kwargs):
  argv=args[0] if args else kwargs['args'];argv=list(map(str,argv)) if not isinstance(argv,str) else [argv];name=pathlib.Path(argv[0]).stem.lower();row=dict(argv=argv,status='BEFORE_CHILD');r['events'].append(row);save()
  p=old(*args,**kwargs);row.update(status='STARTED',pid=p.pid)
  if name in ['energy08-donor','day_kernel']:r['actual_model_child_processes']+=1
  if name in ['gfortran','gcc','ar']:r['compiler_executions']+=1
  save();return p
 save();subprocess.Popen=observed
 try:
  r['logical_model_calls']+=1;save();r['full']=public.run(bundle,case,forcing,out/'full',2,surface_energy=True);save()
  checkpoint=out/'full/accepted-column-1-day-1.zip';checkpoint_sha=H(checkpoint.read_bytes())
  r['logical_model_calls']+=1;save();r['cold']=public.run(bundle,case,forcing,out/'cold',2,surface_energy=True,restart=checkpoint,restart_day=1);save()
  assert checkpoint_sha==H(checkpoint.read_bytes())
  def rows(kind):
   p=out/kind/'original';soil=list(frames(p/'energy08-trace.txt'));skin=(p/'energy16-surface.txt').read_text().splitlines();assert len(soil)==len(skin)
   result=[]
   for frame,line in zip(soil,skin):
    parts=line.split();assert parts[0]=='ENERGY16_SURFACE' and len(parts)==21;v=list(map(float,parts[1:]));assert v[:2]==list(frame[:2]);result.append((frame,v))
   return result
  full=rows('full');cold=rows('cold');assert [x for x in full if x[0][0]>=full[0][0][0]+1-1e-8]==cold
  def native(kind):
   with zipfile.ZipFile(out/kind/'accepted-column-1-day-2.zip') as z:
    assert z.testzip() is None;return {n:z.read(n) for n in public.host.CHECKPOINT_FILES}
  a=native('full');b=native('cold');assert a==b
  r['independent_full']=audit(full,keep=True);r['independent_cold']=audit(cold,keep=True);r['complete_native']={k:dict(bytes=len(v),sha256=H(v),own_cold_exact=v==b[k]) for k,v in a.items()}
  r.update(status='CURRENT_PUBLIC_SURFACE104_COMPLETE_FIXED_ORIGIN_SOIL_SKIN_ENERGY_AND_NATIVE_COLD_PASS',original_checkpoint_unchanged=True,raw_physical_cold_suffix_exact=True)
  assert r['compiler_executions']==0 and r['actual_model_child_processes']==4 and r['logical_model_calls']==2
  save();print(r['status'])
 except BaseException as e:r.update(status='CURRENT_PUBLIC_SURFACE104_ORIGINAL_FAILURE_NOT_QUALIFIED',exception=type(e).__name__,message=str(e));(out/'ORIGINAL_EXCEPTION.txt').write_text(traceback.format_exc());save();raise
 finally:subprocess.Popen=old
 assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()==actor and not subprocess.check_output(['git','status','--porcelain'],cwd=R)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=pathlib.Path,required=True);p.add_argument('--case',type=pathlib.Path,required=True);p.add_argument('--forcing',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();main(a.bundle,a.case,a.forcing,a.output)
