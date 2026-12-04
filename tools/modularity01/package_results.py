"""Compact tables, full interaction risk matrix and measured own-run summaries."""
import hashlib,itertools,json,re,subprocess
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parents[2];O=R/'integration/nomacro-modularity01';W=R.parent/'modularity-execution'
def save(n,q):(O/n).write_text(json.dumps(q,indent=2)+'\n')
names=['hydraulics','crop','evaporation','heat','snow','frost','drainage','bottom','pond','tillage','transport','time','restart']
known={}
def add(a,b,kind,reason,test):known[frozenset((a,b))]=dict(classification=kind,reason=reason,required_test=test)
for a,b in [('hydraulics','crop'),('hydraulics','drainage'),('hydraulics','bottom'),('hydraulics','evaporation'),('hydraulics','snow'),('crop','transport'),('crop','evaporation'),('heat','snow')]:
 add(a,b,'WEDERZIJDS_GEKOPPELD','Actual flux/stress/forcing feedback in source calls and shared water pools','joint active-physics, mass, event and cold')
for a,b in [('hydraulics','tillage'),('hydraulics','pond'),('snow','pond'),('tillage','pond')]:
 add(a,b,'GEDEELDE_TOESTAND','Historical global owner or conservative transfer touches same physical reservoir/parameters','joint state/cache/transfer, rejection and cold')
for a,b in [('hydraulics','heat'),('heat','crop'),('heat','transport'),('heat','frost'),('tillage','drainage'),('tillage','heat'),('frost','hydraulics')]:
 add(a,b,'EENZIJDIG_GEKOPPELD','Direct supplier path; feedback through third module requires higher-order qualification','direct interface plus relevant water/heat/root triple')
add('hydraulics','transport','WEDERZIJDS_GEKOPPELD','Water drives transport; active solute stress can affect root uptake and water','joint water/chemical mass, constituent-law, stress and cold')
rows=[]
for a,b in itertools.combinations(names,2):
 q=known.get(frozenset((a,b)))
 if a=='restart' or b=='restart':q=dict(classification='GEDEELDE_TOESTAND',reason='Serialization touches persistent process state; no automatic independence',required_test='exact native parts, schema/immutable input, malformed and cold')
 elif a=='time' or b=='time':q=dict(classification='EENZIJDIG_GEKOPPELD',reason='Scheduling/events/dt selected by donor; physical feedback to adaptive dt may close loop',required_test='event timing, reject/no double count and clock exactness')
 if q is None:q=dict(classification='NIET_GEKWALIFICEERD',reason='No direct independence or complete interface qualification established in this audit; indirect water/time paths can couple',required_test='source/owner review before independent classification or evidence reuse')
 rows.append(dict(module_a=a,module_b=b,**q))
save('COMPOSITION_RISK_MATRIX.json',dict(pin='33000391f7a654756ba63d07b06fd9730536bb08',modules=names,pairs=rows,context_constraints=[dict(selectors='SWTILL1 + SWBOTB9',classification='BUITEN_GEBRUIKERSSCOPE',runs=0),dict(selectors='microscopic root + frost/compensation',classification='HISTORISCH_VERBODEN'),dict(selectors='active tillage outside its bounded history/solute domain',classification='NIET_GEKWALIFICEERD')],independence_not_inferred_from_absence_of_direct_edge=True,triple_tests=['tillage-hydraulics-drainage-pond','crop-heat-hydraulics'],note='Conservative risk matrix, not a feature-denominator or automatic admission table.'))
results={}
for name in ['tillage-O0','tillage-O2','crop-O0','crop-O2','crop-full-O0','crop-full-O2']:
 q=json.loads((W/name/'RESULT.json').read_text());results[name]=q
