import hashlib,json,os,subprocess
from pathlib import Path
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');W=Path(__file__).parent;BASE='b6dd6ddb11b0ac8096c2dbd33f771d6e4cf4ffdc';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a,body=None,env=None):return subprocess.check_output(['git',*a],cwd=R,input=body,env=env)
assert git('rev-parse','HEAD').decode().strip()==BASE and not git('status','--porcelain')
contract=dict(status='PROSPECTIVE_DIAGNOSTIC_NOT_QUALIFIED',actual_production_source=BASE,scope='Actual unchanged typed Reference N1 explicit flux and zero-source bottom2 versus N1-zero/N2-positive controls; readonly actual water observer66',
 cases=[dict(name='N1-top',nodes=1,top_flux_cm_day=-100,bottom_flux_cm_day=0),dict(name='N1-zero',nodes=1,top_flux_cm_day=0,bottom_flux_cm_day=0),dict(name='N2-top',nodes=2,top_flux_cm_day=-100,bottom_flux_cm_day=0)],
 requested_dt_day=1e-4,unchanged_mass_budget_kg_m2='1e-12',expected_question='Does native convergence omit the nonzero top flux in the single-cell row while observer66 refuses the actual inventory?',
 source_envelope='Production units are exact actual canonical M; external driver and recipe are exact blobs in this separate retained Git source ref, not claimed to be present in M.',
 selection_reason='Actual retained N1 observer6603 and proven source first/last row alias; new endpoint/native-residual observations are missing.',
 expected_seconds=10,physics_source_changed=False,compiler_executions_before_persistence=0,model_executions_before_persistence=0,
 original_periods_selected=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',SWTILL1_with_SWBOTB9_excluded=True,excluded_pair_actual_selections=0)
files={'tests/nomacro_science67/water_diagnostic67.f90':(W/'water_diagnostic67.f90').read_bytes(),'tests/nomacro_science67/build_diagnostic67.py':(W/'build_diagnostic67.py').read_bytes(),
 'integration/nomacro-science67/PROSPECTIVE_DIAGNOSTIC_CONTRACT_V1.json':(json.dumps(contract,indent=2)+'\n').encode(),
 'integration/nomacro-science67/RETAINED_N1_SOURCE_ALIAS_OBSERVATION_V1.json':(W/'RETAINED_N1_SOURCE_ALIAS_OBSERVATION67_V1.json').read_bytes(),
 'integration/nomacro-science67/METHOD/READ_RETAINED_N1_AND_SOURCE67.py':(W/'READ_RETAINED_N1_AND_SOURCE67.py').read_bytes(),
 'integration/nomacro-science67/METHOD/PERSIST_DIAGNOSTIC_SOURCE67.py':Path(__file__).read_bytes()}
index=W/'diagnostic-source67-private-index';assert not index.exists();env={**os.environ,'GIT_INDEX_FILE':str(index)};git('read-tree','--empty',env=env)
for path,b in files.items():
 oid=git('hash-object','-w','--stdin',body=b).decode().strip();git('update-index','--add','--cacheinfo','100644,'+oid+','+path,env=env)
tree=git('write-tree',env=env).decode().strip();commit=git('commit-tree',tree,'-p',BASE,'-p','b4e882af1cbe66e935a8fc036894ba2f17f41b5c',body=b'Persist diagnostic67 source before compilation; actual unchanged canonical production source envelope\n').decode().strip();ref='refs/heads/codex/nomacro-science67-diagnostic-source-data';git('update-ref',ref,commit,'0'*40)
for path,b in files.items():assert git('show',commit+':'+path)==b
git('push','origin',ref);receipt=dict(data=commit,ref=ref,actual_production_source=BASE,files={p:dict(bytes=len(b),sha256=H(b)) for p,b in files.items()},source_persisted_before_compile=True,new_physical_qualification=False,whole_SWAP_energy_qualified=False)
(W/'DIAGNOSTIC_SOURCE_CUSTODY67_V1.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
