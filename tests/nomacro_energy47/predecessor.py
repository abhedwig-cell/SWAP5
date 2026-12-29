"""Read genuine prior source actors, never execute a closed source owner."""
import copy,hashlib,io,json,zipfile
from tests.nomacro_energy47.current_scope import git,blob,BASE
from tests.nomacro_energy34.retained import archive
H=lambda b:hashlib.sha256(b).hexdigest()
def checked(z):
 assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 for n,p in mf['files'].items():b=z.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
 return mf
def single(data,path,sha):
 b=blob(data,path);assert H(b)==sha;z=zipfile.ZipFile(io.BytesIO(b));return z,checked(z)
def verify():
 z=archive('48e62153114bf83bcec4181ca50bc1a482617845','integration/nomacro-energy46/AUDIT/ENERGY46_CODE_ADMISSION_RAW_V1.zip','206e9397efaf2bdd9169f5863bfc700c664bbe75313a6b626bba0553ce621ce6');mf=checked(z);a=mf['actual_admission'];assert a['M']=='56c4f3ae7331edf5f719acb6d022a476cea79578' and a['premerge_guard_observed_zero_exit_before_separate_merge_call'];reports=[];original=None
 for k in ['C','S','M']:
  assert z.read('audit/ACTUAL_'+k+'.commit')==git('cat-file','commit',a[k]);q=json.loads(z.read('actors/'+k+'.json'));assert q['actual_head']==q['scope']['actual_head']==a[k] and q['actual_tree']==a['tree']==git('rev-parse',a[k]+'^{tree}').decode().strip()
  if k=='M':original=copy.deepcopy(q)
  q['actual_head']=q['scope']['actual_head']='ACTUAL_ACTOR_SEPARATELY_CHECKED';reports.append(q)
 assert reports[0]==reports[1]==reports[2]
 for k,n in [('S','PR_SOURCE_HTTP.zip'),('M','CANONICAL_SOURCE_HTTP.zip')]:
  assert git('show','-s','--format=%P',a[k]).decode().split()==[a['P'],a['C']];inner=zipfile.ZipFile(io.BytesIO(z.read('audit/'+n)));assert inner.testzip() is None and json.loads(inner.read('modular-feedback/nomacro-energy46.json'))==json.loads(z.read('actors/'+k+'.json'))
 assert a['PR_selected_terminal_success']==10 and a['canonical_selected_terminal_success']==4
 m,mm=single('8b5b47a43e295f2da100ad7eca6fcc3d0de2f700','integration/nomacro-energy46/AUDIT/ENERGY46_METADATA_SCOPE_V1.zip','9ec071187d3e8a80567fa847be90a6871de16e7116bd17c2853c5a7a0514e9ab');meta=mm['actual_metadata'];assert meta['P']==a['M'] and meta['M']=='3f34757c7009657a755dd26308cf2104c28be655' and meta['actual_four_file_delta_only'];mr=[]
 for k in ['C','S','M']:
  assert m.read('METADATA_'+k+'.commit')==git('cat-file','commit',meta[k]);q=json.loads(m.read('METADATA_ACTUAL_'+k+'.json'));assert q['actual_metadata_head']==meta[k] and q['actual_metadata_tree']==meta['tree']==git('rev-parse',meta[k]+'^{tree}').decode().strip();q['actual_metadata_head']='ACTUAL_ACTOR_SEPARATELY_CHECKED';mr.append(q)
 assert mr[0]==mr[1]==mr[2] and len(meta['automatic_job_roles'])==13 and all(q['conclusion']=='cancelled' for q in meta['automatic_job_roles'])
 r,rm=single('c1806b4e680f71af3acf626753fd670378961dd4','integration/nomacro-energy47/AUDIT/ACTUAL_RC1_PREDECESSOR_SOURCE_V1.zip','6689fd6e83e7b7966c348633e2d9932070547b7770ba4276bcbb6a7fd9b8ba0a');assert rm['M']=='458cfb47f9f6216e896d106b9de1db6ba011d61e' and rm['P']==meta['M'] and rm['actual_C_tree_only_no_fabricated_C_execution_report'];rs=[]
 for k in ['C','S','M']:
  assert r.read(k+'.commit')==git('cat-file','commit',rm[k]) and git('rev-parse',rm[k]+'^{tree}').decode().strip()==rm['tree']
  if k=='C':continue
  assert git('show','-s','--format=%P',rm[k]).decode().split()==[rm['P'],rm['C']];q=json.loads(r.read('ACTUAL_'+k+'.json'));assert q['actual_head']==q['source']['actual_head']==rm[k] and q['actual_tree']==rm['tree'];inner=zipfile.ZipFile(io.BytesIO(r.read(k+'_ORIGINAL_HTTP.zip')));assert inner.testzip() is None and json.loads(inner.read('modular-feedback/release-consolidation01.json'))==q;q['actual_head']=q['source']['actual_head']='ACTUAL_ACTOR_SEPARATELY_CHECKED';rs.append(q)
 assert rs[0]==rs[1];api=json.loads(r.read('ACTUAL_API.json'));assert api['pr']['merged'] and api['pr']['merge_commit_sha']==rm['M'] and len(api['pr_runs'])==26 and len(api['canonical_runs'])==8 and all(x['conclusion']=='success' and x['status']=='completed' for x in api['pr_runs']+api['canonical_runs'])
 receipt=json.loads(blob('HEAD','integration/release-consolidation01/CANONICAL_INTEGRATION.json'));assert receipt['canonical_admitted'] and receipt['actual_canonical_merge']==rm['M']
 return dict(status='GENUINE_E46_CODE_METADATA_AND_RC1_SOURCE_ACTORS_ORIGINAL_HTTP_REUSED_NO_OLD_OWNER_EXECUTION',energy46_actual_admission=a,energy46_actual_metadata=meta,energy46_actual_M_report=original,RC1_actual_source={k:v for k,v in rm.items() if k!='files'},RC1_actual_C_tree_only_no_C_execution_claim=True,RC1_PR_workflows=26,RC1_canonical_workflows=8,old_owner_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0)
