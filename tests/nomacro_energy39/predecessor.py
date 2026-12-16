"""Read sealed E38 real admission/CI at original actors; execute no old owner."""
import copy,hashlib,io,json,pathlib,subprocess,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
CODE='cec6bc026f392af257eb3dacfc9da755047b5500';META='6e9aace1998c11375425ce2fdbba56dcf0360c59'
P='985e2d970c685ec42c23985c6985fc95c0c8c1b3';C='23f745fc258d23d6905485be8dc810e280ec9dc2';S='542f249bd76281025fd75c02fb0ee258ef3e4c6d';M='7a3a37ec4b7d35c2141b9559264465c5f4dc270c';BASE='f210a0be036d0de355a23b9c83a6df824e29dd22'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def archive(ref,path,pin):
 body=git('cat-file','blob',ref+':'+path);assert H(body)==pin;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 for n,p in mf['files'].items():b=z.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
 return z,mf
def verify():
 z,mf=archive(CODE,'integration/nomacro-energy38/AUDIT/ENERGY38_CODE_ADMISSION_RAW_V1.zip','fe40640c368e9f34393419a96faa4844248eace3a5e742fec7cd8c08a0638dd4');reports={}
 for label,ref in [('C',C),('S',S),('M',M)]:
  if 'audit/ACTUAL_'+label+'.commit' in z.namelist():assert z.read('audit/ACTUAL_'+label+'.commit')==git('cat-file','commit',ref)
  r=json.loads(z.read('actors/'+label+'.json'));assert r['actual_head']==r['scope']['actual_head']==ref and r['actual_tree']==git('rev-parse',ref+'^{tree}').decode().strip()
  assert r['bounded_actual_typed_pending_phase_soil_internal_rollback_qualified'] and not r['whole_SWAP_energy_qualified']
  q=copy.deepcopy(r);q['actual_head']=q['scope']['actual_head']='ACTUAL_ACTOR_SEPARATELY_CHECKED';reports[label]=q
 assert reports['C']==reports['S']==reports['M']
 assert git('show','-s','--format=%P',S).decode().split()==git('show','-s','--format=%P',M).decode().split()==[P,C]
 for label,name in [('S','audit/PR1946_SOURCE_HTTP.zip'),('M','audit/CANONICAL1946_SOURCE_HTTP.zip')]:
  inner=zipfile.ZipFile(io.BytesIO(z.read(name)));assert inner.testzip() is None
  assert json.loads(inner.read('modular-feedback/nomacro-energy38.json'))==json.loads(z.read('actors/'+label+'.json'))
 selection=json.loads(z.read('audit/ADMISSION_DECISION_V1.json'));counts={}
 for role,prefix,key,total in [('PR','PR1946_TERMINAL2','PR_selected',22),('CANONICAL','CANONICAL1946_TERMINAL','canonical_selected',5)]:
  runs=json.loads(z.read('audit/'+prefix+'_INITIAL.json'))['workflow_runs'];assert len(runs)==total
  chosen=[r for r in runs if r['name'] in selection[key]];other=[r for r in runs if r['name'] not in selection[key]]
  assert all(r['status']=='completed' and r['conclusion']=='success' for r in chosen) and all(r['status']=='completed' and r['conclusion']=='cancelled' for r in other)
  counts[role]=dict(selected_success=len(chosen),not_selected_cancelled_not_PASS=len(other))
 assert counts['PR']['selected_success']==10 and counts['CANONICAL']['selected_success']==4
 meta,mm=archive(META,'integration/nomacro-energy38/AUDIT/ENERGY38_METADATA_SCOPE_V1.zip','78d70a2760c5a71fa68c37c4cd3131d9e6df8c30830f254eb801aee685b561ad')
 assert set(git('diff','--name-only',M,BASE).decode().splitlines())=={'integration/nomacro-energy38/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
 status=json.loads(git('cat-file','blob',BASE+':integration/nomacro-energy38/STATUS.json'));assert status['canonical_admitted'] and status['qualified'] and not status['whole_SWAP_energy_qualified']
 return dict(status='SEALED_E38_ACTUAL_C_GENUINE_S_M_ORIGINAL_CI_AND_FOUR_FILE_METADATA_EXACT_REUSED',code_archive_data=CODE,metadata_archive_data=META,actual_C=C,actual_S=S,actual_M=M,actual_metadata_M=BASE,original_scientific_source=mf['original_scientific_source'],original_scientific_run=mf['original_scientific_run'],original_native_data='8e042797f9e8ce276e62b441a74a069cd6556a8d',actual_CI_counts=counts,old_owner_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,production_model_executions=0,old_qualified_periods_repeated=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
if __name__=='__main__':print(json.dumps(verify()))
