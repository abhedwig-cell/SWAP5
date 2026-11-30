"""Assess exact own native65 failure path and active true rejection; no models."""
from pathlib import Path
import json,hashlib,zipfile
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'integration/macro-complete01';res=json.loads((R/'RESOURCE_PATHS.json').read_text());reports=[];reference={}
sha=lambda b:hashlib.sha256(b).hexdigest()
for opt in ['O0','O2']:
 b=Path(res[opt]['path']);normal=b/'REJECTION45R1_NORMAL_OWN65TO66';direct=b/'REJECTION45R1_DIRECT_OWN65TO66';continuous=b/'REJECTION45R1_CONTINUOUS64TO66'
 routes=[]
 for name in ['NATIVE45_CONTINUOUS','NATIVE45_OWN','REJECTION45_NORMAL_OWN65TO66','REJECTION45_DIRECT_OWN65TO66','REJECTION45R1_NORMAL_OWN65TO66','REJECTION45R1_DIRECT_OWN65TO66','REJECTION45R1_CONTINUOUS64TO66']:
  d=b/name;q=json.loads((d/'RESULT.json').read_text());assert q['status']=='FAILED' and q['requested_day']==66 and q['elapsed_seconds']<20 and q['cap_seconds']==20
  assert not (d/'accepted-column-1-day-66.zip').exists()
  assert [x['day'] for x in q['rows']]==([65] if 'CONTINUOUS' in name else [])
  routes.append(dict(label=name,seconds=q['elapsed_seconds'],cap_seconds=20,status=q['status'],accepted_days=[x['day'] for x in q['rows']]))
  if 'CONTINUOUS' in name:
   with zipfile.ZipFile(d/'accepted-column-1-day-65.zip') as z,zipfile.ZipFile(b/'RESTORE44_CONTEXT64TO65/accepted-column-1-day-65.zip') as parent:
    for n in ['macro.bin','result.end']:assert z.read(n)==parent.read(n)
 suffix=[x for x in (b/'NATIVE45_CONTINUOUS/original/jac37_trace.txt').read_text().splitlines() if float(x.split()[0])>=35860]
 own=(b/'NATIVE45_OWN/original/jac37_trace.txt').read_text().splitlines();assert own==suffix and len(own)==278
 if opt=='O0':reference['trace66']=own
 else:assert reference['trace66']==own
 # The observational controller/head hooks must not change the actual trace.
 for d in [normal,continuous]:
  rows=[x for x in (d/'original/jac37_trace.txt').read_text().splitlines() if float(x.split()[0])>=35860];assert rows==own
 for d in [b/'NATIVE45_OWN',normal,direct,continuous]:
  error=(d/'original/donor.stderr').read_text()
  assert 'FRESH_UNREDUCED_SCALE_REQUEST' in error and '35860.05' in error
 events=[x.split() for x in (normal/'original/replay_events.txt').read_text().splitlines()]
 big=[x for x in events if int(x[0])==2 and float(x[2])==.002]
 assert len(big)==1 and int(big[0][3])==31 and big[0][4]=='T' and big[0][5]=='F' and float(big[0][6])==1 and int(big[0][7])==0
 first=[x for x in events if int(x[0])==2 and abs(float(x[2])-.002/3)<1e-16]
 assert len(first)==1 and first[0][4]=='T'
 active=[x.split() for x in (normal/'original/replay_active45.txt').read_text().splitlines()]
 large_active=[x for x in active if float(x[1])==.002 and int(x[5])==2 and float(x[6])==1 and int(x[7])>0 and float(x[8])>0]
 assert len(large_active)==3 and max(int(x[7]) for x in large_active)==4
 small_active=[x for x in active if float(x[1])<.002]
 assert small_active==[x.split() for x in (direct/'original/replay_active45.txt').read_text().splitlines()]
 mutated=[];hashes={}
 for kind in ['physical','matrix']:
  origin=(normal/f'original/replay_begin_{kind}.bin').read_bytes()
  assert origin==(normal/f'original/replay_large_restored_{kind}.bin').read_bytes()
  assert origin==(normal/f'original/replay_firstsmall_begin_{kind}.bin').read_bytes()
  assert origin==(normal/f'original/replay_firstsmall_restored_{kind}.bin').read_bytes()
  assert origin==(direct/f'original/replay_begin_{kind}.bin').read_bytes()
  assert origin==(direct/f'original/replay_firstsmall_begin_{kind}.bin').read_bytes()
  assert origin==(direct/f'original/replay_firstsmall_restored_{kind}.bin').read_bytes()
  assert origin==(continuous/f'original/replay_begin_{kind}.bin').read_bytes()
  mutated.append((normal/f'original/replay_rejected_{kind}.bin').read_bytes()!=origin)
  hashes['origin_'+kind]=sha(origin)
 assert any(mutated)
 for kind in ['physical','matrix','flux']:
  firstsmall=(normal/f'original/replay_firstsmall_return_{kind}.bin').read_bytes()
  assert firstsmall==(direct/f'original/replay_firstsmall_return_{kind}.bin').read_bytes()
  assert firstsmall==(continuous/f'original/replay_firstsmall_return_{kind}.bin').read_bytes()
  hashes['firstsmall_return_'+kind]=sha(firstsmall)
  # Final failed dtmin trial is also exact after the same retry chain.
  final=(normal/f'original/replay_small_return_{kind}.bin').read_bytes()
  assert final==(direct/f'original/replay_small_return_{kind}.bin').read_bytes()
  hashes['dtmin_return_'+kind]=sha(final)
 if opt=='O0':reference['snapshots']=hashes
 else:assert reference['snapshots']==hashes
 reports.append(dict(opt=opt,routes=routes,own_vs_continuous_day66_jacobian_rows_exact=278,own_vs_continuous_failure_origin_physical25_matrix_exact=True,unforced_large_rejection=big[0],first_smaller_rejection=first[0],active_large_iterations=len(large_active),max_active_domain_cells=4,physical25_matrix_restoration_exact=True,rejected_trial_mutated_physical_matrix=mutated,first_smaller_and_direct_return_physical25_matrix_flux_exact=True,all_smaller_active_observations_exact=True,sha256=hashes))
out=dict(stage='BLOCK45_NATIVE65_FAILURE_PATH_AND_ACTIVE_REJECTION_QUALIFIED',results=reports,models_launched_by_assessor=0,
 verdict='Own native65 reproduces the continuous trajectory through an identical genuine active rejection. Rollback and direct FIRST smaller trial are exact; smaller trial and finaldtmin also refuse. No accepted66.',
 limits=['Day65 remains last accepted day; no accepted66 native endpoint or day66 inventory claim','Native qualification covers the observed continuation/failure path and exact failure-origin state, not an accepted continuation day','Initial V45dump names retained only the final smaller return; V45r1 adds non-overwritten FIRST smaller snapshots','One initial runner-path typo failed preflight before model launch; corrected input remains exact original V44accepted65 package','No physics, tolerance, iteration budget or flux rule changed'],
 next_action='Diagnose the complete current residual/operator and kind0/kind2 contact transitions at originalt35860.052 using these exact original own65 and continuous contexts. Determine cause before any numerical or physical correction; no unchanged model repeat or broad period campaign.')
(R/'BLOCK45_NATIVE_REJECTION_QUALIFICATION.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(native_failure_path_exact=True,true_active_rejection=True,rollback_physical25_matrix_exact=True,direct_FIRST_smaller_physical_matrix_flux_exact=True,first_smaller_accepted=False,day66_accepted=False)))
