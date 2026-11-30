"""Initial structural research assessment. Run with bundled numpy; no models."""
from pathlib import Path
import json,hashlib,math,zipfile
import numpy as np
from read_dossier46 import read
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'integration/macro-complete01';res=json.loads((R/'RESOURCE_PATHS.json').read_text());reports=[]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for opt in ['O0','O2']:
 b=Path(res[opt]['path']);records=read(b/'ROBUST46_DOSSIER_OWN65TO66/original/robustness_dossier46.bin')
 assert len(records)==732 and sum('J' in x for x in records)==210
 assert all(x['header'][21]==1 for x in records)
 original=(b/'NATIVE45_OWN/original/jac37_trace.txt').read_bytes()
 for label in ['ROBUST46_DOSSIER','ROBUST47_FULLFD']:
  p=b/(label+'_OWN65TO66');q=json.loads((p/'RESULT.json').read_text());assert q['status']=='FAILED' and not q['rows'] and q['elapsed_seconds']<20
  assert (p/'original/jac37_trace.txt').read_bytes()==original
 extended=read(b/'ROBUST46R1_DOSSIER_OWN65TO66/original/robustness_dossier46r1.bin',extended=True)
 assert len(extended)==len(records)
 for x,y in zip(records,extended):
  for name in ['header','H','theta','F','direction','storage','other','vertical','Qexc','cm']:
   assert np.array_equal(x[name],y[name])
  assert np.max(abs(y['other']-(y['sink']-y['source']+y['root'])))<1e-15
  assert np.max(abs(y['storage']-(y['theta']-y['theta_previous'])*y['matrix_fraction']*y['dz']/y['header'][4]))<1e-14
 linear=[];trials=[];last=None;decomp_error=0;exchange_error=0;mass_error=0
 for x in records:
  h=x['header'];dt=float(h[4]);n=len(x['H']);d=x['cm'].shape[1]
  decomp_error=max(decomp_error,float(np.max(abs(x['F']-(x['storage']+x['other']+x['vertical']-x['Qexc'])))))
  exchange=x['Qsat'].sum(0)+x['Quns'].sum(0)-x['Qint'].sum(0)-x['Qmain'].sum(0)
  exchange_error=max(exchange_error,float(np.max(abs(exchange-x['Qexc']))))
  cm=x['cm'];projected=cm[0]+cm[7]*cm[4]-cm[15]*cm[5]
  macro_external=np.sum(cm[7]*(cm[8]+cm[9])-cm[15]*cm[14])
  independent=(np.sum(x['storage']+x['other']+x['vertical'])*dt+np.sum(projected-cm[0])-macro_external)
  mass_error=max(mass_error,float(abs(independent-dt*np.sum(x['F']))))
  if 'J' in x:
   sv=np.linalg.svd(x['J'],compute_uv=False)
   rs=np.max(abs(x['J']),axis=1);scaled=x['J']/rs[:,None];cs=np.max(abs(scaled),axis=0);scaled/=cs[None,:]
   ss=np.linalg.svd(scaled,compute_uv=False)
   r,c=np.nonzero(abs(x['J'])>1e-15)
   z=dict(dt=dt,iteration=int(h[5]),merit=float(h[9]),Fmax=float(h[10]),main_cell=int(h[12]),kind=int(h[15]),gwl=float(h[17]),h34=float(x['H'][33]),affine_root_h34=float((x['H']-x['direction'])[33]),sigma_min=float(sv[-1]),condition_2=float(sv[0]/sv[-1]),equilibrated_condition_2=float(ss[0]/ss[-1]),nonzeros=len(r),density=len(r)/(n*n),bandwidth=int(np.max(abs(r-c))),linear_solve_residual=float(np.max(abs(x['J']@x['direction']-x['F']))))
   linear.append(z);last=x
  else:
   changes=int(np.count_nonzero((last['H']>=0)!=(x['H']>=0)))
   pred=float(.5*np.dot(x['predicted_F'],x['predicted_F']))
   trials.append(dict(dt=dt,iteration=int(h[5]),trial=int(h[6]),step=float(h[7]),old_merit=float(h[8]),actual_merit=float(h[9]),predicted_merit=pred,worst_node=int(np.argmax(abs(x['F'])))+1,sign_changes=changes,main_cell=int(h[12]),kind=int(h[15]),gwl=float(h[17])))
 assert decomp_error<1e-12 and exchange_error<1e-12 and mass_error<1e-12
 assert max(x['linear_solve_residual'] for x in linear)<1e-11
 p=b/'ROBUST47_FULLFD_OWN65TO66/original';fd={}
 for name in ['macro_live_jacobian_fd.txt','macro_full_residual_fd.txt']:
  a=np.fromstring((p/name).read_text(),sep=' ');i=0;checks=[]
  while i<a.size:
   h=a[i:i+9];i+=9;n=int(h[0]);v=a[i:i+7*n].reshape(7,n);i+=7*n;e=h[3]
   errors=[float(np.max(abs(v[2]-(v[u]-v[w])/(2*ee)))) for ee,u,w in [(e,3,4),(e/2,5,6)]]
   checks.append(dict(anchor=int(h[1]),column=int(h[2]),errors=errors))
  assert len(checks)==336 and max(max(x['errors']) for x in checks)<1e-8;fd[name]=checks
 restored=[]
 for before in p.glob('replay_fd_*_before_*.bin'):
  assert before.read_bytes()==(p/before.name.replace('_before_','_after_')).read_bytes();restored.append(before.name)
 assert len(restored)==9
 a=np.fromstring((p/'robust_jump47.txt').read_text(),sep=' ');i=0;jumps=[];samples=[]
 while i<a.size:
  h=a[i:i+11];i+=11;n,d=map(int,h[:2]);v=a[i:i+4*n+24*d];i+=4*n+24*d;samples.append((h,v))
 for (hm,vm),(hp,vp) in zip(samples[::2],samples[1::2]):
  n,d=map(int,hm[:2]);delta=vp[2*n:3*n]-vm[2*n:3*n];cm=vm[4*n:].reshape((24,d),order='F');cp=vp[4*n:].reshape((24,d),order='F')
  jumps.append(dict(epsilon=float(hm[5]),max_F_jump=float(np.max(abs(delta))),worst_node=int(np.argmax(abs(delta)))+1,F35_negative=float(vm[2*n+34]),F35_positive=float(vp[2*n+34]),Qexc35_negative=float(vm[3*n+34]),Qexc35_positive=float(vp[3*n+34]),minimum_storage_negative=cm[1].tolist(),minimum_storage_positive=cp[1].tolist(),outfactor_negative=cm[15].tolist(),outfactor_positive=cp[15].tolist(),main_cells=[int(hm[7]),int(hp[7])]))
 assert jumps[-1]['epsilon']==1e-9 and jumps[-1]['max_F_jump']>.52
 # Full actual matrix, factors and coefficients are held fixed across strategy choices.
 methods=[];payloads={}
 for mode in ['NATIVE','STRICT_DESCENT']:
  for day in [2,42,65,66]:
   label=f'ROBUST48_{mode}_DAY{day}';route=b/label
   if not route.exists():continue # literal V44 day65 is the native baseline.
   q=json.loads((route/'RESULT.json').read_text());assert q['elapsed_seconds']<20
   if day==66:assert q['status']=='FAILED' and not q['rows']
   else:
    assert q['rows'] and all(x['committed'] and abs(x['independent_residual_cm'])<1e-6 for x in q['rows'])
    with zipfile.ZipFile(route/f'accepted-column-1-day-{day}.zip') as z:payloads[label]={n:hashlib.sha256(z.read(n)).hexdigest() for n in ['macro.bin','result.end']}
   trace=[list(map(float,s.split())) for s in (route/'original/jac37_trace.txt').read_text().splitlines()]
   methods.append(dict(mode=mode,day=day,status=q['status'],seconds=q['elapsed_seconds'],accepted=day!=66,linearizations=len(trace),max_iteration=max(int(x[2]) for x in trace),last_time=trace[-1][0],day_inventory=[x['independent_residual_cm'] for x in q['rows']]))
 native66=b/'ROBUST48_NATIVE_DAY66/original/jac37_trace.txt';assert native66.read_bytes()==original
 for day in [2,42]:assert payloads[f'ROBUST48_NATIVE_DAY{day}']==payloads[f'ROBUST48_STRICT_DESCENT_DAY{day}']
 reports.append(dict(opt=opt,dossier_sha256=sha(b/'ROBUST46_DOSSIER_OWN65TO66/original/robustness_dossier46.bin'),linear_states=linear,trials=trials,all_local_linearizations_invertible=True,max_decomposition_error=decomp_error,max_exchange_cancellation_error=exchange_error,max_independent_trial_mass_identity_error=mass_error,mass_limit='Trial coupled balance equals dt*sum(F); not an accepted day66 inventory or a mass pass.',full_FD=fd,physical25_matrix_flux_restore_pairs=restored,jumps=jumps,strategy_runs=methods,native_payloads=payloads))
