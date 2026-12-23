"""Read retained native export calendars; execute no model or compiler."""
import argparse,io,json,pathlib,subprocess,sys,traceback,zipfile
from decimal import Decimal as D
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science111.original import original,DATA,INDEX,H
from tests.nomacro_science111.ledger import audit,render,CONTROLS
from tests.nomacro_energy26.reference import native_state
from tests.nomacro_science71.git_bytes import git

def main(out,cache):
 assert out.is_dir() and cache.is_dir() and not any(out.iterdir()) and not any(cache.iterdir())
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 body,inverse,accepted=render();report=dict(status='BEFORE_ORIGINAL_E26_ALL_PREFIX_READ',actual_reader_source=actor,original_data=DATA,original_part_index=INDEX,contexts={},controls={},original_manufactured_roles_preserved=True,current_E26_runtime_qualified=False,strict_private_B1_rollback_qualified=False,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',production_default_B1_patch_selected=False,model_executions=0,compiler_executions=0,excluded_pair_actual_selections=0,root_task_active=True)
 def save():(out/'PREFIX111.json').write_text(json.dumps(report,indent=2)+'\n')
 save();(out/'PREFIX_OBSERVER111.py').write_bytes(body);(out/'PREFIX_OBSERVER_INVERSE111.json').write_text(json.dumps(inverse,indent=2)+'\n');(out/'ACCEPTED_E26_ENDPOINT_OBSERVER.py').write_bytes(accepted)
 try:
  z,index=original();mf=json.loads(z.read('MANIFEST.json'));assert mf['actual_scientific_source']=='86344ab8a8e706c87ad7eb15050e04e08f62baae' and mf['native_contexts']==4 and mf['original_native_jobs_all_success'] and mf['independent_reader_contexts_all_pass'] and mf['strict_private_B1_workspace_restored'] is False
  for name,row in mf['files'].items():
   b=z.read(name);assert len(b)==row['bytes'] and H(b)==row['sha256']
  (out/'ORIGINAL_OUTER_CUSTODY111.json').write_text(json.dumps(dict(data=DATA,index=INDEX,whole=index,manifest=mf),indent=2)+'\n')
  profiles=[];all_frames=all_events=all_members=0;failures=[];nondiscriminating=[]
  for alias in sorted(n for n in mf['files'] if n.startswith('audit/') and n.endswith('.zip')):
   aid=pathlib.PurePosixPath(alias).stem;http=z.read(alias);a=zipfile.ZipFile(io.BytesIO(http));assert a.testzip() is None
   inventory={}
   for info in a.infolist():
    if info.is_dir():continue
    name=info.filename;b=a.read(info);inventory[name]=dict(bytes=len(b),sha256=H(b));all_members+=1
   assert len(inventory)==len([i for i in a.infolist() if not i.is_dir()])
   (out/(aid+'-ORIGINAL_MEMBERS111.json')).write_text(json.dumps(inventory,indent=2)+'\n')
   producer=json.loads(a.read('RESULT.json'));assert producer['actual_source']==mf['actual_scientific_source'] and producer['excluded_pair_actual_selections']==0 and producer['strict_all_private_B1_workspace_restored'] is False
   profile=dict(artifact=aid,original_HTTP_sha256=H(http),compiler_sha256=producer['compiler_sha256'],optimization=producer['optimization'],actual_source=producer['actual_source']);profiles.append(profile)
   target=cache/aid;target.mkdir();materialized={}
   for name,row in inventory.items():
    p=pathlib.PurePosixPath(name)
    wanted=len(p.parts)>=3 and p.parts[0] in ['application','later-harvest'] and p.parts[1] in ['full','cold','cold-bare'] and (p.suffix in ['.txt','.bin','.zip','.json','.jsonl'])
    if not wanted:continue
    assert not p.is_absolute() and '..' not in p.parts and ':' not in name
    dst=target.joinpath(*p.parts);dst.parent.mkdir(parents=True,exist_ok=True);b=a.read(name);dst.write_bytes(b);assert H(dst.read_bytes())==row['sha256'];materialized[name]=row
   (out/(aid+'-MATERIALIZED111.json')).write_text(json.dumps(dict(original_profile=profile,original_archive=alias,files=materialized),indent=2)+'\n')
   for calendar,days,post in [('application',4,3),('later-harvest',5,4)]:
    assert a.read(calendar+'/REFERENCE_period.py')==accepted
    old=json.loads(a.read(calendar+'/APPLICATION_RESULT.json'));assert old['primary_days_reexecuted']==0 and old['strict_private_B1_workspace_restoration'] is False
    for kind,start in [('full',0),('cold',2),('cold-bare',post)]:
     key=aid+'-'+calendar+'-'+kind;base=target/calendar;directory=base/kind/'original';origin=None if not start else base/'full'/('accepted-column-1-day-'+str(start)+'.zip');final=base/kind/('accepted-column-1-day-'+str(days)+'.zip')
     if kind=='cold-bare':assert native_state(origin)[0]==0
     if start:
      for day in range(start+1,days+1):
       with zipfile.ZipFile(base/'full'/('accepted-column-1-day-'+str(day)+'.zip')) as hot,zipfile.ZipFile(base/kind/('accepted-column-1-day-'+str(day)+'.zip')) as cold:
        assert all(hot.read(n)==cold.read(n) for n in ['result.end','macro.bin'])
      assert old['reports'][kind]['complete_native_and_physical_suffix_exact']
     try:
      book=audit(directory,origin,final);prefix=book['prefix111'];endpoint={k:v for k,v in book.items() if k!='prefix111'};assert endpoint==old['reports'][kind]['period'],('Changed accepted E26 endpoint book',key)
      (out/(key+'-BOOK111.json')).write_text(json.dumps(book,indent=2)+'\n')
      report['contexts'][key]=dict(original_profile=profile,calendar=calendar,kind=kind,endpoint_book_exact=endpoint,prefix_count=prefix['prefix_count'],thermal_prefixes=prefix['thermal_prefixes'],completed_event_prefixes=prefix['completed_event_prefixes'],maximum_absolute_prefix_residual_J_cm2=prefix['maximum_absolute_prefix_residual_J_cm2'],maximum_absolute_local_residual_J_cm2=prefix['maximum_absolute_local_residual_J_cm2'],original_local_cell_skin_leaf_root_book_preserved=old['reports'][kind]['local'],own_cold_native_endpoints_exact=bool(start),current_E26_runtime_qualified=False,strict_private_B1_rollback_qualified=False)
      all_frames+=prefix['thermal_prefixes'];all_events+=prefix['completed_event_prefixes']
     except AssertionError as e:
      report['contexts'][key]=dict(status='ORIGINAL_PREFIX111_REFUSAL_PRESERVED_NOT_QUALIFIED',reason=str(e));failures.append(key);save();continue
     report['controls'][key]={}
     for control in CONTROLS:
      if control in ['omit-export','reverse-export'] and not prefix['completed_event_prefixes']:
       assert endpoint['completed_liquid_export_events']==0 and D(endpoint['independent_external_liquid_export_J_cm2'])==0
       report['controls'][key][control]=dict(status='NOT_APPLICABLE_NO_ORIGINAL_COMPLETED_EXPORT',scientific_PASS=False);continue
      try:audit(directory,origin,final,control)
      except AssertionError as e:
       reason=e.args[0] if e.args else str(e)
       if control=='prefix-drift':assert isinstance(reason,tuple) and reason[:2]==('prefix111','prefix-drift') and D(reason[-1])<=D('1e-9')
       report['controls'][key][control]=dict(status='INTERPRETATION_REFUSED',reason=reason,model_or_original_raw_changed=False)
      else:report['controls'][key][control]=dict(status='NOT_DISCRIMINATING_IN_THIS_ORIGINAL_CONTEXT',scientific_PASS=False);nondiscriminating.append([key,control])
     save()
  assert len(profiles)==4 and len({(p['compiler_sha256'],p['optimization']) for p in profiles})==4 and len(report['contexts'])==24
  report.update(status='ORIGINAL_E26_FOUR_NATIVE_TWO_CALENDAR_ALL_THERMAL_AND_EXPORT_PREFIX_READ_PASS' if not failures and not nondiscriminating else 'ORIGINAL_PREFIX111_FAILURE_OR_NONDISCRIMINATING_CONTROL_PRESERVED_NOT_QUALIFIED',original_profiles=profiles,actual_thermal_prefixes=all_frames,actual_completed_export_prefixes=all_events,original_regular_HTTP_members_read_and_hashed=all_members,energy_refusals=failures,non_discriminating_controls=nondiscriminating)
  save();assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');print(json.dumps({k:v for k,v in report.items() if k not in ['contexts','controls']}));return report
 except BaseException as e:
  report.update(status='ORIGINAL_PREFIX111_READER_EXCEPTION_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e));save();(out/'ORIGINAL_READER_EXCEPTION111.txt').write_text(traceback.format_exc());raise

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--cache',type=pathlib.Path,required=True);a=p.parse_args();main(a.output.resolve(),a.cache.resolve())