save('COMPOSITION_RESULTS.json',results)
save('INDEPENDENT_OBSERVATIONS.json',json.loads((W/'INDEPENDENT_OBSERVATIONS.json').read_text()))
save('DRAIN_COMPONENT_RESULTS.json',json.loads((W/'drain-component-v2/RESULT.json').read_text()))
costs=[]
for name,q in results.items():
 costs.append(dict(profile=name,build_seconds=q['build'].get('seconds',0),build_reused=q['build'].get('reused_existing_exact_bundle',False),source_check_seconds=q['source_evidence_check_seconds'],model_seconds=q['continuous']['seconds'],cold_seconds=sum(v['seconds'] for v in q['cold']),cold_windows=len(q['cold']),primary_days=q['continuous']['water']['days']))
save('LOCAL_COSTS.json',dict(provider_compile_seconds=80.3725730003789,profiles=costs,implementation_labour='NOT_RECORDED',negative_controls_seconds='Not separately instrumented; not asserted zero',canonical_admission_seconds='Not performed for this isolated research branch'))
log=(O/'ci/1849-modular-feedback.log').read_text(encoding='utf8')
lines=log.splitlines();drivers=[]
for line in lines:
 if '"total_seconds":' in line and '"route": "focused"' in line:
  drivers.append(json.loads(line[line.index('{'):]))
first=lines[0].lstrip('\ufeff').split(' ')[0];last=next(x.split(' ')[0] for x in reversed(lines) if x[:4]=='2026')
seconds=(datetime.fromisoformat(last.replace('Z','+00:00'))-datetime.fromisoformat(first.replace('Z','+00:00'))).total_seconds()
save('CI_COSTS.json',dict(canonical='33000391f7a654756ba63d07b06fd9730536bb08',run=47302246145,job=144937637456,url='https://github.com/abhedwig-cell/SWAP5/actions/runs/47302246145/job/144937637456',raw_log_sha256=hashlib.sha256((O/'ci/1849-modular-feedback.log').read_bytes()).hexdigest(),job_wall_seconds_from_log=seconds,focused_drivers=drivers,focused_driver_total_seconds=sum(v['total_seconds'] for v in drivers),compiler_requests=sum(v['compiler_requests'] for v in drivers),native_artifact_upload_missing_warning_observed='No artifacts will be uploaded' in log,not_physics_campaign_time=True))
# Explicit failure/uncertainty retention, rather than recasting feedback as science.
save('NEGATIVE_RESULTS_AND_LIMITS.json',dict(observer_failure=dict(original_assertion='active and LAI>0 and WRT>0 within first365 Hupsel days',outcome='AssertionError',cause='Original first-year maize simple-crop mode has WRT=0 but active DVS/LAI/root depth and uptake',resolution='Retained365 outputs and extended exact existing bundles to full1096 rotation; actual WRT>0 in later WOFOST mode'),component_first_link_failure=dict(outcome='afgen_ undefined',cause='AFGEN belongs to original SWAP functions.f90, not TTUTIL library',resolution='Literal original function added to isolated fixture; original physical routine unchanged',raw='drain-component/O0-compile.stdout'),archive_cost_failure=dict(outcome='git show failed Filename too long for coefficient56 archive part',resolution='Explicit git cat-file blob revision:path avoids working-path disambiguation; no ACL/config/source workaround',first_two_archives_reexecuted_for_custody=True),water_prefix=dict(daily_limit_cm='1e-10',crop1096_daily_max_cm='9.99765498e-11',crop1096_prefix_max_cm='2.6692277665e-10',every_prefix_under_1e_minus10_proven=False,limit_relaxed=False),limits=['No complete historical valid-configuration denominator reconstructed here','No full heat energy/PDE-equivalence qualification','No independent per-substep full-model drainage-flux reconstruction; six original component cases and full-ledger signs/aggregate are checked','Host rejection/owner isolation is tested; not every internal donor rollback path','No new production or native schema change qualified','No SW TILL1/BOT9 runs selected']))
print(dict(matrix_pairs=len(rows),local_profiles=len(results),ci_drivers=len(drivers),ci_wall_seconds=seconds))
