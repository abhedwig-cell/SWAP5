"""Preserve actual closed macro07 admission by reading its original actors and bytes."""
import copy,hashlib,io,json,pathlib,subprocess,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
BASE='55e568f3b365d66d9e366ea4e064dc3eb3838b08';CODE='023f79a399fdfcf80c1151f284f952d428ad9b80';DATA='2d57774cb8be9ea4075f3c0dc2b43c319390bf4a'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def archive(name,sha):
 body=git('cat-file','blob',DATA+':integration/macro-general07/'+name);assert H(body)==sha;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;m=json.loads(z.read('manifest.json'));files={}
 for p in m['files']:
  b=z.read(p['member']);assert H(b)==p['sha256'] and len(b)==p['bytes'];files[p['path']]=b
 return m,files
def verify():
 pfx='macro-general07-evidence/';m,f=archive('ADMISSION_001.zip','8999e0e1ceddd729eb8a0a8f63ffe88683cd7cea96a9a41daeca5f7434125626');assert m['C']=='d71d7190b8ddd38f479e09126b671c8d76b12b66' and m['S']=='fbdaea8867c9720721c956836fdbb0642d40e7fb' and m['M']==CODE
 get=lambda n:json.loads(f[pfx+n]);actual=get('CANONICAL_M_SOURCE_READBACK.json');native=get('CANONICAL_M_NATIVE_READBACK.json');assert actual['actual_C']==m['C'] and actual['genuine_S']==m['S'] and actual['actual_canonical_M']==CODE and actual['entire_C_S_M_trees_exact'];reports=[];original=[]
 for k,path in [('C','owner-local005/source.json'),('S','owner-S003/source.json'),('M','owner-M001/source.json')]:
  q=get(path);assert q['actual_head']==q['source']['actual_head']==m[k];assert q['actual_tree']==q['source']['actual_tree']==actual['tree']==git('rev-parse',m[k]+'^{tree}').decode().strip();original.append(copy.deepcopy(q));q['actual_head']=q['source']['actual_head']='ACTUAL_ACTOR_SEPARATELY_CHECKED';reports.append(q)
 assert reports[0]==reports[1]==reports[2]
 for k in ['S','M']:assert git('show','-s','--format=%P',m[k]).decode().split()==['d3b9b5376fd4a4f7cd65518af20f006955d64b41',m['C']]
 for label,index in [('S',1),('M',2)]:
  body=f[pfx+'FCI-'+label+'/artifact.zip'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None and json.loads(z.read('modular-feedback/macro-general07.json'))==original[index]
 assert native['actual_M']==CODE and native['complete'] and native['component_and_total_balances_closed'] and native['own_cold_complete_native_exact'] and not native['field_qualified'] and not native['general_public_project_ready']
 meta,files=archive('CLOSURE_002.zip','87bc2f97cb914f7e250f9aec1fd21a84cc42a44629e7e5a1d97634b8a6273d12');assert meta['M']==BASE and meta['S']=='7cc2997bf0982b6591bb571e9e18c56f311f070f';mr=[];C='00bc7d3dc2d5936e6dd541a0896b3067c9a76747'
 for label,sha in [('C',C),('S',meta['S']),('M',BASE)]:
  q=json.loads(files[pfx+'PR1961-'+label+'_SOURCE.json']);assert q['actual_head']==q['source_guard']['actual_head']==sha;assert q['actual_tree']==q['source_guard']['actual_tree']==git('rev-parse',sha+'^{tree}').decode().strip();q['actual_head']=q['source_guard']['actual_head']='ACTUAL_ACTOR_SEPARATELY_CHECKED';mr.append(q)
 assert mr[0]==mr[1]==mr[2] and mr[0]['complete'] and mr[0]['canonical_module_admitted'] and not mr[0]['general_public_project_ready'] and not mr[0]['second_authentic_field_qualified']
 for ref in [meta['S'],BASE]:assert git('show','-s','--format=%P',ref).decode().split()==[CODE,C]
 expected={'docs/science/MACRO_V5_DIMENSIONED_MATERIAL07.md'}|{'integration/macro-general07/'+n for n in ['CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json','RECOVERY.md','STATUS.json']};assert set(git('diff','--name-only',CODE,BASE).decode().splitlines())==expected
 for p in expected:assert git('cat-file','blob','HEAD:'+p)==git('cat-file','blob',BASE+':'+p)
 receipt=json.loads(git('cat-file','blob','HEAD:integration/macro-general07/CANONICAL_ADMISSION_RECEIPT.json'));status=json.loads(git('cat-file','blob','HEAD:integration/macro-general07/STATUS.json'));assert receipt['canonical_implementation_admitted'] and status['canonically_admitted'];assert receipt['source']['actual_canonical_M']==CODE and not receipt['GENERAL_PUBLIC_MACRO_PROJECT_READY'] and not receipt['SECOND_AUTHENTIC_FIELD_QUALIFIED']
 for label in ['S','M']:
  p=receipt['selected_'+label+'_FCI'];assert H(f[pfx+'FCI-'+label+'/artifact.zip'])==p['artifact_sha256']
 docs=json.loads(files[pfx+'PR1961-DOCS-READBACK.json']);assert docs['C']==C and docs['genuine_S']==meta['S'] and docs['strict_documentation_build_passed'] and docs['source_checks_passed'] and docs['complete']
 return dict(status='ACTUAL_CLOSED_MACRO07_C_GENUINE_S_M_ORIGINAL_SOURCE_HTTP_NATIVE_RECEIPT_AND_FIVE_FILE_METADATA_READONLY_PRESERVATION',formal_code_M=CODE,formal_metadata_M=BASE,accepted_data=DATA,code_archive_sha256='8999e0e1ceddd729eb8a0a8f63ffe88683cd7cea96a9a41daeca5f7434125626',metadata_archive_sha256='87bc2f97cb914f7e250f9aec1fd21a84cc42a44629e7e5a1d97634b8a6273d12',original_macro_source_report=reports[2],original_native_postimage_receipt=native,actual_metadata_source_scope=mr[2],old_macro_owner_executed=False,old_owner_HEAD_projected=False,macro_physics_changed_by_energy45=False,general_public_macro_project_ready=False,second_authentic_field_qualified=False,compiler_executions=0,model_periods_executed=0)
