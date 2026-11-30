"""Read existing actual Newton and fixed-state operator witnesses; launch no model."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'integration/macro-complete01'
res=json.loads((R/'RESOURCE_PATHS.json').read_text());reports=[]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for opt in ['O0','O2']:
 b=Path(res[opt]['path']);obs=b/'ITERATION41_CONTEXT64TO65/original'
 vals=list(map(float,(obs/'macro_contact_newton.txt').read_text().split()));i=0;trials=[]
 while i<len(vals):
  h=vals[i:i+24];n,d=map(int,h[:2]);size=5*n+24*d+4*n*d
  v=vals[i+24:i+24+size];i+=24+size
  trials.append(dict(iteration=int(h[4]),trial=int(h[5]),factor=h[6],old_merit=h[7],new_merit=h[8],Fmax=h[10],worst_node=int(h[11]),head31=v[30],F31=v[2*n+30],flow_bottom=int(h[18])))
 assert i==len(vals) and len(trials)==141
 assert {x['flow_bottom'] for x in trials}=={30,31} and {x['worst_node'] for x in trials}=={31}
 p=b/'FACE42R2_CONTEXT64TO65/original';lines=(p/'macro_full_fd_context.txt').read_text().splitlines()
 samples=[list(map(float,line.split())) for line in lines if len(line.split())==10]
 assert len(samples)==12
 pairs=[]
 for minus,plus in zip(samples[::2],samples[1::2]):
  assert minus[2]==-1 and plus[2]==1 and minus[1]==plus[1]
  assert minus[6]==30 and plus[6]==31 and minus[7]==plus[7]==2
  assert minus[9]>0 and plus[9]==0 and minus[8]<0<plus[8]
  pairs.append(dict(epsilon=minus[1],minus_head=minus[3],plus_head=plus[3],minus_F31=minus[8],plus_F31=plus[8],F_jump=plus[8]-minus[8],minus_Qexc31=minus[9],plus_Qexc31=plus[9]))
 assert pairs[-1]['F_jump']>.0069
 restored=[]
 for before in p.glob('replay_fd_*_before_*.bin'):
  after=p/before.name.replace('_before_','_after_')
  assert before.read_bytes()==after.read_bytes();restored.append(dict(file=before.name,sha256=sha(before)))
 assert len(restored)==3
 for label in ['ITERATION41','FACE42R2']:
  q=json.loads((b/(label+'_CONTEXT64TO65')/'RESULT.json').read_text())
  assert q['status']=='FAILED' and not q['rows'] and q['elapsed_seconds']<20
 original=Path(res['O2']['path'])/'original-worker-reference/build/swap-selected/macrorate.f90'
 assert 'No sorption considered in partly saturated matrix cp of perched water table' in original.read_text()
 reports.append(dict(opt=opt,newton_trials=trials,fixed_state_face_pairs=pairs,physical25_matrix_flux_restore=restored,day65_accepted=False,original_macrorate_sha256=sha(original)))
assert reports[0]['newton_trials']==reports[1]['newton_trials']
assert reports[0]['fixed_state_face_pairs']==reports[1]['fixed_state_face_pairs']
out=dict(stage='BLOCK42_CONTACT_FACE_PHYSICAL_DISCRETIZATION_BOUNDARY',models_launched=0,results=reports,
 finding='The actual residual has a nonvanishing jump when the interpolated bottom interface crosses the cell30/31 face. Whole-cell perched ABSORPTION exclusion switches cell31 off although its centre remains negative. This exclusion is explicit in the original source, retained by V39 attached-contact evaluation.',
 limits='A fixed-state one-column sign gap is not proof that the complete multidimensional discrete system has no root. Selected smooth Jacobian columns qualify; no global Jacobian, accepted day65, mass/native65 or full period qualification is claimed.',
 diagnostic_negative_control='Initial FACE42 restored residual/matrix/flux but left one SorpDmCp trial entry changed (index domain5/cell31). FACE42R1 failed unique-source-anchor generation before compilation/models. FACE42R2 snapshots that diagnostic sorption field before each perturbation and restores it afterwards; all25 physical fields now independently byte-checked. These are harness changes only.',
 boundary='Continuous partial-wall sorption or a different mask would change the explicitly documented original discretization. The existing evidence establishes the jump and its cause, not that this original choice is an unintended defect. No automatic physics change is admitted.',
 next_contract='Decide from original scientific authority whether partial saturated cells must exclude all sorption or only saturated wall overlap. If whole-cell exclusion is retained, a source-equivalent discontinuous-system solution must satisfy all unchanged final criteria; extra iterations or smoothing are not accepted evidence.')
(R/'BLOCK42_CONTACT_BOUNDARY.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(O0_O2_exact=True,newton_trials=141,smallest_epsilon=pairs[-1]['epsilon'],residual_jump=pairs[-1]['F_jump'],restore_exact=True,day65_accepted=False)))
