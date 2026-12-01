"""Original-operator root maps versus explicitly changed graph shadow candidate."""
from pathlib import Path
import json,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'integration/macro-complete01';res=json.loads((R/'RESOURCE_PATHS.json').read_text());reports=[]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def states(path,width,arrays):
 a=np.fromstring(path.read_text(),sep=' ');i=0;out=[]
 while i<a.size:
  h=a[i:i+width];i+=width;n=int(h[0]);v=a[i:i+arrays*n].reshape(arrays,n);i+=arrays*n;out.append((h,v))
 assert i==a.size
 return out
for opt in ['O0','O2']:
 b=Path(res[opt]['path']);original=(b/'NATIVE45_OWN/original/jac37_trace.txt').read_bytes();maps={};route_reports=[]
 routes=['ROBUST50_ROOTMAP','ROBUST51_FREEMAP','ROBUST52R1_GRAPH_SHADOW','ROBUST52R2_GRAPH_SHADOW','ROBUST52R3_GRAPH_SHADOW','ROBUST53_GRAPH_FD']
 for label in routes:
  d=b/(label+'_OWN65TO66');q=json.loads((d/'RESULT.json').read_text());assert q['status']=='FAILED' and q['elapsed_seconds']<20 and not q['rows']
  assert not (d/'accepted-column-1-day-66.zip').exists()
  p=d/'original';assert (p/'jac37_trace.txt').read_bytes()==original
  tag='slice49' if label.startswith(('ROBUST50','ROBUST51')) else 'graph52'
  hashes={}
  for kind in ['physical','matrix','flux']:
   before=p/f'replay_{tag}_before_{kind}.bin';assert before.read_bytes()==(p/f'replay_{tag}_after_{kind}.bin').read_bytes();hashes[kind]=sha(before)
  route_reports.append(dict(label=label,seconds=q['elapsed_seconds'],original_trace_exact=True,physical25_matrix_flux_restore_sha256=hashes,original_day66_accepted=False))
 for num,label,expected in [(50,'ROBUST50_ROOTMAP',7),(51,'ROBUST51_FREEMAP',8)]:
  rows=states(b/(label+'_OWN65TO66/original')/f'robust_root_map{num}_states.txt',11,3);assert len(rows)==expected
  checks=[]
  for h,v in rows:
   assert h[5]<1e-6 and np.max(abs(np.delete(v[2],33)))<1e-6
   assert (h[6]<0)==(h[3]<0) and abs(h[6])>.034
   checks.append(dict(h34=float(h[3]),iterations=int(h[4]),other111_residual_max=float(h[5]),remaining_F34=float(h[6]),kind=int(h[9]),gwl=float(h[10]),H33=float(v[0,32]),H35=float(v[0,34])))
  maps[str(num)]=checks
 graph=[]
 p=b/'ROBUST53_GRAPH_FD_OWN65TO66/original'
 for h,v in states(p/'robust_graph53_states.txt',8,4):
  n=int(h[0]);eps,gamma,gmax,gsum,minus,plus,mass=map(float,h[1:]);assert 0<gamma<1 and gmax<1e-6 and abs(gsum)<1e-5 and v[0,33]==0
  assert minus>.5 and plus>.02 and np.max(abs(v[2]))>.5 and np.max(abs(v[3]))>.02
  assert abs(mass)<1e-10
  actual_G=(1-gamma)*v[2]+gamma*v[3];assert np.max(abs(actual_G-v[1]))<1e-14
  graph.append(dict(branch_epsilon=eps,gamma=gamma,mixed_residual_max=gmax,mixed_residual_sum=gsum,original_minus_residual_max=minus,original_plus_residual_max=plus,weighted_trial_ledger_residual_cm=mass))
 assert len(graph)==2 and abs(graph[0]['gamma']-graph[1]['gamma'])<1e-7
 fd=np.loadtxt(p/'robust_graph53_fd.txt');assert fd.shape==(224,5) and np.max(fd[:,3:])<1e-8
 assert {int(x) for x in fd[:,1]}==set(range(1,113))
 reports.append(dict(opt=opt,routes=route_reports,original_operator_root_maps=maps,graph_shadow=graph,reduced_interior_graph_Jacobian_max_two_scale_error=float(np.max(fd[:,3:])),graph_solutions_are_original_operator_roots=False))
