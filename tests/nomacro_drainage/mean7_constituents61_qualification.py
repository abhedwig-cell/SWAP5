"""Selected fresh mean7 constituent contexts; retain old pilot separately, never relabel it."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water')]
from experimental_project import load
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for key in ('inputs','reference-work','build','output'):p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--optimization',choices=('O0','O2'),required=True)
 p.add_argument('--phase',choices=('primary','interfaces'),required=True)
 p.add_argument('--retained-original-pilot',type=Path)
 a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 manifest=json.loads((a.inputs/'INPUTS.json').read_bytes());rows=manifest['cases'];assert len(rows)==6
 if a.retained_original_pilot is not None:
  assert a.optimization=='O0' and sys.platform=='win32'
  old=json.loads((a.retained_original_pilot/'RESULT.json').read_bytes())
  assert old['actual_source']=='0bc5da3a9218468fd4c43afba7de691e0b7966be' and old['actual_BUILD_sha256']=='5ae70129f59e6f2886a5ac2805bdbaa4f91a13d7ab74c3c997dc0e3572fb704b'
  assert old['status']=='BOUNDED_MEAN7_CONSTITUENT61_FOURDAY_WATER_CONSTITUENT_EXACT_FULL_NATIVE_COLD_AND_OUTPUT_PASS_NOT_ADMITTED'
  rows=rows[1:]
 if a.phase=='primary':assert a.build.is_dir() and not list(a.build.iterdir());a.output.mkdir()
 else:assert json.loads((a.output/'PRIMARY.json').read_bytes())['status']=='SELECTED_FRESH_CONSTITUENT61_PRIMARY_AND_COLD_PASS_NOT_ADMITTED'
 target=a.output/(a.phase.upper()+'.json');assert not target.exists()
 q=dict(status='RUNNING_SELECTED_CONSTITUENT61_'+a.phase.upper(),actual_observer=head,optimization=a.optimization,
  input_manifest_sha256=H((a.inputs/'INPUTS.json').read_bytes()),commands=[],contexts=[],old_primary_periods_reexecuted=0,
  original_conservative_pilot_separately_retained_not_rebound=str(a.retained_original_pilot) if a.retained_original_pilot else None,canonical_admission=False)
 save=lambda:target.write_bytes(json.dumps(q,indent=2).encode()+b'\n');save()
 def run(cmd,role,cap):
  item=dict(role=role,command=list(map(str,cmd)));q['commands'].append(item);save();started=time.perf_counter()
  try:
   with (a.output/(role+'.stdout')).open('xb') as out,(a.output/(role+'.stderr')).open('xb') as err:v=subprocess.run(item['command'],cwd=R,stdout=out,stderr=err,timeout=cap)
   item['returncode']=v.returncode;v.check_returncode()
  except subprocess.TimeoutExpired:item['wall_censored']=True;item['returncode']=None;raise
  finally:item['seconds']=time.perf_counter()-started;save()
 try:
  for row in rows:
   name=row['name'];inputs=a.inputs/name;project=load(inputs,original_output=True)
   assert dict(project.input_inventory)==row['input_inventory']
   root=a.build/name;profile=a.output/(name+'-profile');bundle=root/'bundle'
   if a.phase=='primary':
    root.mkdir()
    run([sys.executable,'-B',R/'tests/nomacro_drainage/mean7_constituents61_feedback.py','--inputs',inputs,'--reference-work',a.reference_work,'--build',root,'--output',profile,'--optimization',a.optimization],name+'-feedback',420)
   raw=(profile/'RESULT.json').read_bytes();prior=json.loads(raw);br=(bundle/'BUILD.json').read_bytes()
   assert prior['status']=='BOUNDED_MEAN7_CONSTITUENT61_FOURDAY_WATER_CONSTITUENT_EXACT_FULL_NATIVE_COLD_AND_OUTPUT_PASS_NOT_ADMITTED'
   assert prior['actual_BUILD_sha256']==H(br) and prior['input_inventory']==dict(project.input_inventory) and len(prior['own_cold'])==1
   item=dict(name=name,profile=str(profile),build=str(bundle),actual_model_source=prior['actual_source'],actual_BUILD_sha256=H(br),profile_sha256=H(raw));q['contexts'].append(item);save()
   if a.phase=='interfaces':
    probe=a.build/(name+'-probe');probe.mkdir()
    selected=[('native_probe','witness',['--work',probe]),('native_controls','native',[]),('public_transactions','public',['--day','2'])]
    if project.solute:selected.append(('native_stock_probe','stock',['--day','2','--soil-table-policy','original-tspack-v1','--expect-refusal']))
    if project.age:selected.append(('age_cache_controls','cache',[]))
    for script,label,extra in selected:
     out=a.output/(name+'-'+label)
     run([sys.executable,'-B',R/'tests/nomacro_drainage'/('mean7_constituents61_'+script+'.py'),'--inputs',inputs,'--reference-work',a.reference_work,'--build',bundle,'--profile',profile,'--output',out,*extra],name+'-'+label,600)
     value=(out/'RESULT.json').read_bytes();record=json.loads(value)
     assert record['actual_BUILD_sha256']==H(br)
     expected={'witness':'ACTUAL_PRODUCTION_MEAN7_OBJECT_ALL_LOADED_PARAMETER_BITS_AND_READONLY_MAIN_INVERSE_PASS_ZERO_MODEL_DAYS','native':'TWENTY_NINE_COMPILED_CONSTITUENT61_FOOTER_KIND_REFUSALS_PUBLIC_EARLY_REFUSALS_AND_TWO_GENUINE_INITIALIZATIONS_PASS','public':'PUBLIC_MEAN7_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS','stock':'REAL_COMPILED_CDE_NATIVE_STOCK_INCONSISTENCY_REFUSED_BEFORE_READY_PASS','cache':'TWENTY_FIVE_COMPILED_AGE61_NUMERIC_CACHE_REFUSALS_PUBLIC_EARLY_REFUSALS_AND_TWO_GENUINE_INITIALIZATIONS_PASS'}
     assert record['status']==expected[label];item[label]=dict(path=str(out),result_sha256=H(value));save()
   assert (bundle/'BUILD.json').read_bytes()==br
   print('ACTUAL_CONSTITUENT61_CONTEXT_PASS',a.phase,name,a.optimization,flush=True)
  assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()==head
  q.update(status='SELECTED_FRESH_CONSTITUENT61_PRIMARY_AND_COLD_PASS_NOT_ADMITTED' if a.phase=='primary' else 'SELECTED_FRESH_CONSTITUENT61_NATIVE_PUBLIC_AND_STOCK_INTERFACES_PASS_NOT_ADMITTED',fresh_contexts=len(rows),primary_days_this_phase=4*len(rows) if a.phase=='primary' else 0)
 except subprocess.TimeoutExpired as error:q.update(status='CENSORED_SELECTED_CONSTITUENT61_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 except Exception as error:q.update(status='FAILED_SELECTED_CONSTITUENT61_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)


if __name__=='__main__':main()
