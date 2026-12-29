"""Read closed real energy and macro admission actors; no old owner HEAD projection."""
import hashlib,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='ddf0016abd58355020553e1738301700d71d5428';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def archive(ref,path,pin):
 raw=blob(ref,path);assert H(raw)==pin;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
 if 'MANIFEST.json' in z.namelist():
  for name,p in json.loads(z.read('MANIFEST.json'))['files'].items():assert len(z.read(name))==p['bytes'] and H(z.read(name))==p['sha256']
 else:
  for row in json.loads(z.read('manifest.json'))['files']:
   b=z.read(row['member']);assert len(b)==row['bytes'] and H(b)==row['sha256']
 return z
def verify():
 from tests.nomacro_energy23.predecessor import verify as closed22
 energy22=closed22();ep='integration/nomacro-energy23/';eb='bea0a3188afb3197395a4c1ea59acb6819438c25';ed='47ef5c15fcaeaa23a83b6bbb6764e65f2109be44';receipt=json.loads(blob(eb,ep+'CANONICAL_ADMISSION_RECEIPT.json'));status=json.loads(blob(eb,ep+'STATUS.json'))
 assert status['qualified'] and status['canonical_Gash_admitted'] and not status['whole_SWAP_energy_qualified'] and receipt['M']=='5761c3441e042bccbe072aa29ace8fb770f39f02'
 audit=archive(ed,ep+'AUDIT/ENERGY23_ADMISSION_RAW_V1.zip','52a522fad93bd085b82c81e1a3b514f8c8db6b9c791c956008c944f7b090a2b6')
 for actor in ('C','S','M'):
  q=json.loads(audit.read('audit/'+actor+'_SOURCE.json'));assert q['actual_head']==receipt[actor] and q['actual_tree']==receipt['tree'] and git('rev-parse',receipt[actor]+'^{tree}').decode().strip()==receipt['tree'] and q['status']=='ACTUAL_CURRENT_ORIGINAL_GASH_PROFILE_RETAINED_BINARIES_COMPLETE_ENERGY_AND_COLD_FOUR_HOST_PASS'
 for label in ('PR','CANONICAL'):
  r=json.loads(audit.read('audit/'+label+'_SOURCE_HTTP_CUSTODY.json'));b=audit.read('audit/'+str(r['artifact_id'])+'.zip');assert H(b)==r['sha256']
  with zipfile.ZipFile(io.BytesIO(b)) as z:
   b=z.read(r['member']);assert H(b)==r['member_sha256'];q=json.loads(b);assert q['actual_head']==r['actual_head'] and q['actual_tree']==receipt['tree']
 archive(ed,ep+'RAW/ENERGY23_RAW_V1.zip','e0bd2742ff7bffb5f7a463522d044702c81d63bf5380fdfaf0db669838430582')
 meta=archive(ed,ep+'AUDIT/ENERGY23_METADATA_SCOPE_V1.zip','f6e1d5e202ce1b5f8e75d4e9ed91110ac2d572d65f789d41a550a3c0bf960f68');mf=json.loads(meta.read('MANIFEST.json'));assert mf['actors']['M']==eb and mf['exact_four_metadata_files_only'] and mf['actual_genuine_S_not_candidate']
 mp='integration/macro-wet12/';mr=json.loads(blob(BASE,mp+'CANONICAL_ADMISSION_RECEIPT.json'));mc=json.loads(blob(BASE,mp+'CI_CUSTODY.json'));assert mr['canonically_admitted'] and not mr['physics_and_budget_changes'] and mr['cross_host_bitwise']=='FAIL_RETAINED' and mr['MACRO_SCIENTIFIC_EQUIVALENCE']=='NOT_QUALIFIED'
 for actor in ('actual_code_C','actual_code_S','actual_code_M'):
  head=mr[actor];assert git('rev-parse',head+'^{tree}').decode().strip()==mr['actual_code_trees'][head]
 for label,ref in [('PR',mr['Ubuntu_PR_data_commit']),('actual_M',mr['Ubuntu_actual_M_data_commit'])]:
  q=mc[label];assert q['actual_source_head']==mr['actual_code_S' if label=='PR' else 'actual_code_M'] and q['actual_tree']==mr['actual_code_trees'][q['actual_source_head']] and not q['physics_and_budget_changes']
  assert all(r['status']=='completed' and r['conclusion']=='success' for r in q['selected_runs']);archive(ref,q['raw_archive']['path'],q['raw_archive']['sha256'])
 return dict(energy22=energy22,energy23=dict(code=receipt['M'],metadata=eb,data=ed,closed_actual_actors_and_original_HTTP_read=True),macro_wet12=dict(code=mr['actual_code_M'],metadata=BASE,actual_genuine_S=mr['actual_code_S'],all_original_PR_and_M_raw_read=True,source_and_budget_literal=True,original_cross_host_failure_and_uncached_censor_retained=True),old_owners_replayed=False,old_model_periods_repeated=0,compiler_executions=0,model_executions=0)
if __name__=='__main__':print(json.dumps(verify(),indent=2))
