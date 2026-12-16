"""Independent original HTTP raw reads; correct file-based publication, no model replay."""
import argparse,contextlib,io,json,os,platform,stat,sys,urllib.error,urllib.request,zipfile
from pathlib import Path,PurePosixPath
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science94.readonly_scope94 import scope,MODEL_SOURCE,MODEL_RUN
from tests.nomacro_science94 import read_closed94,read_e08_comparison94
from tests.nomacro_science94.control_e08_comparison94 import control
def read(context,work,publish,zip_path=None):
 actor,sel,model_sel=scope();row=sel['original_artifacts'][context];artifact=row['original_artifact'];assert artifact['workflow_run']['head_sha']==MODEL_SOURCE and artifact['workflow_run']['id']==MODEL_RUN
 assert not work.exists() and not publish.exists();work.mkdir(parents=True);publish.mkdir(parents=True)
 if zip_path is None:
  headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'SWAP5-science94-readonly-original-HTTP'}
  endpoint='https://api.github.com/repos/abhedwig-cell/SWAP5/actions/artifacts/'+str(artifact['id'])
  with urllib.request.urlopen(urllib.request.Request(endpoint,headers=headers),timeout=45) as response:current=json.load(response)
  for k in ['id','size_in_bytes','digest','name','workflow_run']:assert current[k]==artifact[k]
  assert not current['expired'];(publish/'ORIGINAL_ARTIFACT_API94.json').write_text(json.dumps(current,indent=2)+'\n')
  class NoRedirect(urllib.request.HTTPRedirectHandler):
   def redirect_request(self,*args,**kwargs):return None
  opener=urllib.request.build_opener(NoRedirect())
  try:opener.open(urllib.request.Request(endpoint+'/zip',headers=headers),timeout=45)
  except urllib.error.HTTPError as error:assert error.code in [301,302,303,307,308];url=error.headers['Location'];assert url.startswith('https://')
  else:raise AssertionError('Expected signed redirect')
  try:
   with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'SWAP5-science94-readonly-original-HTTP'}),timeout=60) as response:body=response.read()
  except Exception as error:raise RuntimeError('Private original native HTTP request failed: '+type(error).__name__) from None
  zip_path=work/'original.zip';zip_path.write_bytes(body)
 else:body=zip_path.read_bytes()
 assert len(body)==artifact['size_in_bytes'] and 'sha256:'+H(body)==artifact['digest'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;members={};expanded=work/'original-content';expanded.mkdir()
 for info in z.infolist():
  p=PurePosixPath(info.filename);assert not p.is_absolute() and '..' not in p.parts and not any(':' in part or chr(92) in part for part in p.parts) and not stat.S_ISLNK(info.external_attr>>16)
  if info.is_dir():continue
  assert info.filename not in members;raw=z.read(info.filename);members[info.filename]=dict(bytes=len(raw),sha256=H(raw));dest=expanded.joinpath(*p.parts);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
 inventory_hash=H(json.dumps(members,sort_keys=True,separators=(',',':')).encode());assert len(members)==row['original_HTTP_regular_members'] and inventory_hash==row['original_HTTP_member_inventory_sha256']
 directory=expanded/'model';b=json.loads((directory/'BUILD.json').read_bytes());assert b['actual_source']==MODEL_SOURCE and b['input_context']==context and b['status']=='NATIVE94_FRESH13_ORIGINAL_AND_UNCHANGED_CONSERVATIVE_COMPONENTS_READ_PENDING'
 assert b['all13_compiler_objects_fresh_current_host'] and not b['historical_compiler_product_ABI_reuse'] and not b['reused_objects'] and b['source_unit_sha256']==model_sel['native_unit_sha256']
 assert b['actual_compiles']==13 and b['actual_links']==b['actual_model_processes']==2 and b['actual_original_thermal_steps']==b['actual_E08_trials']==4 and len(b['events'])==17 and all(e['returncode']==0 for e in b['events'])
 assert b['actual_host']['GITHUB_SHA']==MODEL_SOURCE and b['actual_host']['GITHUB_RUN_ID']==str(MODEL_RUN)
 for e in b['events']:
  for stream in ['stdout','stderr']:assert H((directory/(e['kind']+'.'+stream)).read_bytes())==e[stream+'_sha256']
 for group,recipe in [('original','BUILD94.json'),('e08','BUILD_E08_94.json')]:
  f=directory/group;q=json.loads((f/recipe).read_bytes());assert q==b['subrecipes'][group] and q['actual_source']==MODEL_SOURCE and q['all_compiler_objects_fresh_current_host'] and not q['historical_compiler_product_ABI_reuse']
  for key,sha in model_sel['native_unit_sha256'].items():
   if key.startswith(group+'/'):assert H((f/key.split('/',1)[1]).read_bytes())==sha
  for name,sha in q['compiled_objects'].items():assert H((f/name).read_bytes())==sha
  for name,sha in q['fresh_modules'].items():assert H((f/name).read_bytes())==sha
  assert H((f/(group+'94.exe')).read_bytes())==q['executable_sha256'] and q['flags']==model_sel['flags'][group][b['optimization']]
 # Actual new readers publish files; they intentionally return None. The old
 # failed native_read94 body is not called, changed or rebound to this actor.
 with contextlib.redirect_stdout(io.StringIO()):
  read_closed94.read(directory/'original',publish/'FRESH_ORIGINAL_READ94.json',expected_producer=MODEL_SOURCE)
  read_e08_comparison94.read(directory/'e08',publish/'FRESH_E08_READ94.json',expected_producer=MODEL_SOURCE,expected_original_producer=MODEL_SOURCE)
  control(directory/'e08',publish/'FRESH_CONTROLS94.json')
 original=json.loads((publish/'FRESH_ORIGINAL_READ94.json').read_bytes());conservative=json.loads((publish/'FRESH_E08_READ94.json').read_bytes());controls=json.loads((publish/'FRESH_CONTROLS94.json').read_bytes());comparisons=[]
 for oldname,newname,readerpath in [('PRODUCER_ORIGINAL_READ94.json','FRESH_ORIGINAL_READ94.json','read_closed94.py'),('PRODUCER_E08_READ94.json','FRESH_E08_READ94.json','read_e08_comparison94.py')]:
  old=json.loads(z.read(oldname));new=json.loads((publish/newname).read_bytes());assert old['actual_model_producer']==new['actual_model_producer']==MODEL_SOURCE and old['actual_independent_reader']==MODEL_SOURCE and new['actual_independent_reader']==actor
  source=git('show',MODEL_SOURCE+':tests/nomacro_science94/'+readerpath);assert source==git('show','HEAD:tests/nomacro_science94/'+readerpath);assert old['reader_sha256'] in {H(source),H(source.replace(b'\n',b'\r\n'))} and new['reader_sha256']==H((R/'tests/nomacro_science94'/readerpath).read_bytes())
  before=dict(old);after=dict(new)
  for key in ['actual_independent_reader','reader_sha256']:before.pop(key);after.pop(key)
  assert before==after,('Changed normative scientific report',oldname);comparisons.append(dict(original_report=oldname,fresh_report=newname,all_normative_fields_exact=True,only_actual_reader_identity_fields_excepted=['actual_independent_reader','reader_sha256'],original_report_body_sha256=H(z.read(oldname)),fresh_report_body_sha256=H((publish/newname).read_bytes()),both_original_and_fresh_bodies_preserved=True))
 assert original['original_conduction_cases_pass']==4 and original['closed_inventory_cases_pass']==original['closed_inventory_cases_failure']==2 and all(r['every_cell_and_column_balance_pass'] for r in conservative['rows']) and controls['count']==8 and controls['actual_reader_source']==actor and controls['all_original_input_and_result_bytes_unchanged']
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 receipt=dict(original_artifact_id=artifact['id'],original_run=MODEL_RUN,original_model_source=MODEL_SOURCE,original_HTTP_bytes=len(body),original_HTTP_sha256=H(body),original_HTTP_regular_members=len(members),original_HTTP_member_inventory_sha256=inventory_hash,original_failed_job_role_preserved=True,original_controls_step='SKIPPED_NOT_PASS',original_combined_wrapper_not_executed_or_relabelled=True)
 (publish/'ORIGINAL_HTTP_RECEIPT94.json').write_text(json.dumps(receipt,indent=2)+'\n')
 r=dict(status='READONLY94_ORIGINAL_FAILED_NATIVE_DATA_INDEPENDENTLY_READ_WITH_COMPLETE_ENERGY_AND_FAILURE_ROLES_PRESERVED',actual_original_model_source=MODEL_SOURCE,actual_original_run=MODEL_RUN,actual_independent_reader=actor,input_context=context,actual_reader_host={**{k:os.environ.get(k) for k in ['RUNNER_OS','RUNNER_ARCH','ImageOS','ImageVersion','GITHUB_RUN_ID','GITHUB_SHA']},'python_version':sys.version,'platform':platform.platform()},original_HTTP_receipt=receipt,source_and_producer_reports=comparisons,original_conduction_equation_cases_pass=4,original_closed_inventory_control_cases_pass=2,original_closed_inventory_cases_failure_preserved=2,E08_complete_sensible_cases_pass=4,fresh_coherent_controls_refused=8,maximum_E08_independent_column_residual_J_cm2=max(abs(x['independent_closed_column_inventory_change_J_cm2']) for x in conservative['rows']),compiler_executions=0,link_executions=0,model_executions=0,old_closed_source_owner_executions=0,old_native_publisher_executions=0,old_owner_HEAD_projected=False,full_original_project_admissibility_established=False,production_default_B1_heat_defect_established=False,B1_patch_selected=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',original_project_periods=0,excluded_pair_actual_selections=0)
 (publish/'FRESH_COMPARISON_READ94.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:r[k] for k in ['status','actual_original_model_source','actual_independent_reader','input_context','fresh_coherent_controls_refused','maximum_E08_independent_column_residual_J_cm2','compiler_executions','model_executions']}));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument('--optimization',choices=['O0','O2']);g.add_argument('--input-context');p.add_argument('--work',type=Path,required=True);p.add_argument('--publish',type=Path,required=True);p.add_argument('--zip',type=Path);a=p.parse_args();context=a.input_context or 'native-'+('windows' if os.name=='nt' else 'ubuntu')+'-'+a.optimization;read(context,a.work.resolve(),a.publish.resolve(),a.zip)
