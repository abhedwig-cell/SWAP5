"""Recompute only new original-source export prefixes; inherit literal old claims."""
import io,json,zipfile
from decimal import Decimal as D
from tests.nomacro_science71.git_bytes import RetainedArchive,H,blobs,git
from tests.nomacro_science102.evidence import LogicalPath
from tests.nomacro_science111.original import original,DATA,INDEX
from tests.nomacro_science111.ledger import audit,CONTROLS,render

def selected(pin):
 retained=RetainedArchive(pin);r=json.loads(retained.read('audit/read-v1/PREFIX111.json'));summary=json.loads(retained.read('audit/QUALIFIED111_V1.json'));reconciliation=json.loads(retained.read('audit/CURRENT_E26_DEPENDENCY_RECONCILIATION111_V1.json'))
 assert r['status']==summary['status']=='ORIGINAL_E26_FOUR_NATIVE_TWO_CALENDAR_ALL_THERMAL_AND_EXPORT_PREFIX_READ_PASS' and len(r['contexts'])==24 and r['actual_thermal_prefixes']==16972 and r['actual_completed_export_prefixes']==24 and r['original_regular_HTTP_members_read_and_hashed']==6686 and not r['energy_refusals'] and not r['non_discriminating_controls']
 assert r['model_executions']==r['compiler_executions']==r['excluded_pair_actual_selections']==0 and not r['current_E26_runtime_qualified'] and not r['strict_private_B1_rollback_qualified']
 body,inverse,endpoint=render();assert retained.read('audit/read-v1/PREFIX_OBSERVER111.py')==body and json.loads(retained.read('audit/read-v1/PREFIX_OBSERVER_INVERSE111.json'))==inverse and retained.read('audit/read-v1/ACCEPTED_E26_ENDPOINT_OBSERVER.py')==endpoint
 source=reconciliation['source_files'];current=blobs('HEAD',sorted(source))
 for path,row in source.items():assert H(current[path])==row['current_git_sha256'],('Changed current E26 dependency after reconciliation',path)
 z,index=original();mf=json.loads(z.read('MANIFEST.json'));assert DATA==r['original_data'] and INDEX==r['original_part_index'] and mf['actual_scientific_source']==summary['original_scientific_source'] and mf['strict_private_B1_workspace_restored'] is False
 for name,row in mf['files'].items():b=z.read(name);assert len(b)==row['bytes'] and H(b)==row['sha256']
 frames=events=refused=na=members=0;observed={}
 for profile in r['original_profiles']:
  aid=profile['artifact'];http=z.read('audit/'+aid+'.zip');assert H(http)==profile['original_HTTP_sha256'];a=zipfile.ZipFile(io.BytesIO(http));assert a.testzip() is None
  inventory=json.loads(retained.read('audit/read-v1/'+aid+'-ORIGINAL_MEMBERS111.json'));assert set(inventory)=={i.filename for i in a.infolist() if not i.is_dir()}
  for name,row in inventory.items():b=a.read(name);assert len(b)==row['bytes'] and H(b)==row['sha256'];members+=1
  for calendar,days,post in [('application',4,3),('later-harvest',5,4)]:
   assert a.read(calendar+'/REFERENCE_period.py')==endpoint
   selector=reconciliation['original_case_selectors'][aid+'/'+calendar];assert H(a.read(calendar+'/case/swap.swp'))==selector['original_case_sha256'] and selector['selectors']['SWMACRO']==0 and selector['selectors']['SWBOTB']==6 and selector['excluded_pair_impossible_with_actual_bottom6']
   for kind,start in [('full',0),('cold',2),('cold-bare',post)]:
    key=aid+'-'+calendar+'-'+kind;base=LogicalPath(a.read,calendar);directory=base/kind/'original';origin=None if not start else base/'full'/('accepted-column-1-day-'+str(start)+'.zip');final=base/kind/('accepted-column-1-day-'+str(days)+'.zip')
    book=audit(directory,origin,final);expected=json.loads(retained.read('audit/read-v1/'+key+'-BOOK111.json'));assert book==expected,('New prefix book changed',key)
    old=json.loads(a.read(calendar+'/APPLICATION_RESULT.json'));assert {k:v for k,v in book.items() if k!='prefix111'}==old['reports'][kind]['period']
    prefix=book['prefix111'];frames+=prefix['thermal_prefixes'];events+=prefix['completed_event_prefixes'];observed[key]=r['contexts'][key]
    for control in CONTROLS:
     role=r['controls'][key][control]
     if role['status']=='NOT_APPLICABLE_NO_ORIGINAL_COMPLETED_EXPORT':
      assert control in ['omit-export','reverse-export'] and not prefix['completed_event_prefixes'] and not book['completed_liquid_export_events'] and D(book['independent_external_liquid_export_J_cm2'])==0 and role['scientific_PASS'] is False;na+=1;continue
     assert role['status']=='INTERPRETATION_REFUSED'
     try:audit(directory,origin,final,control)
     except AssertionError as error:
      reason=error.args[0] if error.args else str(error);assert json.loads(json.dumps(reason))==role['reason'];refused+=1
      if control=='prefix-drift':assert reason[:2]==('prefix111','prefix-drift') and D(reason[-1])<=D('1e-9')
     else:raise AssertionError(('Accepted invalid energy interpretation',key,control))
 assert (frames,events,refused,na,members)==(16972,24,80,16,6686)
 assert D(summary['maximum_absolute_prefix_residual_J_cm2'])<=D('1e-9') and D(summary['maximum_absolute_local_residual_J_cm2'])<=D('1e-9')
 return dict(status='FRESH_ORIGINAL_E26_ALL_THERMAL_AND_EXPORT_PREFIX_AND_ACTIVE_CONTROL_READ_PASS',contexts=observed,actual_thermal_prefixes=frames,actual_completed_export_prefixes=events,active_interpretation_refusals=refused,zero_export_NOT_APPLICABLE_nonPASS=na,original_regular_HTTP_members_read_and_hashed=members,summary=summary,changed_current_E26_dependencies=reconciliation['changed_dependencies'],current_E26_runtime_qualified=False,strict_private_B1_rollback_qualified=False,original_manufactured_roles_preserved=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
