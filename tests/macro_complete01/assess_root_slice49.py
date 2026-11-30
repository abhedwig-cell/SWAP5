"""Bounded nonlinear local branch-feasibility assessment; never global nonexistence."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'integration/macro-complete01';res=json.loads((R/'RESOURCE_PATHS.json').read_text());reports=[]
for opt in ['O0','O2']:
 b=Path(res[opt]['path']);d=b/'ROBUST49R1_SLICE_OWN65TO66';p=d/'original';q=json.loads((d/'RESULT.json').read_text());assert q['status']=='FAILED' and not q['rows'] and q['elapsed_seconds']<20
 assert (p/'jac37_trace.txt').read_bytes()==(b/'NATIVE45_OWN/original/jac37_trace.txt').read_bytes()
 rows=[list(map(float,x.split())) for x in (p/'robust_root_slice49.txt').read_text().splitlines()];outcomes=[]
 for side in [-1,1]:
  checks=[r for r in rows if int(r[0])==side and int(r[2])==0];last=checks[-1]
  assert last[3]<1e-6 and last[5]==side*1e-9 and int(last[1])<=8
  assert (last[4]<-.59 if side==-1 else last[4]>.034)
  outcomes.append(dict(side=side,fixed_h34=last[5],shadow_Newton_iterations=int(last[1]),other111_residual_max=last[3],remaining_F34=last[4],main_gwl=last[9],flow_kind=int(last[8]),instantaneous_mass_residual_from_F34_only_cm=last[4]*.002))
 restoration={}
 for kind in ['physical','matrix','flux']:
  before=(p/f'replay_slice49_before_{kind}.bin').read_bytes();assert before==(p/f'replay_slice49_after_{kind}.bin').read_bytes();restoration[kind]=hashlib.sha256(before).hexdigest()
 reports.append(dict(opt=opt,seconds=q['elapsed_seconds'],outcomes=outcomes,physical25_matrix_flux_restore_sha256=restoration,original_failure_trace_exact=True))
assert reports[0]['physical25_matrix_flux_restore_sha256']==reports[1]['physical25_matrix_flux_restore_sha256']
out=dict(stage='STRUCTURAL_D4_NONLINEAR_BRANCH_FEASIBILITY',results=reports,models_launched_by_assessor=0,scope='Justified follow-up after D1/D2 established a finite jump: actual original operator, other111 equations solved locally, h34 fixed each side; all other head signs retained. No continuation solver or physical correction is installed.',finding='The reduced nonlinear equation has separated one-sided values near the contact frontier while the other111 equations satisfy the original local criterion. This supports local branch incompatibility and explains cycling; it is stronger than affine-root extrapolation but not a proof excluding distant roots or other active structures.',negative_build='Initial shadow harness used macp for conductivity while donor k has macp+1. Compiler rejected bothopts before model launch. Corrected r1 has exact restoration and unchanged original trace; failed generated source/compiler logs retained.')
(R/'ROBUSTNESS02_ROOT_FEASIBILITY.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
