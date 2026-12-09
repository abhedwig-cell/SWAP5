"""Read sealed E33 real admission/CI at original actors; execute no old owner."""
import copy,hashlib,io,json,pathlib,subprocess,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
CODE='61dc9afe891115a92e61a8c60c11efd52fccf391';META='1fc31a5c3d013a57517af8c443234a5713016186'
P='19b950d208f674a85ae95ff00add3cda534591c9';C='f36962439c95a1e0f0dc757fa4adfd1601670eeb';S='7a91d6fbdf96f282a17ab11f0fbd7ac02693ac6d';M='4b2b8c3341ec3585623432a2264ad95e0e76bf69';BASE='ccacc824064d347b72032ff778473b28fba31160'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def archive(ref,path,pin):
 body=git('cat-file','blob',ref+':'+path);assert H(body)==pin;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 for n,p in mf['files'].items():b=z.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
 return z,mf
def verify():
 z,mf=archive(CODE,'integration/nomacro-energy33/AUDIT/ENERGY33_CODE_ADMISSION_RAW_V1.zip','f60ee87c8ba5ec95bb0c8c5026fe3984e02dcdf124922a005956454b4a147b6a');reports={}
 for label,ref in [('C',C),('S',S),('M',M)]:
  assert z.read('audit/ACTUAL_'+label+'.commit')==git('cat-file','commit',ref)
  r=json.loads(z.read('actors/'+label+'.json'));assert r['actual_head']==r['scope']['actual_head']==ref and r['actual_tree']==git('rev-parse',ref+'^{tree}').decode().strip()
  assert r['bounded_declared_open_bulk_phase_energy_qualified'] and not r['whole_SWAP_energy_qualified']
  q=copy.deepcopy(r);q['actual_head']=q['scope']['actual_head']='ACTUAL_ACTOR_SEPARATELY_CHECKED';reports[label]=q
 assert reports['C']==reports['S']==reports['M']
 assert git('show','-s','--format=%P',S).decode().split()==git('show','-s','--format=%P',M).decode().split()==[P,C]
 for label,name in [('S','audit/PR1936_SOURCE_HTTP.zip'),('M','audit/CANONICAL1936_SOURCE_HTTP.zip')]:
  inner=zipfile.ZipFile(io.BytesIO(z.read(name)));assert inner.testzip() is None
  assert json.loads(inner.read('modular-feedback/nomacro-energy33.json'))==json.loads(z.read('actors/'+label+'.json'))
 selection=json.loads(z.read('audit/ADMISSION_DECISION_V1.json'));counts={}
 for role,prefix,key,total in [('PR','PR1936_FINAL','PR_selected',31),('CANONICAL','CANONICAL1936_FINAL','canonical_selected',6)]:
  runs=json.loads(z.read('audit/'+prefix+'_INITIAL.json'))['workflow_runs'];assert len(runs)==total
  chosen=[r for r in runs if r['name'] in selection[key]];other=[r for r in runs if r['name'] not in selection[key]]
  assert all(r['status']=='completed' and r['conclusion']=='success' for r in chosen) and all(r['status']=='completed' and r['conclusion']=='cancelled' for r in other)
  counts[role]=dict(selected_success=len(chosen),not_selected_cancelled_not_PASS=len(other))
 assert counts['PR']['selected_success']==10 and counts['CANONICAL']['selected_success']==4
 meta,mm=archive(META,'integration/nomacro-energy33/AUDIT/ENERGY33_METADATA_SCOPE_V1.zip','74685d05f419b050dc47bf45b2aaf8fdd3b9d68b3697160b564d934bd0904b0d')
 assert set(git('diff','--name-only',M,BASE).decode().splitlines())=={'integration/nomacro-energy33/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
 status=json.loads(git('cat-file','blob',BASE+':integration/nomacro-energy33/STATUS.json'));assert status['canonical_admitted'] and status['qualified'] and not status['whole_SWAP_energy_qualified']
 return dict(status='SEALED_E33_ACTUAL_C_GENUINE_S_M_ORIGINAL_CI_AND_FOUR_FILE_METADATA_EXACT_REUSED',code_archive_data=CODE,metadata_archive_data=META,actual_C=C,actual_S=S,actual_M=M,actual_metadata_M=BASE,original_scientific_source=mf['original_scientific_source'],original_scientific_run=mf['original_scientific_run'],original_native_data='9d0b55807653867ade6559c19c6e2e88c7bcea40',actual_CI_counts=counts,old_owner_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,production_model_executions=0,old_qualified_periods_repeated=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
if __name__=='__main__':print(json.dumps(verify()))
