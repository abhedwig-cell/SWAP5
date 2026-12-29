"""Affected public full/own-cold composition, exact literal control, actual ports."""
import argparse,json,pathlib,struct,subprocess,sys,traceback,zipfile
from decimal import Decimal as D,localcontext
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science106.ledger import audit,CONTROLS
from app.soil_energy08.protocol import frames
from app.soil_energy24 import original_project as literal
from app.soil_energy108 import original_project as selected

def activity(directory):
 rows=(directory/'energy24-surface.txt').read_text().splitlines();assert len(rows)%4==0
 with localcontext() as ctx:
  ctx.prec=100;soil=intercepted=heat=D(0)
  for i in range(0,len(rows),4):
   v=list(map(D.from_float,map(float,rows[i+1].split())));w=list(map(D.from_float,map(float,rows[i+3].split())));assert len(v)==16 and len(w)==12 and v[4]>=0 and w[0]>=0;soil+=v[4];intercepted+=w[0];heat+=D.from_float(4.18)*(v[4]*v[5]+w[0]*w[2])
 return dict(actual_soil_gross_rain_cm=str(soil),actual_intercepted_rain_cm=str(intercepted),actual_gross_rain_heat_J_cm2=str(heat),all_actual_gross_rain_volumes_and_heat_zero=soil==intercepted==heat==0,raw_or_model_changed=False)

def native(directory,day,binding):
 with zipfile.ZipFile(directory/('accepted-column-1-day-'+str(day)+'.zip')) as z:
  assert z.testzip() is None;meta=json.loads(z.read('checkpoint.json'));files={n:z.read(n) for n in literal.host.CHECKPOINT_FILES};assert meta['binding']==binding and meta['receipt']['committed'] and meta['receipt']['day']==day and meta['files']=={n:H(b) for n,b in files.items()};return files

