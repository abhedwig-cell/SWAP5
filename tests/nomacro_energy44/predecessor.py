"""Read formal E42 and actual historical premature E43 merge; never project owners."""
import copy,hashlib,io,json,pathlib,subprocess,zipfile
from tests.nomacro_energy43.predecessor import verify as formal42
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
DATA='df383662c34e8cbcdaa2b68b5bed6387185bb9b6';PATH='integration/nomacro-energy43/AUDIT/ENERGY43_HISTORICAL_MERGE_SOURCE_V1.zip';SHA='3be083de79722a5190c12df29892772d05f7fd7c6114e064b34daa7aa3b9b313'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def verify():
 old=formal42();body=git('cat-file','blob',DATA+':'+PATH);assert H(body)==SHA;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 for n,p in mf['files'].items():b=z.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
 actual=mf['actual_source_validation'];assert actual['merge_role']=='HISTORICAL_PREMATURE_MERGE_NOT_FORMALLY_ADMITTED' and not actual['canonical_admission_promoted'] and not actual['premerge_all_selected_checks_completed']
 assert actual['P']=='c30811377e6c95f6e66d2f31257eb2197297a46c' and actual['C']=='29fdd9a5f5a4ab80ba9f8967afcef44f340c0be1' and actual['S']=='940f14e51216e04ea106b6cb756b8e0e153ffdfd' and actual['M']=='f5cd75edf5a3cf84bffdae7a7c344887e01abf2d'
 rows=[]
 for label in ['C','S','M']:
  ref=actual[label];assert z.read('audit/ACTUAL_'+label+'.commit')==git('cat-file','commit',ref);v=json.loads(z.read('actors/'+label+'.json'));assert v['actual_head']==v['scope']['actual_head']==ref and v['actual_tree']==actual['tree']==git('rev-parse',ref+'^{tree}').decode().strip();v['actual_head']=v['scope']['actual_head']='ACTUAL_ACTOR_SEPARATELY_CHECKED';rows.append(v)
 assert rows[0]==rows[1]==rows[2]
 for label in ['S','M']:assert git('show','-s','--format=%P',actual[label]).decode().split()==[actual['P'],actual['C']]
 for label,name in [('S','PR1956_SOURCE_HTTP.zip'),('M','CANONICAL1956_SOURCE_HTTP.zip')]:
  inner=zipfile.ZipFile(io.BytesIO(z.read('audit/'+name)));assert inner.testzip() is None and json.loads(inner.read('modular-feedback/nomacro-energy43.json'))==json.loads(z.read('actors/'+label+'.json'))
 decision=json.loads(z.read('audit/ADMISSION_DECISION_V1.json'));roles={}
 for name,key,total in [('PR1956_TERMINAL2','PR_selected',22),('CANONICAL1956_TERMINAL','canonical_selected',5)]:
  v=json.loads(z.read('audit/'+name+'_INITIAL.json'))['workflow_runs'];assert len(v)==total and all(x['status']=='completed' for x in v);selected=[x for x in v if x['name'] in decision[key]];other=[x for x in v if x['name'] not in decision[key]];assert all(x['conclusion']=='success' for x in selected);roles[name]=dict(selected_success=len(selected),unselected_cancelled=sum(x['conclusion']=='cancelled' for x in other),unselected_automatic_legacy_success_not_E43_science=sum(x['conclusion']=='success' for x in other))
 assert roles['PR1956_TERMINAL2']==dict(selected_success=10,unselected_cancelled=11,unselected_automatic_legacy_success_not_E43_science=1)
 assert roles['CANONICAL1956_TERMINAL']==dict(selected_success=4,unselected_cancelled=1,unselected_automatic_legacy_success_not_E43_science=0)
 pending=json.loads(z.read('audit/PR1956_TERMINAL_INITIAL.json'))['workflow_runs'];assert any(x['name']=='PUB-P2E10 broad E0 paired matrix' and x['status']!='completed' for x in pending)
 assert not json.loads(git('cat-file','blob',actual['M']+':integration/nomacro-energy43/STATUS.json'))['canonical_admitted']
 return dict(status='FORMAL_E42_AND_HISTORICAL_PREMATURE_E43_C_GENUINE_S_M_SOURCE_CUSTODY_REUSED_FOR_FRESH_COMPOSED_ADMISSION',last_formal_E42=old,historical_E43_data=DATA,historical_E43_path=PATH,historical_E43_sha256=SHA,actual_historical_E43=actual,E43_not_retroactively_promoted=True,eventual_original_CI_roles=roles,old_owner_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_periods_executed=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
