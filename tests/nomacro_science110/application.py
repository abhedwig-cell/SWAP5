"""Affected public full/own-cold composition, exact literal control, actual ports."""
import argparse,json,pathlib,struct,subprocess,sys,traceback,zipfile
from decimal import Decimal as D,localcontext
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science110.ledger import audit
from app.soil_energy08.protocol import frames
from app.soil_energy22 import original_project as literal
from app.soil_energy110 import original_project as selected


def native(directory,day,binding):
 with zipfile.ZipFile(directory/('accepted-column-1-day-'+str(day)+'.zip')) as z:
  assert z.testzip() is None;meta=json.loads(z.read('checkpoint.json'));files={n:z.read(n) for n in literal.host.CHECKPOINT_FILES};assert meta['binding']==binding and meta['receipt']['committed'] and meta['receipt']['day']==day and meta['files']=={n:H(b) for n,b in files.items()};return files

def main(build,case,forcing,out,read_only=False):
 assert out.is_dir() and (read_only or not any(out.iterdir()));actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');opt=json.loads((build/'selected/BUILD.json').read_bytes())['optimization'];switches=literal.preflight(case,forcing);assert switches.get('SWTILL',0)==0 and switches['SWBOTB']==6 and switches['SWMACRO']==0
 r=dict(read_only_existing_outputs=read_only,status='BEFORE_CURRENT_PUBLIC110_PAIRED_FULL_AND_COLD',actual_execution_source=actor,optimization=opt,selectors=switches,logical_model_calls=0,actual_model_child_processes=0,compiler_executions=0,events=[],routes={},whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',universal_private_water_crop_rollback_qualified=False,excluded_pair_actual_selections=0)
 def save():(out/'CURRENT110.json').write_text(json.dumps(r,indent=2)+'\n')
 old=subprocess.Popen
 def observed(*args,**kwargs):
  argv=list(map(str,args[0] if args else kwargs['args']));name=pathlib.Path(argv[0]).stem.lower();event=dict(argv=argv,status='BEFORE_CHILD');r['events'].append(event);save()
  if name in ['gfortran','gcc','ar']:r['compiler_executions']+=1;save();raise AssertionError('Compiler invoked during model-only gate')
  q=old(*args,**kwargs);event.update(status='STARTED',pid=q.pid)
  if name in ['energy22-donor','day_kernel']:r['actual_model_child_processes']+=1
  save();return q
 save();subprocess.Popen=observed
 try:
  for name,model in [('literal',literal),('selected',selected)]:
   root=out/name;root.mkdir(exist_ok=read_only);bundle=build/name;binding,_=model.identity(bundle,case,forcing);r['routes'][name]=dict(binding=binding,books={},controls={});save()
   if not read_only:r['logical_model_calls']+=1;save();model.run(bundle,case,forcing,root/'full',3)
   fork=root/'full/accepted-column-1-day-1.zip';fork_sha=H(fork.read_bytes());forkfiles=native(root/'full',1,binding);assert forkfiles['macro.bin'].startswith(b'S5IC2201')
   if not read_only:r['logical_model_calls']+=1;save();model.run(bundle,case,forcing,root/'cold',3,restart=fork,restart_day=1)
   assert H(fork.read_bytes())==fork_sha
   a=native(root/'full',3,binding);b=native(root/'cold',3,binding);assert a==b
   full=list(frames(root/'full/original/energy08-trace.txt'));cold=list(frames(root/'cold/original/energy08-trace.txt'));assert cold and [x for x in full if x[0]>=cold[0][0]]==cold
   def skin(kind):
    rows=(root/kind/'original/energy22-surface.txt').read_text().splitlines();assert len(rows)%4==0;result=[]
    for i in range(0,len(rows),4):
     h=rows[i].split();assert len(h)==5 and h[0]=='ENERGY22_SURFACE';result.append((float(h[1]),tuple(h[:4]),tuple(rows[i+1:i+4])))
    return result
   fs,cs=skin('full'),skin('cold');assert cs and [x for x in fs if x[0]>=cs[0][0]]==cs
   route=r['routes'][name];route.update(complete_native_own_cold_exact={n:dict(bytes=len(raw),sha256=H(raw)) for n,raw in a.items()},raw_soil_physical_cold_suffix_exact=True,surface_cold_physical_rows_exact_with_only_input_trial_sequence_id_excluded=True,instantaneous_canopy_heat_native_bytes=0);save()
   for kind in ['full','cold']:
    directory=root/kind/'original';book=audit(directory);route['books'][kind]=book;save()
  preservation={}
  for kind in ['full','cold']:
   for n in ['energy08-trace.txt','energy22-surface.txt','energy22-original-input.txt']:
    a=(out/'literal'/kind/'original'/n).read_bytes();b=(out/'selected'/kind/'original'/n).read_bytes();assert a==b,(kind,n);preservation[kind+'/'+n]=dict(bytes=len(a),sha256=H(a),selected_exact_to_literal=True)
   assert native(out/'literal'/kind,3,r['routes']['literal']['binding'])==native(out/'selected'/kind,3,r['routes']['selected']['binding'])
  assert r['compiler_executions']==0 and r['logical_model_calls']==(0 if read_only else 4) and r['actual_model_child_processes']==(0 if read_only else 8)
  r.update(status='CURRENT_PUBLIC110_LITERAL_PRESERVATION_FULL_DECLARED_PREFIX_ENERGY_LIQUID_DIAGNOSTIC_AND_OWN_NATIVE_COLD_PASS',literal_public_trace_preservation=preservation,whole_SWAP_energy_qualified=False);save();print(json.dumps({k:r[k] for k in ['status','optimization','logical_model_calls','actual_model_child_processes','compiler_executions']}));return r
 except BaseException as e:
  r.update(status='CURRENT_PUBLIC110_ORIGINAL_RUNTIME_OR_READER_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e));(out/'ORIGINAL_EXCEPTION110.txt').write_text(traceback.format_exc());save();raise
 finally:subprocess.Popen=old
 assert git('rev-parse','HEAD').decode().strip()==actor and not git('status','--porcelain')

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--build',type=pathlib.Path,required=True);p.add_argument('--case',type=pathlib.Path,required=True);p.add_argument('--forcing',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--read-only',action='store_true');a=p.parse_args();main(a.build.resolve(),a.case.resolve(),a.forcing.resolve(),a.output.resolve(),a.read_only)
