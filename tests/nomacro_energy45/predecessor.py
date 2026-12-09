"""Read actual formal joint E43/E44 C/S/M and metadata custody; no old owner replay."""
import copy,hashlib,io,json,pathlib,subprocess,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
BASE='d3b9b5376fd4a4f7cd65518af20f006955d64b41';CODE='0c978885b45cdfbc6538181deb1882a2fd69a7fc';DATA='4dd0aa783314edd4d6dbd98e40da82c79af10689'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def archive(path,sha):
 b=git('cat-file','blob',DATA+':'+path);assert H(b)==sha;z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 for n,p in mf['files'].items():b=z.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
 return z,mf
def verify():
 z,mf=archive('integration/nomacro-energy44/AUDIT/ENERGY44_CODE_ADMISSION_RAW_V1.zip','011e592d000c968d9c1f6968ebe57b5c5e543a58d29a598126da962605400c3f');a=mf['actual_admission'];assert a['M']==CODE and a['C']=='808208eabf91008b406570ce5be60fdbf4e2c15c' and a['S']=='8eedc39fc61f66a93d24fdec3cbeb18efecdb8ef';assert a['premerge_guard_observed_zero_exit_before_separate_merge_call'] and a['E43_early_merge_not_retroactively_promoted'];reports=[]
 for k in ['C','S','M']:
  assert z.read('audit/ACTUAL_'+k+'.commit')==git('cat-file','commit',a[k]);q=json.loads(z.read('actors/'+k+'.json'));assert q['actual_head']==q['scope']['actual_head']==a[k] and q['actual_tree']==a['tree']==git('rev-parse',a[k]+'^{tree}').decode().strip();q['actual_head']=q['scope']['actual_head']='ACTUAL_ACTOR_SEPARATELY_CHECKED';reports.append(q)
 assert reports[0]==reports[1]==reports[2]
 for k in ['S','M']:assert git('show','-s','--format=%P',a[k]).decode().split()==[a['P'],a['C']]
 for k,n in [('S','PR_SOURCE_HTTP.zip'),('M','CANONICAL_SOURCE_HTTP.zip')]:
  inner=zipfile.ZipFile(io.BytesIO(z.read('audit/'+n)));assert inner.testzip() is None and json.loads(inner.read('modular-feedback/nomacro-energy44.json'))==json.loads(z.read('actors/'+k+'.json'))
 roles=a['actual_job_roles'];assert sum(r['role']=='SELECTED_CURRENT_SOURCE_PRESERVATION' and r['event']=='pull_request' and r['conclusion']=='success' for r in roles)==10;assert sum(r['role']=='SELECTED_CURRENT_SOURCE_PRESERVATION' and r['event']=='push' and r['conclusion']=='success' for r in roles)==4
 guard=json.loads(z.read('audit/PREMERGE_GUARD_PASS.json'));assert guard['actual_C']==a['C'] and guard['all_automatic_jobs_terminal'];retry=json.loads(z.read('audit/PR1957_P2E10_ATTEMPT2_JOBS.json'))['jobs'][0];assert retry['conclusion']=='success' and retry['run_attempt']==2;assert all(s['conclusion']=='skipped' for s in retry['steps'] if s['name'] in ['Install gfortran','Execute preregistered broad E0 paired matrix'])
 m,mm=archive('integration/nomacro-energy44/AUDIT/ENERGY44_METADATA_SCOPE_V1.zip','806a544d36728e0256f9691e932e8123289350d3d5275f0dc01a339dbf484c23');meta=mm['actual_metadata'];assert meta['P']==CODE and meta['M']==BASE and meta['actual_C_S_M_source_scopes_equal_except_own_head'] and meta['actual_four_file_delta_only'];mr=[]
 for k in ['C','S','M']:
  assert m.read('METADATA_'+k+'.commit')==git('cat-file','commit',meta[k]);q=json.loads(m.read('METADATA_ACTUAL_'+k+'.json'));assert q['actual_metadata_head']==meta[k] and q['actual_metadata_tree']==meta['tree'];q['actual_metadata_head']='ACTUAL_ACTOR_SEPARATELY_CHECKED';mr.append(q)
 assert mr[0]==mr[1]==mr[2];assert len(meta['automatic_job_roles'])==13 and all(q['conclusion']=='cancelled' for q in meta['automatic_job_roles'])
 for k in ['S','M']:assert git('show','-s','--format=%P',meta[k]).decode().split()==[CODE,meta['C']]
 for n in ['STATUS.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json','RECOVERY.md']:
  p='integration/nomacro-energy44/'+n;assert git('cat-file','blob','HEAD:'+p)==git('cat-file','blob',BASE+':'+p)
 receipt=json.loads(git('cat-file','blob','HEAD:integration/nomacro-energy44/CANONICAL_ADMISSION_RECEIPT.json'));status=json.loads(git('cat-file','blob','HEAD:integration/nomacro-energy44/STATUS.json'));assert receipt['M']==CODE and receipt['canonical_admitted'] and status['canonical_admitted'];assert not receipt['whole_SWAP_energy_qualified'] and not status['whole_SWAP_energy_qualified']
 return dict(status='ACTUAL_FORMAL_JOINT_FULL_ENERGY_AND_PENDING_ROLLBACK_C_GENUINE_S_M_METADATA_CUSTODY_REUSED_OLD_SOURCE_LITERAL',formal_code_M=CODE,formal_metadata_M=BASE,retained_data=DATA,actual_code_admission=a,actual_metadata_admission=meta,reused_actual_source_report=reports[2],E43_not_retroactively_promoted=True,old_owner_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_periods_executed=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
