"""Read sealed E35 real admission/CI at original actors; execute no old owner."""
import copy,hashlib,io,json,pathlib,subprocess,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
CODE='558ce0b38eae6f739dff51a74664649b5010180a';META='9f449337a2f98f106c842a12c1b91b4067dd4a10'
P='1dfc498feb1d53f171d4fecb83381ccd391c6995';C='ee556e9163294fbdcde07a1b778a3f5aff081d71';S='5f3fc3af7157ec8ad67f569c373a5f9a23a92251';M='f5b158bc7f7f29804efbad84dfc95201010acfe1';BASE='90f4c5f90ffd7e18be2faf69a9e2d0616254d2c9'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def archive(ref,path,pin):
 body=git('cat-file','blob',ref+':'+path);assert H(body)==pin;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 for n,p in mf['files'].items():b=z.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
 return z,mf
def verify():
 z,mf=archive(CODE,'integration/nomacro-energy35/AUDIT/ENERGY35_CODE_ADMISSION_RAW_V1.zip','9b14de5640d53f70bf7efa46b810038b8bf68d3d48c1747a8882f441f4a5e83e');reports={}
 for label,ref in [('C',C),('S',S),('M',M)]:
  if 'audit/ACTUAL_'+label+'.commit' in z.namelist():assert z.read('audit/ACTUAL_'+label+'.commit')==git('cat-file','commit',ref)
  r=json.loads(z.read('actors/'+label+'.json'));assert r['actual_head']==r['scope']['actual_head']==ref and r['actual_tree']==git('rev-parse',ref+'^{tree}').decode().strip()
  assert r['bounded_declared_active_sublimation_and_prescribed_thermal_bottom_energy_qualified'] and not r['whole_SWAP_energy_qualified']
  q=copy.deepcopy(r);q['actual_head']=q['scope']['actual_head']='ACTUAL_ACTOR_SEPARATELY_CHECKED';reports[label]=q
 assert reports['C']==reports['S']==reports['M']
 assert git('show','-s','--format=%P',S).decode().split()==git('show','-s','--format=%P',M).decode().split()==[P,C]
 for label,name in [('S','audit/PR1940_SOURCE_HTTP.zip'),('M','audit/CANONICAL1940_SOURCE_HTTP.zip')]:
  inner=zipfile.ZipFile(io.BytesIO(z.read(name)));assert inner.testzip() is None
  assert json.loads(inner.read('modular-feedback/nomacro-energy35.json'))==json.loads(z.read('actors/'+label+'.json'))
 selection=json.loads(z.read('audit/ADMISSION_DECISION_V1.json'));counts={}
 for role,prefix,key,total in [('PR','PR1940_FINAL','PR_selected',22),('CANONICAL','CANONICAL1940_FINAL','canonical_selected',5)]:
  runs=json.loads(z.read('audit/'+prefix+'_INITIAL.json'))['workflow_runs'];assert len(runs)==total
  chosen=[r for r in runs if r['name'] in selection[key]];other=[r for r in runs if r['name'] not in selection[key]]
  assert all(r['status']=='completed' and r['conclusion']=='success' for r in chosen) and all(r['status']=='completed' and r['conclusion']=='cancelled' for r in other)
  counts[role]=dict(selected_success=len(chosen),not_selected_cancelled_not_PASS=len(other))
 assert counts['PR']['selected_success']==10 and counts['CANONICAL']['selected_success']==4
 meta,mm=archive(META,'integration/nomacro-energy35/AUDIT/ENERGY35_METADATA_SCOPE_V1.zip','3d9ddeb90dcb0a2fd79257214802af33a902fd0af6d7ffad9ccf067bf8590fdd')
 assert set(git('diff','--name-only',M,BASE).decode().splitlines())=={'integration/nomacro-energy35/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
 status=json.loads(git('cat-file','blob',BASE+':integration/nomacro-energy35/STATUS.json'));assert status['canonical_admitted'] and status['qualified'] and not status['whole_SWAP_energy_qualified']
 return dict(status='SEALED_E35_ACTUAL_C_GENUINE_S_M_ORIGINAL_CI_AND_FOUR_FILE_METADATA_EXACT_REUSED',code_archive_data=CODE,metadata_archive_data=META,actual_C=C,actual_S=S,actual_M=M,actual_metadata_M=BASE,original_scientific_source=mf['original_scientific_source'],original_scientific_run=mf['original_scientific_run'],original_native_data='c2c51bec1d96ca8ea4df6ac0d01d1f4571e7829d',actual_CI_counts=counts,old_owner_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,production_model_executions=0,old_qualified_periods_repeated=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
if __name__=='__main__':print(json.dumps(verify()))
