"""Verify bounded research claims, canonical-source preservation and negative limits."""
import hashlib,json,subprocess,sys,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];O=R/'integration/nomacro-modularity01';W=R.parent/'modularity-execution'
PIN='33000391f7a654756ba63d07b06fd9730536bb08'
def git(*a):return subprocess.check_output(['git',*a],cwd=R)
def load(n):return json.loads((O/n).read_text(encoding='utf8'))
assert not git('diff','--name-only',PIN,'--','app','src','reference','tools/solute'), 'production delta'
q=load('COMPOSITION_RESULTS.json');assert len(q)==6
for name,value in q.items():
 assert value['status']=='BOUNDED_COMPOSITION_AND_NEGATIVE_CONTROLS_PASS',name
 assert not value['production_code_modified']
 assert value['transaction_negative']['refused'] and value['transaction_negative']['accepted_owner_unchanged']
 assert value['corrupt_native_refusal']
 assert all(v['complete_native_exact'] and v['all_physical_receipts_exact'] for v in value['cold'])
rows=lambda p:[json.loads(v) for v in p.read_text().splitlines()]
cross=[]
for stem in ('tillage','crop-full'):
 a=rows(W/(stem+'-O0')/'full/daily.jsonl');b=rows(W/(stem+'-O2')/'full/daily.jsonl');assert len(a)==len(b)
 for x,y in zip(a,b,strict=True):
  assert set(x)==set(y)
  # Native-state envelope binds build identity separately. All non-envelope fields checked.
  for k in set(x)-{'active_tillage_state'}:assert x[k]==y[k],(stem,x['day'],k)
 cross.append(dict(proof=stem,rows=len(a),all_non_native_envelope_receipt_fields_exact=True,all_fields_except_only_active_tillage_state_checked=True))
matrix=load('COMPOSITION_RISK_MATRIX.json');assert len(matrix['pairs'])==78
assert len({tuple(sorted((v['module_a'],v['module_b']))) for v in matrix['pairs']})==78
prs=load('PR_RECONCILIATION.json');assert len(prs['first_parent_records'])==28 and prs['missing_PR_numbers']==[1825]
for key in ('A_ACTUAL_MODULE_MAP','B_COMPOSITION_RISK_MATRIX','C_ADMISSION_GUARD_REVIEW','D_QUALIFICATION_REUSE_POLICY','E_TWO_EXECUTABLE_COMPOSITION_PROOFS','F_ARCHITECTURE_IMPROVEMENTS','G_RELEASE_IMPLICATIONS'):
 assert (O/(key+'.md')).stat().st_size>1000
assert load('SELECTOR_CONTROLS.json')['status']=='PASS'
obs=load('INDEPENDENT_OBSERVATIONS.json')
for opt in ('O0','O2'):
 assert obs[opt]['tillage']['native_node_checks']==3955
 assert obs[opt]['crop']['active_uptake_days']==623
 assert obs[opt]['crop']['maximum_actual_root_mass']>0
 assert obs[opt]['crop']['heat_PDE_energy_equivalence_independently_qualified'] is False
limits=load('NEGATIVE_RESULTS_AND_LIMITS.json')
assert limits['water_prefix']['every_prefix_under_1e_minus10_proven'] is False
assert float(q['crop-full-O0']['continuous']['water']['prefix_max_cm'])>1e-10
assert float(q['crop-full-O0']['continuous']['water']['Decimal80_daily_max_cm'])<=1e-10
events=load('EVENT_RESTART_RESULTS.json')
assert events['status']=='NEXT_MECHANICAL_EVENTS_CROSSED_EXACT_FULL_NATIVE_COLD_PASS'
assert len(events['profiles'])==4 and {v['mechanical_event_day'] for v in events['profiles']}=={5,15}
assert all(v['complete_native_exact'] and v['all_scientific_receipt_fields_exact'] and v['new_compiler_executions']==0 for v in events['profiles'])
for filename,manifest in [('RAW_EVIDENCE.zip','RAW_EVIDENCE.json'),('EVENT_RESTART_RAW.zip','EVENT_RESTART_RAW.json')]:
 info=load(manifest);p=O/filename
 assert p.stat().st_size==info['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==info['sha256']
 with zipfile.ZipFile(p) as z:
  assert set(z.namelist())=={v['path'] for v in info['members']}
  for item in info['members']:
   raw=z.read(item['path']);assert len(raw)==item['bytes'] and hashlib.sha256(raw).hexdigest()==item['sha256']
assert hashlib.sha256((O/'ci/1849-modular-feedback.log').read_bytes()).hexdigest()==load('CI_COSTS.json')['raw_log_sha256']
result=dict(status='RESEARCH_CLAIMS_AND_PRESERVATION_VERIFIED',pin=PIN,production_surface_diff=[],cross_optimization=cross,complete_model_profiles=6,full_rotation_profiles=2,additional_actual_next_event_cold_windows=4,all_raw_archive_members_reopened_and_verified=True,negative_limits_preserved=True,actual_PR_records=28,matrix_pairs=78,canonical_admission=False,scientific_release_certification=False)
(O/'VERIFICATION.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