def main(build,case,forcing,out):
 assert out.is_dir() and not any(out.iterdir());actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');opt=json.loads((build/'selected/BUILD.json').read_bytes())['optimization'];switches=literal.preflight(case,forcing);assert switches.get('SWTILL',0)==0 and switches['SWBOTB']==6 and switches['SWMACRO']==0
 r=dict(status='BEFORE_CURRENT_PUBLIC108_PAIRED_FULL_AND_COLD',actual_execution_source=actor,optimization=opt,selectors=switches,logical_model_calls=0,actual_model_child_processes=0,compiler_executions=0,events=[],routes={},whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',universal_private_water_crop_rollback_qualified=False,excluded_pair_actual_selections=0)
 def save():(out/'CURRENT108.json').write_text(json.dumps(r,indent=2)+'\n')
 old=subprocess.Popen
 def observed(*args,**kwargs):
  argv=list(map(str,args[0] if args else kwargs['args']));name=pathlib.Path(argv[0]).stem.lower();event=dict(argv=argv,status='BEFORE_CHILD');r['events'].append(event);save()
  if name in ['gfortran','gcc','ar']:r['compiler_executions']+=1;save();raise AssertionError('Compiler invoked during model-only gate')
  q=old(*args,**kwargs);event.update(status='STARTED',pid=q.pid)
  if name in ['energy24-donor','day_kernel']:r['actual_model_child_processes']+=1
  save();return q
 save();subprocess.Popen=observed
 try:
  for name,model in [('literal',literal),('selected',selected)]:
   root=out/name;root.mkdir();bundle=build/name;binding,_=model.identity(bundle,case,forcing);r['routes'][name]=dict(binding=binding,books={},controls={});save()
   r['logical_model_calls']+=1;save();model.run(bundle,case,forcing,root/'full',3)
   fork=root/'full/accepted-column-1-day-2.zip';fork_sha=H(fork.read_bytes());forkfiles=native(root/'full',2,binding);assert forkfiles['macro.bin'].startswith(b'S5FW2401');restored=struct.unpack('=d',forkfiles['macro.bin'][-8:])[0]
   r['logical_model_calls']+=1;save();model.run(bundle,case,forcing,root/'cold',3,restart=fork,restart_day=2);assert H(fork.read_bytes())==fork_sha
   a=native(root/'full',3,binding);b=native(root/'cold',3,binding);assert a==b
   full=list(frames(root/'full/original/energy08-trace.txt'));cold=list(frames(root/'cold/original/energy08-trace.txt'));assert cold and [x for x in full if x[0]>=cold[0][0]]==cold
   def skin(kind):
    rows=(root/kind/'original/energy24-surface.txt').read_text().splitlines();assert len(rows)%4==0;result=[]
    for i in range(0,len(rows),4):
     h=rows[i].split();assert len(h)==5 and h[0]=='ENERGY24_SURFACE';result.append((float(h[1]),tuple(h[:4]),tuple(rows[i+1:i+4])))
    return result
   fs,cs=skin('full'),skin('cold');assert cs and [x for x in fs if x[0]>=cs[0][0]]==cs
   first_wet=list(map(float,(root/'cold/original/energy24-surface.txt').read_text().splitlines()[3].split()));assert first_wet[8]==restored and first_wet[6]>0
   route=r['routes'][name];route.update(complete_native_own_cold_exact={n:dict(bytes=len(raw),sha256=H(raw)) for n,raw in a.items()},raw_soil_physical_cold_suffix_exact=True,surface_cold_physical_rows_exact_with_only_input_trial_sequence_id_excluded=True,actual_restored_canopy_temperature=restored,actual_cold_initial_canopy_stock_cm=first_wet[6]);save()
   for kind in ['full','cold']:
    directory=root/kind/'original';book=audit(directory,keep=True);assert book['prefix106']['global_liquid_diagnostic']['qualified'];route['books'][kind]=book;rain=activity(directory);route['controls'][kind]={};route.setdefault('actual_rain_activity',{})[kind]=rain;save()
    for control in CONTROLS:
     try:audit(directory,control)
     except AssertionError as e:
      if control=='prefix-drift':assert e.args[0][:2]==('prefix106','prefix-drift') and D(e.args[0][-1])<=D('1e-9')
      role=dict(status='INTERPRETATION_REFUSED',reason=e.args,raw_or_model_changed=False)
     else:
      assert control=='rain-units' and rain['all_actual_gross_rain_volumes_and_heat_zero'],('Unqualified non-discriminating active control',name,kind,control)
      role=dict(status='NOT_APPLICABLE_ZERO_ACTUAL_GROSS_RAIN',source_proved_zero_port_activity=rain,scientific_PASS=False,raw_or_model_changed=False)
     route['controls'][kind][control]=role;save()
  preservation={}
  for kind in ['full','cold']:
   for n in ['energy08-trace.txt','energy24-surface.txt','energy24-original-input.txt','energy24-inventory.txt']:
    a=(out/'literal'/kind/'original'/n).read_bytes();b=(out/'selected'/kind/'original'/n).read_bytes();assert a==b,(kind,n);preservation[kind+'/'+n]=dict(bytes=len(a),sha256=H(a),selected_exact_to_literal=True)
   assert native(out/'literal'/kind,3,r['routes']['literal']['binding'])==native(out/'selected'/kind,3,r['routes']['selected']['binding'])
  assert r['compiler_executions']==0 and r['logical_model_calls']==4 and r['actual_model_child_processes']==8
  r.update(status='CURRENT_PUBLIC108_LITERAL_PRESERVATION_FULL_DECLARED_PREFIX_ENERGY_LIQUID_DIAGNOSTIC_AND_OWN_NATIVE_COLD_PASS',literal_public_trace_preservation=preservation,whole_SWAP_energy_qualified=False);save();print(json.dumps({k:r[k] for k in ['status','optimization','logical_model_calls','actual_model_child_processes','compiler_executions']}));return r
 except BaseException as e:
  r.update(status='CURRENT_PUBLIC108_ORIGINAL_RUNTIME_OR_READER_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e));(out/'ORIGINAL_EXCEPTION108.txt').write_text(traceback.format_exc());save();raise
 finally:subprocess.Popen=old
 assert git('rev-parse','HEAD').decode().strip()==actor and not git('status','--porcelain')

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--build',type=pathlib.Path,required=True);p.add_argument('--case',type=pathlib.Path,required=True);p.add_argument('--forcing',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();main(a.build.resolve(),a.case.resolve(),a.forcing.resolve(),a.output.resolve())
