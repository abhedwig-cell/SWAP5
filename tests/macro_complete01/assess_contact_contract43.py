"""Source/authority and existing O0/O2 witness comparison; launch no model.

Distinguishes the original independent-perched exclusion from V39's extension
to an attached saturated block. No new rate, Jacobian or tolerance is installed.
"""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'integration/macro-complete01'
resources=json.loads((R/'RESOURCE_PATHS.json').read_text());reports=[]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sources={}
for opt in ['O0','O2']:
 b=Path(resources[opt]['path']);original=Path(resources['O2']['path'])/'original-worker-reference/build/swap-selected/macrorate.f90'
 candidate=b/'worker-coupled-full-matrix-v40/macrorate.f90'
 texts={'original':original.read_text(),'candidate':candidate.read_text()}
 assert texts['original'].count('if (ic > ICpBtPerZon .OR. ic < ICpTpPerZon) then')==2
 assert texts['candidate'].count('if (ic > flow_bottom .OR. ic < flow_top) then')==2
 assert 'if (HMa < 0.d0)' in texts['original'] and 'DelH = 0.d0 ! Only saturated exchange if head matrix > 0' in texts['original']
 sources[opt]={}
 for name,p in [('original',original),('candidate',candidate)]:
  anchors=['if (HMa < 0.d0)', 'if (ic > '+('ICpBtPerZon' if name=='original' else 'flow_bottom')]
  lines=p.read_text().splitlines()
  sources[opt][name]=dict(sha256=sha(p),path=str(p),relevant_lines=[dict(line=i+1,text=line.strip()) for i,line in enumerate(lines) if any(a in line for a in anchors)])
 a=list(map(float,(b/'ITERATION41_CONTEXT64TO65/original/macro_contact_newton.txt').read_text().split()));i=0;groups={30:[],31:[]}
 while i<len(a):
  h=a[i:i+24];n,d=map(int,h[:2]);size=5*n+24*d+4*n*d;v=a[i+24:i+24+size];i+=24+size
  assert h[13]==999 and int(h[15])==37 and int(h[16])==-1 and int(h[20])==2
  assert v[30]<0 and int(h[17])==22
  q=v[5*n+24*d:];sat=q[2*n*d+30*d:2*n*d+31*d];uns=q[3*n*d+30*d:3*n*d+31*d]
  assert all(x==0 for x in sat)
  # Literal original condition is true: cell31 > original bottom=-1.
  assert 31>int(h[16])
  bottom=int(h[18]);assert bottom in groups
  if bottom==31:assert all(x==0 for x in uns)
  else:assert sum(uns)>0
  groups[bottom].append(dict(head31=v[30],uns=sum(uns),sat=sum(sat),native_perched_predicate_allows=True,current_effective_predicate_allows=31>bottom))
 assert i==len(a) and sum(map(len,groups.values()))==141
 summaries={str(k):dict(trials=len(rows),head31_range=[min(x['head31'] for x in rows),max(x['head31'] for x in rows)],Quns31_range=[min(x['uns'] for x in rows),max(x['uns'] for x in rows)],Qsat31_max=0,native_perched_mask_would_allow_all=True,current_effective_mask_allows=k==30) for k,rows in groups.items()}
 reports.append(dict(opt=opt,time=35859.848,dt=1e-5,physical_perched_top=37,physical_perched_bottom=-1,physical_PeGWL=999,effective_kind=2,effective_top=22,groups=summaries,trace_sha256=sha(b/'ITERATION41_CONTEXT64TO65/original/macro_contact_newton.txt')))
