"""Read formal E45 C/S/M + metadata, retaining its earlier composed proofs."""
import hashlib,io,json,pathlib,subprocess,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
BASE='ccfa5f31826ff35d645fac2b7c83089ca9a1a75c';CODE='55700971b442d9aad97a23e1d33babf8d13a24eb';DATA='e037993cd8934d7bd15763a3ff15c79869873865'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def archive(path,sha):
 b=git('cat-file','blob',DATA+':'+path);assert H(b)==sha;z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 for n,p in mf['files'].items():b=z.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
 return z,mf
def verify():
 z,mf=archive('integration/nomacro-energy45/AUDIT/ENERGY45_CODE_ADMISSION_RAW_V1.zip','f46a5c671545620c9cde82a5b48a784f42bac4d891397288925f7f4c5200eeb3');a=mf['actual_admission'];assert a['M']==CODE and a['C']=='578190269d197add1e41c64073b57795f63a3264' and a['S']=='b8fdcbe3347401013c7543d48185e6238a4291e5' and a['premerge_guard_observed_zero_exit_before_separate_merge_call'];reports=[]
 for k in ['C','S','M']:
  assert z.read('audit/ACTUAL_'+k+'.commit')==git('cat-file','commit',a[k]);q=json.loads(z.read('actors/'+k+'.json'));assert q['actual_head']==q['scope']['actual_head']==a[k] and q['actual_tree']==a['tree']==git('rev-parse',a[k]+'^{tree}').decode().strip();q['actual_head']=q['scope']['actual_head']='ACTUAL_ACTOR_SEPARATELY_CHECKED';reports.append(q)
 assert reports[0]==reports[1]==reports[2]
 for k in ['S','M']:assert git('show','-s','--format=%P',a[k]).decode().split()==[a['P'],a['C']]
 for k,n in [('S','PR_SOURCE_HTTP.zip'),('M','CANONICAL_SOURCE_HTTP.zip')]:
  inner=zipfile.ZipFile(io.BytesIO(z.read('audit/'+n)));assert inner.testzip() is None and json.loads(inner.read('modular-feedback/nomacro-energy45.json'))==json.loads(z.read('actors/'+k+'.json'))
 roles=a['actual_job_roles'];assert sum(r['role']=='SELECTED_CURRENT_SOURCE_PRESERVATION' and r['event']=='pull_request' and r['conclusion']=='success' for r in roles)==10;assert sum(r['role']=='SELECTED_CURRENT_SOURCE_PRESERVATION' and r['event']=='push' and r['conclusion']=='success' for r in roles)==4
 guard=json.loads(z.read('audit/PREMERGE_GUARD_PASS.json'));assert guard['actual_C']==a['C'] and guard['all_automatic_jobs_terminal']
 m,mm=archive('integration/nomacro-energy45/AUDIT/ENERGY45_METADATA_SCOPE_V1.zip','569da8bc2763be0fe92515673d42292352716183a7f101a842fc28b94aceb5b3');meta=mm['actual_metadata'];assert meta['P']==CODE and meta['M']==BASE and meta['actual_C_S_M_source_scopes_equal_except_own_head'] and meta['actual_four_file_delta_only'];mr=[]
 for k in ['C','S','M']:
  assert m.read('METADATA_'+k+'.commit')==git('cat-file','commit',meta[k]);q=json.loads(m.read('METADATA_ACTUAL_'+k+'.json'));assert q['actual_metadata_head']==meta[k] and q['actual_metadata_tree']==meta['tree'];q['actual_metadata_head']='ACTUAL_ACTOR_SEPARATELY_CHECKED';mr.append(q)
 assert mr[0]==mr[1]==mr[2];assert len(meta['automatic_job_roles'])==13 and all(q['conclusion']=='cancelled' for q in meta['automatic_job_roles'])
 for k in ['S','M']:assert git('show','-s','--format=%P',meta[k]).decode().split()==[CODE,meta['C']]
 for n in ['STATUS.json','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json','RECOVERY.md']:
  p='integration/nomacro-energy45/'+n;assert git('cat-file','blob','HEAD:'+p)==git('cat-file','blob',BASE+':'+p)
 receipt=json.loads(git('cat-file','blob','HEAD:integration/nomacro-energy45/CANONICAL_ADMISSION_RECEIPT.json'));status=json.loads(git('cat-file','blob','HEAD:integration/nomacro-energy45/STATUS.json'));assert all(receipt[k]==v for k,v in a.items()) and receipt['canonical_admitted'] and status['canonical_admitted'] and receipt['pure_warm_bare_full_energy_native4_qualified'];assert not receipt['whole_SWAP_energy_qualified'] and not status['whole_SWAP_energy_qualified']
 return dict(status='ACTUAL_FORMAL_E45_COMPOSED_PREDECESSOR_SOURCE_AND_NATIVE_PROOF_REUSED_LITERAL_NO_OLD_OWNER_REPLAY',formal_code_M=CODE,formal_metadata_M=BASE,retained_data=DATA,actual_code_admission=a,actual_metadata_admission=meta,reused_actual_source_report=reports[2],old_owner_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_periods_executed=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
