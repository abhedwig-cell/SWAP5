"""Read retained refusal and actual source alias; no new model or inferred endpoint."""
import hashlib,io,json,subprocess,zipfile
from pathlib import Path
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');W=Path(__file__).parent;BASE='b6dd6ddb11b0ac8096c2dbd33f771d6e4cf4ffdc';DATA='b4e882af1cbe66e935a8fc036894ba2f17f41b5c';PATH='integration/nomacro-science66/RAW/SCIENCE66_LOCAL_WARM_GENERIC_ENERGY_V1.zip';SHA='52dfd81ad20f03ca243867b77367ae7d307603f225e8c1183487646907588ef2';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=R)
assert git('rev-parse','HEAD').decode().strip()==BASE and not git('status','--porcelain')
raw=git('show',DATA+':'+PATH);assert H(raw)==SHA;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
prefix='science66-generic-warm-joint-O0-v2/compiled/N1-diagnostic/';recovered={}
for name in ['ACTUAL_N1_DIAGNOSTIC.json','actual.stdout','actual.stderr','joint66.txt','step-1-before.bin']:
 p=mf['files'][prefix+name];b=z.read(p['member']);assert len(b)==p['bytes'] and H(b)==p['sha256'];(W/('RETAINED_N1_'+name)).write_bytes(b);recovered[name]=dict(logical_member=prefix+name,body_member=p['member'],sha256=H(b),bytes=len(b))
d=json.loads((W/'RETAINED_N1_ACTUAL_N1_DIAGNOSTIC.json').read_bytes());old=d['actual_source'];assert d['returncode']==1 and d['positive_warm_N1_not_qualified']
stdout=(W/'RETAINED_N1_actual.stdout').read_text();assert stdout.splitlines()[0].split()==['JOINT66_ACTUAL_REFUSAL','1','6613','1','1','6301','-1','-1','0','0','6603']
source={}
for p in ['src/legacy/b1_10_port/headcalc.f90','src/solver/mod_reference_richards_workspace.f90','src/adapter/mod_reference_water_energy_observer66.f90']:
 body=git('show',BASE+':'+p);assert body==git('show',old+':'+p);source[p]=dict(actual_source=BASE,same_as_original_failed_binary_source=old,blob=git('rev-parse',BASE+':'+p).decode().strip(),sha256=H(body))
head=git('show',BASE+':src/legacy/b1_10_port/headcalc.f90').decode().splitlines();excerpts={}
for a,b in [(1448,1451),(1481,1488),(1544,1549),(1646,1650)]:excerpts[f'headcalc:{a}-{b}']='\n'.join(head[a-1:b])
body='\n'.join(head);assert 'fsi_ws%residual(1) = fsi_ws%residual(1) + state%qtop' in body
assert 'fsi_ws%residual(NN) = fsi_ws%provider_water_content_increment(NN)*matrix_fraction(NN)*grid_dz(NN)/dt - state%kmean(NN) * fsi_ws%head_gradient(NN)' in body
fields={line.split()[0]:line.split()[1:] for line in (W/'RETAINED_N1_joint66.txt').read_text().splitlines() if line.split()}
rain=float(fields['FORCING'][0]);dt=float(fields['TIME'][1]);assert rain==.1 and dt==1e-4
finding=dict(status='SOURCE_LEVEL_N1_TOP_BOTTOM_ALIAS_DIAGNOSIS_RUNTIME_ENDPOINT_PROBE_PENDING',actual_source=BASE,original_failed_source=old,original_refusal_custody=dict(data=DATA,path=PATH,sha256=SHA,members=recovered),
 actual_native_water_status='CONVERGED',actual_observer_status=6603,actual_parent_status=6613,actual_heat_calls=0,
 observed_source_mechanism='For NN=1 vector_F first writes residual(1) and adds the explicit top flux; the later bottom assignment overwrites that same element. In the fixed-flux top route the bottom formula instead reads head_gradient(1), which the top-head branch alone materializes. Jacobian first/last rows also alias and need explicit review before any correction.',
 accepted_candidate_endpoint_in_original_refusal_not_observed=True,full_afterimage_for_this_original_N1_failure_absent=True,
 declared_rain_kg_m2=rain,declared_dt_day=dt,declared_top_flux_cm_day=-rain/(10*dt),
 source_identity=source,source_excerpts=excerpts,original_B1_heat_defect_established=False,
 next_safe_step='Persist a minimal actual typed Reference N1 diagnostic, capture returned H/theta/flux/native residual before changing source, independently read actual inventory versus native residual, and retain full input/after images. No old-period replay or budget relaxation.',
 source_or_physics_changed=False,compiler_executions=0,model_executions=0,new_physical_qualification=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
(W/'RETAINED_N1_SOURCE_ALIAS_OBSERVATION67_V1.json').write_text(json.dumps(finding,indent=2)+'\n');print(json.dumps({k:v for k,v in finding.items() if k not in ['source_identity','source_excerpts','original_refusal_custody']}))