cross={}
for x,y in zip(*[read(Path(res[o]['path'])/'ROBUST46_DOSSIER_OWN65TO66/original/robustness_dossier46.bin') for o in ['O0','O2']]):
 for field in x:
  error=float(np.max(abs(x[field]-y[field])))
  cross[field]=max(cross.get(field,0),error)
  if field in ['J','predicted_F']:assert error<1e-14
  else:assert error==0,(field,error)
for field in ['jumps','native_payloads']:assert reports[0][field]==reports[1][field],field
out=dict(assignment='SWAP5-MACRO-ROBUSTNESS02',stage='STRUCTURAL_FIRST_PHASE_D1_D2_D3',results=reports,O0_O2_dossier_max_difference=cross,models_launched_by_assessor=0,
 hypotheses=dict(A='No missing smooth derivative established: all112columns agree at three actual states. This does not prove every possible regime tangent.',B='Confirmed finite operator jump at h34=0; changes main contact23->34, available water and lower-stock projectors across four IC domains. Positive and negative affine Newton models point across their own regime boundary.',C='No singularity in the210 actual matrices; raw and equilibrated spectral diagnostics retained. Raw condition numbers depend on physical coordinates.',D='The existing line search does take some non-descent last trials. Removing that behavior is tested, but does not solve66. Global existence remains unproven.',E='No root of the observed affine local models is consistent with its own sign regime near the frontier. No claim that the full nonlinear discrete system has no distant root.'),
 strategies=dict(A=dict(method='Existing V44Newton',tested=True,result='Cycles across finite contact/stock jump; day66refuses, accepted65 retained.'),B=dict(method='Semismooth/active-set Newton',solver_implemented=False,result='Generalized active derivatives already operate inside each regime and pass completeFD. Standard semismooth Newton requires a locally Lipschitz residual; the measured finite jump violates that prerequisite here. Not selected as a claimed cure. Branch-consistency test is actual data, not a new semismooth solver qualification.'),C=dict(method='Explicit STRICT_DESCENT within original trial/iteration budgets',tested=True,result='Days1/2,42 and65 acceptedO0/O2;1/2and42payloadexact toNATIVE. Day65 differs slightly but masspasses. Day66 stillrefuses atsamefrontier. Not promoted todefault.')),
 decision='Keep production V44 unchanged. No local Jacobian patch or general solver replacement is supported by these experiments. The next development must separate the discrete main-contact/minimum-inventory law from numerical globalization, and resolve whether a valid original-operator root exists beyond the sampled local regimes before changing physics.',
 next='Formulate an independent scientific contract for strict-main-GWL versus attached-contact minimum storage. Original source uses zero air threshold for main GWL but critical0.1cm for independent perched recognition; V44attached contact is explicit. A continuous connected-inventory law, event complementarity or graph completion would be a distinct discrete-physics change, not a solver-only repair. No such change is installed.',
 envelope='No accepted66. Current solver/physics accepted65 from frozen64. Comparison positive controls1/2,42,65 and negative66; existing active rollback/nativefailureproof45 remains. Fully dry-domain independent configuration not yet qualified; no full481/cold start/scientific/canonical admission.',
 references=[dict(url='https://pubsonline.informs.org/doi/abs/10.1287/moor.18.1.227',role='Primary nonsmooth equation convergence analysis: locally Lipschitz functions; not a theorem for a discontinuous residual.'),dict(url='https://petsc.org/release/manual/snes/',role='Primary solver documentation separates line-search and trust-region globalization; changing globalisation does not establish existence of a zero.')])
(R/'ROBUSTNESS02_FIRST_PHASE.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(full_FD_max=max(max(x['errors']) for x in reports[0]['full_FD']['macro_full_residual_fd.txt']),jump_limit=jumps[-1]['max_F_jump'],condition_range=[min(x['condition_2'] for x in reports[0]['linear_states']),max(x['condition_2'] for x in reports[0]['linear_states'])],O0_O2_physical_exact=True,reconstructed_J_roundoff=cross['J'],new_default_solver_selected=False,accepted66=False)))
