"""Qualify the scoped BLOCK43 repair from existing original-day64 O0/O2 runs."""
from pathlib import Path
import json,hashlib,math,zipfile,collections
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'integration/macro-complete01';res=json.loads((R/'RESOURCE_PATHS.json').read_text())
sha=lambda data:hashlib.sha256(data).hexdigest();reports=[];native={};common_row=None;common_fd=None;common_face=None;common_accept=None
for opt in ['O0','O2']:
 b=Path(res[opt]['path']);old=b/'worker-coupled-full-matrix-v40';new=b/'worker-coupled-attached-restore-v44'
 om=json.loads((old/'BUILD.json').read_text());nm=json.loads((new/'BUILD.json').read_text())
 for folder,meta in [(old,om),(new,nm)]:
  for n,digest in meta['identity']['donor_generated'].items():assert sha((folder/n).read_bytes())==digest
 oldrate=(old/'macrorate.f90').read_text();newrate=(new/'macrorate.f90').read_text()
 assert oldrate.count('if (ic > flow_bottom .OR. ic < flow_top) then')==2
 assert newrate==oldrate.replace('if (ic > flow_bottom .OR. ic < flow_top) then','if (ic > flow_bottom .OR. ic < flow_top .OR. (flow_kind==2.and.h(ic)<0d0)) then')
 oldjac=(old/'macro_stock_rank2.f90').read_text();newjac=(new/'macro_stock_rank2.f90').read_text()
 assert oldjac.count('if(cell>=flow_top.and.cell<=flow_bottom)then')==1
 assert newjac==oldjac.replace('if(cell>=flow_top.and.cell<=flow_bottom)then','if(cell>=flow_top.and.cell<=flow_bottom.and.flow_kind/=2)then')
 a=om['identity']['coupled_macro']['owner_objects_sha256'];c=nm['identity']['coupled_macro']['owner_objects_sha256']
 assert {n for n in a if a[n]!=c[n]}=={'macrorate.o','macro_stock_rank2.o'}
 assert om['identity']['donor_objects']==nm['identity']['donor_objects'] and om['identity']['ttutil_library']==nm['identity']['ttutil_library']
 assert om['executable_sha256']['kernel']==nm['executable_sha256']['kernel']
 for name in ['physical_origin_fields','native_codec','owner_flags','unmodified_original_pool_flags']:
  assert om['identity']['coupled_macro'][name]==nm['identity']['coupled_macro'][name]
 routes=[]
 for label in ['RESTORE44','RESTOREFD44','RESTOREFACE44','RESTOREACCEPT44']:
  d=b/(label+'_CONTEXT64TO65');q=json.loads((d/'RESULT.json').read_text());assert q['status'] in ['ATTACHED_CONTACT_CONTEXT_WINDOW_COMPLETE','LIVE_PERCHED_FD_CONTEXT_WINDOW_COMPLETE']
  assert q['elapsed_seconds']<20 and q['cap_seconds']==20 and len(q['rows'])==1
  row=q['rows'][0];assert row['committed'] and row['day']==65 and row['budget_step_retries']==0
  inventory=math.fsum([*row['stock_start_cm'],*(-x for x in row['stock_end_cm']),*row['external_flux_cm'][:7],*(-x for x in row['external_flux_cm'][7:])])
  assert inventory==row['independent_residual_cm'] and abs(inventory)<=1e-6 and abs(row['integrated_guard_residual_cm'])<=1e-6
  if common_row is None:common_row=row
  else:assert row==common_row
  with zipfile.ZipFile(d/'accepted-column-1-day-65.zip') as z:
   for name in ['macro.bin','result.end']:
    digest=sha(z.read(name))
    if name not in native:native[name]=digest
    else:assert native[name]==digest
  routes.append(dict(label=label,elapsed_seconds=q['elapsed_seconds'],cap_seconds=20,native_payloads_exact=True,day65_accepted=True,independent_inventory_cm=inventory))
 p=b/'RESTOREFD44_CONTEXT64TO65/original';fd={}
 for name in ['macro_live_jacobian_fd.txt','macro_full_residual_fd.txt']:
  vals=list(map(float,(p/name).read_text().split()));i=0;checks=[]
  while i<len(vals):
   h=vals[i:i+9];n=int(h[0]);i+=9;v=[vals[i+k*n:i+(k+1)*n] for k in range(7)];i+=7*n;e=h[3]
   errors=[max(abs(x-(y-z)/(2*ee)) for x,y,z in zip(v[2],v[u],v[w])) for ee,u,w in [(e,3,4),(e/2,5,6)]]
   assert max(errors)<=1e-8
   checks.append(dict(kind=int(h[1]),column=int(h[2]),time=h[4],epsilon=e,errors=errors))
  assert i==len(vals) and {1,2,3,5,6}.issubset({x['kind'] for x in checks});fd[name]=checks
 if common_fd is None:common_fd=fd
 else:assert common_fd==fd
 restoration=[]
 for label,expected in [('RESTOREFD44',15),('RESTOREFACE44',3)]:
  p=b/(label+'_CONTEXT64TO65/original');before=list(p.glob('replay_fd_*_before_*.bin'));assert len(before)==expected
  for f in before:assert f.read_bytes()==(p/f.name.replace('_before_','_after_')).read_bytes()
  restoration.append(dict(label=label,physical25_matrix_flux_pairs_exact=len(before)))
 p=b/'RESTOREFACE44_CONTEXT64TO65/original';lines=(p/'macro_full_fd_context.txt').read_text().splitlines();samples=[list(map(float,x.split())) for x in lines if len(x.split())==10];assert len(samples)==12
 face=[]
 for minus,plus in zip(samples[::2],samples[1::2]):
  assert minus[2]==-1 and plus[2]==1 and minus[1]==plus[1] and minus[6]==30 and plus[6]==31
  assert minus[7]==plus[7]==2 and minus[3]<0 and plus[3]<0 and minus[9]>0 and plus[9]>0
  e=minus[1];face.append(dict(epsilon=e,F_difference=plus[8]-minus[8],Qexc_difference=plus[9]-minus[9],F_secant=(plus[8]-minus[8])/(2*e),Qexc_secant=(plus[9]-minus[9])/(2*e),Qexc_minus=minus[9],Qexc_plus=plus[9]))
 # The same six scales previously showed a nonzero jump; current differences
 # instead contract in direct proportion to epsilon (actual state is different).
 for left,right in zip(face,face[1:]):
  assert abs(right['F_difference'])<abs(left['F_difference']) and abs(right['Qexc_difference'])<abs(left['Qexc_difference'])
 assert abs(face[-1]['F_difference'])<4e-6 and abs(face[-1]['Qexc_difference'])<2e-8
 if common_face is None:common_face=face
 else:assert common_face==face
 accepted=[];iteration_checks=0
 for line in (b/'RESTOREACCEPT44_CONTEXT64TO65/original/macro_fresh_accept44.txt').read_text().splitlines():
  a=line.split();iteration_checks+=1
  if a[7]=='F':
   assert float(a[3])<=float(a[4]) and abs(float(a[5]))<=float(a[6]) and int(a[8])==0 and float(a[9])==1
   assert a[10:13]==['F','F','F'];accepted.append(a)
 assert len(accepted)>0
 if common_accept is None:common_accept=accepted
 else:assert common_accept==accepted
 attempts=collections.defaultdict(set);max_iteration=0
 for line in (b/'RESTORE44_CONTEXT64TO65/original/jac37_trace.txt').read_text().splitlines():
  a=list(map(float,line.split()));attempts[a[0]].add(a[1]);max_iteration=max(max_iteration,int(a[2]))
 assert all(len(x)==1 for x in attempts.values()) and max_iteration==6
 reports.append(dict(opt=opt,routes=routes,FD=fd,probe_restoration=restoration,face_pairs=face,accepted_fresh_checks=len(accepted),all_iteration_checks=iteration_checks,max_accepted_F=max(float(a[3]) for a in accepted),local_criterion=float(accepted[0][4]),total_criterion=float(accepted[0][6]),max_head_iterations=max_iteration,observed_repeated_time_smaller_attempts=0,real_rejection_qualification=False))
