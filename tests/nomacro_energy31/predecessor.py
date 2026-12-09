"""Read sealed E30 real admission/CI at original actors; execute no old owner."""
import copy,hashlib,io,json,pathlib,subprocess,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
CODE='68f9c1085b64f92aab119059240669e6fc60e366';META='a266c28654b2862aae23e5080c60086594328ad3'
P='b40793c41081a890063c6380f4e54b3c447a6bc1';C='520a3887fec7b60bc31c97f1ea14ff920ac43dd3';S='767f8a2e1acc60530702540fd115f0cbf6a52506';M='9f0de84231cbbd554a73839be7839641ae236025';BASE='50be7e0580a5d6d1f8282044a597d04f1a9a0da4'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def archive(ref,path,pin):
 body=git('cat-file','blob',ref+':'+path);assert H(body)==pin;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 for n,p in mf['files'].items():b=z.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
 return z,mf
def verify():
 z,mf=archive(CODE,'integration/nomacro-energy30/AUDIT/ENERGY30_CODE_ADMISSION_RAW_V1.zip','126e6c2ba84b8974820a3361b38d01304e17a020a4991625170c022f00d5833c');reports={}
 for label,ref in [('C',C),('S',S),('M',M)]:
  assert z.read('audit/ACTUAL_'+label+'.commit')==git('cat-file','commit',ref)
  r=json.loads(z.read('actors/'+label+'.json'));assert r['actual_head']==r['scope']['actual_head']==ref and r['actual_tree']==git('rev-parse',ref+'^{tree}').decode().strip()
  assert r['bounded_manufactured_atmospheric_phase_rain_contact_application_qualified'] and not r['whole_SWAP_energy_qualified']
  q=copy.deepcopy(r);q['actual_head']=q['scope']['actual_head']='ACTUAL_ACTOR_SEPARATELY_CHECKED';reports[label]=q
 assert reports['C']==reports['S']==reports['M']
 assert git('show','-s','--format=%P',S).decode().split()==git('show','-s','--format=%P',M).decode().split()==[P,C]
 for label,name in [('S','audit/PR1930_SOURCE_HTTP.zip'),('M','audit/CANONICAL1930_SOURCE_HTTP.zip')]:
  inner=zipfile.ZipFile(io.BytesIO(z.read(name)));assert inner.testzip() is None
  assert json.loads(inner.read('modular-feedback/nomacro-energy30.json'))==json.loads(z.read('actors/'+label+'.json'))
 selection=json.loads(z.read('audit/ADMISSION_DECISION_V1.json'));counts={}
 for role,prefix,key,total in [('PR','PR1930_FINAL','PR_selected',22),('CANONICAL','CANONICAL1930_FINAL','canonical_selected',5)]:
  runs=json.loads(z.read('audit/'+prefix+'_INITIAL.json'))['workflow_runs'];assert len(runs)==total
  chosen=[r for r in runs if r['name'] in selection[key]];other=[r for r in runs if r['name'] not in selection[key]]
  assert all(r['status']=='completed' and r['conclusion']=='success' for r in chosen) and all(r['status']=='completed' and r['conclusion']=='cancelled' for r in other)
  counts[role]=dict(selected_success=len(chosen),not_selected_cancelled_not_PASS=len(other))
 assert counts['PR']['selected_success']==10 and counts['CANONICAL']['selected_success']==4
 meta,mm=archive(META,'integration/nomacro-energy30/AUDIT/ENERGY30_METADATA_SCOPE_V1.zip','06ec61717cb1ba62b96d9e152ced29ef36ecf6c1de592ab5705e843f4fb194ee')
 assert set(git('diff','--name-only',M,BASE).decode().splitlines())=={'integration/nomacro-energy30/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
 status=json.loads(git('cat-file','blob',BASE+':integration/nomacro-energy30/STATUS.json'));assert status['canonical_admitted'] and status['qualified'] and not status['whole_SWAP_energy_qualified']
 return dict(status='SEALED_E30_ACTUAL_C_GENUINE_S_M_ORIGINAL_CI_AND_FOUR_FILE_METADATA_EXACT_REUSED',code_archive_data=CODE,metadata_archive_data=META,actual_C=C,actual_S=S,actual_M=M,actual_metadata_M=BASE,original_scientific_source=mf['original_scientific_source'],original_scientific_run=mf['original_scientific_run'],original_native_data='4a87cfc693bb52cedcae80e21161a3cc117ccfbe',actual_CI_counts=counts,old_owner_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,production_model_executions=0,old_qualified_periods_repeated=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
if __name__=='__main__':print(json.dumps(verify()))