assert {k:v for k,v in reports[0].items() if k!='opt'}=={k:v for k,v in reports[1].items() if k!='opt'}
pdf=Path('C:/Users/Veldh012/swap431-contract06-work/sources/manual_0.pdf');assert sha(pdf)=='1cf1c350870fc7f7923dc17878fefa0dd2dc58b40fffb34b8d255d5a7fd2a82e'
record=dict(stage='BLOCK43_ATTACHED_MASK_OVEREXTENSION_CONTRACT',models_launched=0,physics_or_solver_changes=0,
 authority=dict(primary_pdf=dict(path=str(pdf),sha256=sha(pdf),printed_pages=[99,100,101,102,106,107],physical_pages=[101,102,103,104,108,109],equations=['6.24','6.29-6.35','6.54-6.59','6.62-6.63'],visual_pages_checked=[101,102,103,108,109]),
 original_continuous_contract='Unsaturated lateral infiltration is max(sorption,Darcy) over stored-macropore-water contact with unsaturated matrix. Saturated exchange uses its own saturated contact and Darcy/seepage law. Independent perched recognition retains the original critical integrated air deficit0.1cm.',
 original_discrete_contract='ABSORPTION explicitly excludes the independent perched containing-cell interval and the main groundwater interval. SATFLOW separately forces exchange to zero for a negative matrix-centre head. The original partially saturated perched-cell exclusion is a documented source approximation; its author intent is not disproven here.',
 current_manual_corroboration=dict(url='https://tmp.swap.alterra.nl/manual/06_macropore_flow.html',sections=['6.3.2','6.3.3','6.5.2'],status='SECONDARY_TO_PINNED2017_CONTRACT_NOT_A_RETROACTIVE_PHYSICS_CHANGE',finding='Current numerical notes explicitly discuss wet/dry wall fractions for partial cells. Its changed concepts/defaults are not imported into the original route.')),
 sources=sources,existing_actual_O0_O2=reports,
 finding='The refusing node31 is in an attached effectivekind2 block, with NO physical independent perched zone. V39 replaced both original ABSORPTION masks by the effective SATFLOW coverage interval. Thus it extended an independent-perched exclusion to negative-centred attached cells. On82 of141 actualdtmintrials this suppresses ordinary unsaturated exchange while native SATFLOW still returns zero there. On59 trials the cell lies just outside that effective interval and unsaturated exchange is positive. Bothopts are exact.',
 supersedes='BLOCK42 raw jump/restoration evidence remains valid. Its attribution to an unavoidable original scientific discretization boundary was too broad for THISkind2state. The original explicit rule does not justify V39 extending that mask to this state.',
 minimum_contract=dict(scope='Only generated attached-contact evaluation, flow_kind2. Preserve actual independent perchedkind1 original whole-cell exclusion.',
 rate='Keep effective attached bounds for SATFLOW. Within an attached effective interval, do not suppress the original ordinary ABSORPTION law at h<0 merely because the interval includes that cell. Keep h>=0 cells in the saturated branch. Outside that interval retain the existing original masks/main-contact handling.',
 exclusivity='At h<0 the original SATFLOW guard already makes saturated exchange zero, so retaining ordinary ABSORPTION introduces no saturated/unsaturated double count. No arbitrary smoothing or new bottom-wall parameter is needed for this migration-scope repair.',
 derivative='Use the same selector in the rate, original local derivative and private contact helper, including ordinary raw-potential derivatives and every outgoing stock normalization. Remove only the kind2/negative-centre false exclusion. Native local terms must be subtracted exactly once. With no new overlap multiplier, do not invent a lower-face geometry gradient.',
 state='Retain current sorption event/reference/clock laws, theoretical history,25-field rollback and S5MAC006 wire. Diagnostic and true rejected-trial restore must remain exact.',
 unchanged=['Original independent perched recognition and0.1cm separation','SATFLOW scalar laws, deadbands and coefficients','Original sorption/Darcy maximum and constitutive parameters','Main-contact contract and fresh coupled acceptance criteria','Stock budgets, flux reduction refusal and mass guard','Iteration/backtracking and20secondroute limits'],
 not_authorized_by_this_finding=['Blanket removal of genuine perched partial-cell exclusion','New partial-wall weighting across all regions','Changing h=0 regime or original spatial interpolation','Assuming restored node31 contribution proves convergence or water balance']),
 next_qualification='A minimal implementation may be tested at the exact originalday64checkpoint with O0/O2 and20sroutecaps: paired node31 face test plus smooth fullresidual FD, same-state convergence, independent inventory, real rollback/directsmallretry and ownnative only if a step/day is actually accepted. No day66/fullperiod campaign before accepted65.',
 verdict='DEMONSTRATED_MIGRATION_MASK_SCOPE_DEFECT_MINIMAL_REPAIR_CONTRACT_AVAILABLE_NOT_IMPLEMENTED',day65_accepted=False)
(R/'BLOCK43_CONTACT_CONTRACT.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(dict(verdict=record['verdict'],O0_O2_exact=True,trials=141,erroneously_suppressed_kind2_trials=82,models_launched=0)))
