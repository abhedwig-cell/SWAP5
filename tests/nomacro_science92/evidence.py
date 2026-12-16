"""Current92 custody/proof reuse; closed source owners are never projected to HEAD."""
import copy,io,itertools,json,math,struct,zipfile
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science81.evidence import raw_commit
from tests.nomacro_science91.evidence import unchanged_energy90
from tests.nomacro_science92.current_scope import BASE,QUALIFIED,expected_custody
def load(ar,name):return json.loads(ar.read(name))
def canonical91():
 p=expected_custody();code,meta,ops=[RetainedArchive(p[k]) for k in ['code91','metadata91','operations91']];ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['PR']==2060 and ca['M']==ma['P']=='539f48e31e6680b61f6873e222eb7dc78260faed' and ma['PR']==2061 and ma['M']==BASE
 assert ca['hard_guard_observed_tool_chunk']=='e24aa8' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4 and meta.manifest['hard_guard_observed_exit0_tool_chunk']=='8db6f3'
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT91.bin'),ca[label],ca['actual_tree']);r=load(code,label+'91.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree']);s=load(meta,'METADATA_'+label+'_SCOPE91_V1.json');assert s.pop('actual_metadata_head')==ma[label] and not s['sealed_code_or_science_owner_executed'];scopes.append(s)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 state=load(ops,'FINAL_SCIENCE91_OPERATIONAL_STATE_V1.json');assert state['code_M']==ca['M'] and state['metadata_M']==BASE and state['original_metadata_M_FSI35_source_pin_failure_preserved']
 log=load(ops,'METADATA_M_150833538158_ORIGINAL_FAILED_LOG91.json')['content'];assert 'nomacro_science68/fsi35_preservation.py' in log and 'line 47' in log and 'AssertionError' in log
 roles=copy.deepcopy(ca['prior_failure_and_unresolved_roles']);roles['original91_unselected_contexts']=ca['original91_unselected_canonical_contexts'];roles['original91_metadata_FSI35_source_pin_failure']=dict(run=49036819286,job=150833538158,original_failure_preserved=True,actual_model_executions='NOT_INFERRED')
 return dict(actual_code_admission={k:ca[k] for k in ['P','C','S','M','actual_tree','PR','hard_guard_observed_tool_chunk']},actual_metadata_admission={k:ma[k] for k in ['P','C','S','M','actual_tree','PR']},all_actual_C_genuineS_M_reports_and_raw_commits_read=True,PR_selected_terminal_success=11,canonical_selected_terminal_success=4,minimum_thermal_checkpoint_nodes=2,original_failure_and_unresolved_roles=roles,closed_source_or_science_owners_executed=False,old_owner_HEAD_projected=False)
def report_differences(a,b,path=()):
 assert type(a)==type(b),('Report type mismatch',path)
 if isinstance(a,dict):
  assert set(a)==set(b);return sum((report_differences(a[k],b[k],path+(k,)) for k in a),[])
 if isinstance(a,list):
  assert len(a)==len(b);return sum((report_differences(x,y,path+(j,)) for j,(x,y) in enumerate(zip(a,b))),[])
 return [(path,a,b)] if a!=b else []
def checked_reports(original,fresh):
 rows=[]
 for path,a,b in report_differences(original,fresh):
  assert len(path)==4 and path[0]=='temporal_self_difference_observations' and isinstance(path[1],int) and path[2]=='observed_self_difference_orders' and isinstance(path[3],int) and type(a)==type(b)==float,('Unexpected normative field difference',path)
  ratio=original['temporal_self_difference_observations'][path[1]]['difference_ratios'][path[3]];assert ratio>0
  values=[]
  for precision in [110,150]:
   with localcontext() as ctx:ctx.prec=precision;values.append(D.from_float(ratio).ln()/D(2).ln())
  assert abs(F(values[0])-F(values[1]))<F(1,10**100);reference=float(values[1]);ulp=F(math.ulp(reference))
  assert abs(F(a)-F(values[1]))<=ulp and abs(F(b)-F(values[1]))<=ulp
  rows.append(dict(path=list(path),original_hex=a.hex(),fresh_hex=b.hex(),nearest_independent_150_digit_reference_hex=reference.hex(),role='DERIVED_LOG2_PRESENTATION_ONLY_ALL_NORMATIVE_FIELDS_EXACT',original_and_fresh_bodies_preserved=True))
 return rows
