"""Read sealed E31 real admission/CI at original actors; execute no old owner."""
import copy,hashlib,io,json,pathlib,subprocess,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
CODE='ce4a49254b05c3ecac5952b1975fb66b93dddc15';META='f6d174c3e48b6c2690e636b896ae6ec854ed9912'
P='50be7e0580a5d6d1f8282044a597d04f1a9a0da4';C='5ad8b6b43025e7f09e190444f3485955d6a88e59';S='b2878067edcd500bc52eca688cde2b4d13d68c03';M='3b95dc05ded7ad0d1844fa12b7c6ea86258247fe';BASE='06e788dcc812b5b30c6b7c30a916055ffc51e9a2'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def archive(ref,path,pin):
 body=git('cat-file','blob',ref+':'+path);assert H(body)==pin;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 for n,p in mf['files'].items():b=z.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
 return z,mf
def verify():
 z,mf=archive(CODE,'integration/nomacro-energy31/AUDIT/ENERGY31_CODE_ADMISSION_RAW_V1.zip','b1efbe8ae9b894f0e194cd98dc8a28b07a5029b775934235543c6ebe225d7075');reports={}
 for label,ref in [('C',C),('S',S),('M',M)]:
  assert z.read('audit/ACTUAL_'+label+'.commit')==git('cat-file','commit',ref)
  r=json.loads(z.read('actors/'+label+'.json'));assert r['actual_head']==r['scope']['actual_head']==ref and r['actual_tree']==git('rev-parse',ref+'^{tree}').decode().strip()
  assert r['bounded_closed_bulk_pure_water_phase_equilibrium_qualified'] and not r['whole_SWAP_energy_qualified']
  q=copy.deepcopy(r);q['actual_head']=q['scope']['actual_head']='ACTUAL_ACTOR_SEPARATELY_CHECKED';reports[label]=q
 assert reports['C']==reports['S']==reports['M']
 assert git('show','-s','--format=%P',S).decode().split()==git('show','-s','--format=%P',M).decode().split()==[P,C]
 for label,name in [('S','audit/PR1932_SOURCE_HTTP.zip'),('M','audit/CANONICAL1932_SOURCE_HTTP.zip')]:
  inner=zipfile.ZipFile(io.BytesIO(z.read(name)));assert inner.testzip() is None
  assert json.loads(inner.read('modular-feedback/nomacro-energy31.json'))==json.loads(z.read('actors/'+label+'.json'))
 selection=json.loads(z.read('audit/ADMISSION_DECISION_V1.json'));counts={}
 for role,prefix,key,total in [('PR','PR1932_FINAL','PR_selected',31),('CANONICAL','CANONICAL1932_FINAL','canonical_selected',6)]:
  runs=json.loads(z.read('audit/'+prefix+'_INITIAL.json'))['workflow_runs'];assert len(runs)==total
  chosen=[r for r in runs if r['name'] in selection[key]];other=[r for r in runs if r['name'] not in selection[key]]
  assert all(r['status']=='completed' and r['conclusion']=='success' for r in chosen) and all(r['status']=='completed' and r['conclusion']=='cancelled' for r in other)
  counts[role]=dict(selected_success=len(chosen),not_selected_cancelled_not_PASS=len(other))
 assert counts['PR']['selected_success']==10 and counts['CANONICAL']['selected_success']==4
 meta,mm=archive(META,'integration/nomacro-energy31/AUDIT/ENERGY31_METADATA_SCOPE_V1.zip','8ef420e051abe549a616babb0fcb2f04732150b5c2987552b1225c7b46fd7b4c')
 assert set(git('diff','--name-only',M,BASE).decode().splitlines())=={'integration/nomacro-energy31/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
 status=json.loads(git('cat-file','blob',BASE+':integration/nomacro-energy31/STATUS.json'));assert status['canonical_admitted'] and status['qualified'] and not status['whole_SWAP_energy_qualified']
 return dict(status='SEALED_E31_ACTUAL_C_GENUINE_S_M_ORIGINAL_CI_AND_FOUR_FILE_METADATA_EXACT_REUSED',code_archive_data=CODE,metadata_archive_data=META,actual_C=C,actual_S=S,actual_M=M,actual_metadata_M=BASE,original_scientific_source=mf['original_scientific_source'],original_scientific_run=mf['original_scientific_run'],original_native_data='0e7109d1693fc2edaeac880345953859fae6af9d',actual_CI_counts=counts,old_owner_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,production_model_executions=0,old_qualified_periods_repeated=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
if __name__=='__main__':print(json.dumps(verify()))