assert reports[0]['original_operator_root_maps']==reports[1]['original_operator_root_maps']
for x,y in zip(reports[0]['graph_shadow'],reports[1]['graph_shadow']):
 for field in x:assert abs(x[field]-y[field])<1e-12,(field,x[field],y[field])
out=dict(stage='ROBUSTNESS02_BOUNDED_ORIGINAL_ROOT_SEARCH_AND_GRAPH_FEASIBILITY',results=reports,models_launched_by_assessor=0,
 finding='No zero on the eight solved FREE_SIGN conditional-root samples h34=-2,-1,-.25,-1e-9,1e-9,.25,1,2. Other111 equations are solved below original criterion, including other sign changes. This expands the tested region, not a proof of global nonexistence.',
 graph_definition='At COMMON other111 heads and h34=0, G=(1-gamma)Fminus+gammaFplus. The limits are approximated at +/-epsilon with identical stored physical/history input, epsilon1e-7and1e-9. All unknowns, including gamma, are solved together; independently solved branch states are NOT mixed.',
 graph_result='A reduced interior solution is found in four shadowNewton iterations, gamma~.96028596 and maxG~9.6e-12. Its original branch residuals remain~.508 and~.021, so it is NOT a valid original-operator state. Full112column interiorG derivative checks pass at two scales and both branch epsilon values.',
 balance_limit='The weighted trial ledger combines primitive matrix storage, projected macro stocks and surface/drainage budgets. Vertical boundary/divergence remainder is reconstructed from each branchF in this prototype; this is an algebraic exchange/ledger identity, NOT independent accepted-day mass qualification. No physical state is committed.',
 theory='An interior solution h34=0,0<gamma<1 satisfies gamma-P_[0,1](gamma+rho*h34)=0 for positive numerical scalingrho. This permits an active-set/complementarity formulation after a scientific graph-closure contract is chosen. It does not justify replacing the original single-valued physical operator.',
 decision='Keep V44 production and all original guards unchanged. The graph completion is a numerically feasible distinct discretization candidate, not an installed solver/physics correction. Need physical interpretation, a single conservative state/history commit law, native/restart contract, independent mass guard and representative-case qualification before model-day acceptance.',
 negatives=['Initialgraph52 compile rejected a local loop variable shadowing conductivity k; no model launched','Graph52r1/r2 pilot did not obtain a complete candidate because the RATE task2 scratch was queried before original jacobian_F prepared it; no mathematical failure/success inferred. r2records the cache refusal. r3uses original preparation order and succeeds.','Historical rendered source/build hashes are retained; current renderer must not silently regenerate old identities'],
 not_claimed=['Original day66 acceptance','Global uniqueness/nonexistence','A general semismooth solver or full augmented-boundary derivative qualification','Scientific equivalence or physical interpretation of gamma','Gamma state/history integration or native serialization','Fully dry-domain independent application or broad period robustness'],
 reference=dict(url='https://epubs.siam.org/doi/10.1137/S1052623401383558',role='Primary numerical reference for active-set/semismooth correspondence; does not supply SWAP-specific physical authority for graph completion.'))
(R/'ROBUSTNESS02_GRAPH_FEASIBILITY.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(original_roots_found=0,free_sign_slices=8,gamma=reports[0]['graph_shadow'][-1]['gamma'],graph_residual=reports[0]['graph_shadow'][-1]['mixed_residual_max'],graph_FD_error=reports[0]['reduced_interior_graph_Jacobian_max_two_scale_error'],original_day66_accepted=False)))