def selected92():
 p=expected_custody();base,fine,native=[RetainedArchive(p[k]) for k in ['local92','r16local92','native92']]
 for ar in [base,fine,native]:
  for name in ar.manifest['files']:ar.read(name)
 bm,fm,nm=base.manifest,fine.manifest,native.manifest
 assert bm['actual_O0_producer']=='73ff208e49c516188e342520bf0c7c371f783765' and bm['actual_O2_producer']=='0599fc57c892d0d94f60c9a72e005e3d48bd360d' and bm['counts']['committed_intervals']==180 and bm['counts']['coherent_reader_corruptions_refused']==18
 assert bm['original_O0_final_harness_counter_failure_preserved'] and bm['original_first_O0_reader_theta_exactness_failure_preserved'] and fm['actual_model_producer']=='13e816379601ad788b029e6312f8114ab7d48303' and fm['counts']['committed_intervals']==192 and fm['counts']['coherent_reader_corruptions_refused']==18
 assert fm['all_twelve_final_surface_endpoint_new_differences_reduced'] and not fm['absolute_temporal_or_continuum_accuracy_certified']
 assert nm['actual_run']==49041999232 and nm['actual_model_producer']==nm['actual_original_independent_reader']==nm['actual_fresh_independent_reader']==QUALIFIED and nm['selected_jobs_terminal_success']==4 and nm['original_HTTP_regular_members']==5344
 assert nm['counts']==dict(actual_compiles=180,actual_links=4,actual_model_processes=40,committed_intervals=744,local_cells=1488,original_coherent_reader_controls_refused=36,fresh_coherent_reader_controls_refused=36,actual_compiler_identity_queries=12,old_separate_baseline_periods_repeated=0)
 run=load(native,'audit/ORIGINAL_RUN92.json');jobs=load(native,'audit/ORIGINAL_JOBS92.json')['jobs'];assert run['id']==49041999232 and run['head_sha']==QUALIFIED and run['conclusion']=='success' and len(jobs)==4 and all(j['run_id']==49041999232 and j['head_sha']==QUALIFIED and j['conclusion']=='success' for j in jobs)
 images={};reports={};display=[];members=0
 for opt in ['O0','O2']:
  context='local-'+opt;images[context]={}
  for scenario in ['frozen','mixed']:
   for refinement in [1,2,4,8,16]:
    ar,prefix=(fine,'local-r16-'+opt+'/') if refinement==16 else (base,'local-'+opt+'/');folder=scenario+'-r'+str(refinement)
    for step in range(1,3*refinement+1):
     for kind in ['before','accepted','soil-before','soil-accepted','leaf-request','leaf-result']:
      name=folder+'/step'+str(step)+'-'+kind+'.bin';images[context][name]=ar.read(prefix+name)
 for aid,row in nm['original_artifacts'].items():
  a=row['original_artifact'];raw=native.read('original-http/'+aid+'.zip');assert len(raw)==a['size_in_bytes'] and 'sha256:'+H(raw)==a['digest'] and a['workflow_run']['head_sha']==QUALIFIED and a['workflow_run']['id']==49041999232
  z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None and {i.filename for i in z.infolist() if not i.is_dir()}==set(row['original_HTTP_members'])
  for name,m in row['original_HTTP_members'].items():body=z.read(name);assert len(body)==m['bytes'] and H(body)==m['sha256'];members+=1
  b=json.loads(z.read('model/BUILD.json'));context=b['input_context'];assert context not in images and b['actual_source']==QUALIFIED and b['all45_objects_fresh_current_compiler'] and not b['historical_compiler_product_ABI_reuse'] and not b['reused_objects'] and len(b['compiled_objects'])==45
  original=json.loads(z.read('PRODUCER_INDEPENDENT_READ92.json'));fresh=load(native,'fresh-independent-read/'+aid+'-FRESH_READ92.json');assert original['actual_reader']==fresh['actual_reader']==original['actual_producer']==QUALIFIED
  display.extend(checked_reports(original,fresh));control=json.loads(z.read('PRODUCER_READER_CONTROLS92.json'));assert control==load(native,'fresh-independent-read/'+aid+'-FRESH_CONTROLS92.json') and control['count']==9 and control['actual_original_input_inventory_unchanged']
  assert original['counts']['committed_intervals']==186 and original['counts']['local_cells']==372 and original['all_refinements_same_actual_integrated_exterior_forcing'];reports[context]=original['maxima']
  images[context]={name[len('model/'):]:z.read(name) for name in row['original_HTTP_members'] if name.startswith('model/') and name.endswith('.bin')}
 assert members==5344 and len(images)==6 and all(len(v)==1116 for v in images.values()) and len(display)==2
 pairs=exact=0;differences=[]
 for left,right in itertools.combinations(sorted(images),2):
  assert set(images[left])==set(images[right])
  for name,a in images[left].items():
   b=images[right][name];pairs+=1
   if a==b:exact+=1
   else:
    assert len(a)==len(b) and len(a)%8==0;aw=struct.unpack('<'+'Q'*(len(a)//8),a);bw=struct.unpack('<'+'Q'*(len(b)//8),b);differences.append((left,right,name,H(a),H(b),tuple(j for j,(x,y) in enumerate(zip(aw,bw)) if x!=y)))
 cmp=load(native,'audit/SIX_CONTEXT_NATIVE_IMAGE_COMPARISON92_V1.json');expected=[(r['left'],r['right'],r['name'],r['left_sha256'],r['right_sha256'],tuple(r['different_zero_based_word_offsets'])) for r in cmp['unequal_images']]
 assert pairs==16740 and exact==15366 and len(differences)==1374 and set(differences)==set(expected)
 typed=load(native,'audit/TYPED_NATIVE_DIFFERENCES92_V1.json');assert typed['source_level_cause']=='NOT_ESTABLISHED' and typed['no_original_or_fresh_numeric_word_modified'] and nm['original_failed_postread_full_report_equality_assertion_preserved']
 assert typed['maximum_measured_differences']['skin_liquid_kg_m2']==4.440892098500626e-16 and typed['maximum_measured_differences']['skin_T_C']==1.7763568394002505e-15 and typed['maximum_measured_differences']['soil_skin_exterior_energy_J_m2']==3.69598310390097e-12
 return dict(actual_native_model_source=QUALIFIED,actual_native_run=49041999232,native_selected_jobs_terminal_success=4,original_HTTP_members_read=members,native_counts=nm['counts'],local_new_joint_intervals=372,total_new_joint_intervals=1116,local_coherent_controls_refused=36,six_context_image_pairs=pairs,six_context_exact_image_pairs=exact,six_context_unequal_image_pairs=len(differences),original_serialized_differences_preserved_with_source_level_cause='NOT_ESTABLISHED',typed_actual_serialized_differences=typed['maximum_measured_differences'],original_and_fresh_normative_fields_exact=True,original_and_fresh_derived_log2_display_differences=display,original_postread_full_report_equality_assertion_failure_preserved=True,original_local_counter_and_theta_reader_failures_preserved=True,original_base_and_r16_model_periods_reexecuted=0,all_twelve_extra_refinement_final_surface_differences_reduced=True,native_physical_maxima=reports,qualified_proof_reused_under_literal_current_source_closure=True,closed_native_source_or_science_owners_executed=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,absolute_temporal_or_continuum_accuracy_certified=False)