out=dict(stage='BLOCK44_ORIGINAL64_TO65_ATTACHED_RESTORE_QUALIFIED',results=reports,native65_sha256=native,actual_day65_receipt=common_row,models_launched_by_assessor=0,
 scope='Minimal BLOCK43 selection and private derivative repair. Original exact V33day64context to accepted V44day65; owninitialprefix not qualified. O0 means eight rebuilt owners with checks; unmodified original provider pool retains O2flags.',
 qualified=['Exact two-source/two-object physical delta from V40','Unchanged original provider/kernel/criteria/clock/native schema','Accepted65 within20s each route, exactO0/O2 day inventory and endpoints','Selected actual fullF+macro two-scale FD including repairednode31','Node31 attached-mask face crossing no longer drops exchange tozero','Physical25/matrix/flux exact restoration after diagnostic trials','Same-state fresh acceptance checks with unreduced fluxes'],
 limitations=['No genuine timestep rejection occurred in this accepted context; diagnostic restoration is not true-rejection rollback proof','Published own65 checkpoint verified exact across8runs, but own65->66 resume not run','Paired face states are actual V44states, not a full V40state replay','No fixed current prefix, full481, independent scenario, canonical integration or scientific equivalence claim'])
(R/'BLOCK44_QUALIFICATION.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(day65_accepted=True,O0_O2_native_exact=True,inventory_cm=common_row['independent_residual_cm'],full_F_max_error=max(max(x['errors']) for x in common_fd['macro_full_residual_fd.txt']),fresh_accepted_checks=len(common_accept),max_iterations=6,real_rejection_not_observed=True)))
