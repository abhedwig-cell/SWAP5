"""Read immutable actual admissions and re-evaluate raw signed-root calorics."""
import io,itertools,json,zipfile
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science81.evidence import raw_commit
from tests.nomacro_science88.evidence import selected88
from tests.nomacro_science89.current_scope import BASE,QUALIFIED
from tests.nomacro_science89 import read_leaf89 as physical
from tests.nomacro_science89.negative_requests89 import validate_negatives

def load(a,n):return json.loads(a.read(n))
def pins():return json.loads(git('show','HEAD:integration/nomacro-science89/CURRENT_CUSTODY_V1.json'))

def canonical88():
 p=pins();code,meta=RetainedArchive(p['code88']),RetainedArchive(p['metadata88']);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['M']==ma['P']=='5383ab4bf08fdd839f006d11935e672d08a3a728' and ma['M']==BASE
 assert ca['hard_guard_observed_tool_chunk']=='e390fc' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 assert meta.manifest['hard_guard_observed_exit0_tool_chunk']=='68ad41' and meta.manifest['separate_later_merge_performed']
 reports=[];scopes=[]
 for label in ['C','S','M']:
  raw_commit(code.read(label+'_RAW_COMMIT88.bin'),ca[label],ca['actual_tree']);r=load(code,label+'88.json');assert r.pop('actual_head')==ca[label] and r['scope'].pop('actual_head')==ca[label];reports.append(r)
  raw_commit(meta.read('METADATA_'+label+'_RAW_COMMIT.bin'),ma[label],ma['actual_tree']);s=load(meta,'METADATA_'+label+'_SCOPE88_V1.json');assert s.pop('actual_metadata_head')==ma[label] and not s['sealed_code_or_science_owner_executed'];scopes.append(s)
 assert reports[0]==reports[1]==reports[2] and scopes[0]==scopes[1]==scopes[2]
 assert ca['whole_SWAP_energy_qualified'] is False and ca['historical_scientific_equivalence']=='NOT_QUALIFIED'
 return dict(actual_code_admission=ca,actual_metadata_admission=ma,original_C_genuineS_M_reports_and_raw_commits_read=True,unchanged_selected88_evidence=selected88(),old_closed_owners_executed=False,old_owner_HEAD_projected=False)

class OriginalDirectory:
 """Immutable archive adapter; no materialization or subprocess execution."""
 def __init__(self,read):self.read=read
 def __truediv__(self,name):return OriginalFile(self.read,name)
class OriginalFile:
 def __init__(self,read,name):self.read=read;self.name=name
 def read_bytes(self):return self.read(self.name)

def check_controls(c,reader):
 assert c['actual_reader']==reader and c['count']==len(c['refused'])==len(set(c['refused']))==34
 assert c['full_baseline_report_exact_after_controls'] and c['positive_reports_kept_in_memory'] and c['all_original_source_and_raw_bytes_unchanged']
 assert c['compiler_executions']==c['model_executions']==c['new_heat_periods']==c['excluded_pair_actual_selections']==0
 assert c['whole_SWAP_energy_qualified'] is c['whole_crop_energy_qualified'] is False

def physical_report(read,r):
 """Independent physical primitives at current source, not a closed HEAD owner."""
 b=json.loads(read('BUILD.json'));assert b['actual_source']==r['actual_producer']
 assert b['actual_compiles']==3 and b['actual_links']==b['actual_model_processes']==1 and b['actual_new_leaf_calls']==73 and b['actual_old_leaf_calls']==7 and b['new_soil_skin_heat_periods']==0
 assert H(read('cold_root_leaf89.exe'))==b['executable_sha256']
 for e in b['events']:
  assert e['returncode']==0
  for stream in ['stdout','stderr']:assert H(read(e['kind']+'.'+stream))==e[stream+'_sha256']
 bindings=json.loads(git('show',QUALIFIED+':tests/nomacro_science89/ROOT_PACKET_BINDINGS_V1.json'));context=r['input_context'];source=bindings['contexts'][context];raw=read('INPUT89.bin');assert H(raw)==r['original_input_sha256']==source['sha256']==b['input_sha256'] and raw==git('show',QUALIFIED+':'+source['path'])
 w=physical.words(raw);assert len(w)==76 and w[:4]==[0x533543524c303839,1,2,6]
 roots=physical.RetainedRoots89(context,bindings);maxima={};rows=[];cumulative={}
 for index in range(6):
  stem='case'+str(index+1);before=read(stem+'-before.bin');assert before==read(stem+'-after.bin')
  req=physical.request(before);res=physical.result(read(stem+'-result.bin'));leaf=physical.leaf_balance(req,res);case=roots.case(index)
  at=4+12*index;v=physical.rational(w[at+2:at+12]);assert w[at:at+2]==[case['binding']['scenario_id'],case['binding']['step']]
  assert v[:2]==case['root'] and v[4:6]==case['temp'] and v[7:]==list(map(physical.F,[.1,.01,15]))
  assert physical.rational(req['root'])==physical.rational(req['soil'])==v[2:4] and physical.rational(req['donor'])==v[4:6] and physical.rational(req['scalar'])[:4]==[v[7],v[8],v[9],v[6]]
  legacy=physical.words(read(stem+'-legacy.bin'));assert len(legacy)==11
  if any(t<0 for t in case['temp']):assert legacy==[1902,0,0,0,0]+[0]*6 and res['warm']==0
  else:assert legacy==res['leaf_words'] and res['warm']==1
  combined=physical.soil_leaf_balance(case,leaf,cumulative)
  for group in [leaf['maxima'],combined['maxima']]:
   for k,value in group.items():maxima[k]=max(maxima.get(k,physical.F(0)),value)
  rows.append(dict(scenario=case['binding']['scenario'],step=case['binding']['step'],actual_old_correct_domain_status=legacy[0],actual_new_legacy_warm_delegation=bool(res['warm']),original_root_mass_kg_m2=list(map(float,case['root'])),actual_root_donor_temperature_C=list(map(float,case['temp'])),original_before_sha256=H(case['before']),original_accepted_sha256=H(case['after']),**{k:v for k,v in combined.items() if k!='maxima'}))
 assert r['rows']==rows and r['maxima']=={k:float(v) for k,v in maxima.items()}
 assert r['negative_requests']==validate_negatives(OriginalDirectory(read))
 wb=read('warm-before.bin');assert wb==read('warm-after.bin');warm=physical.request(wb);wr=physical.result(read('warm-result.bin'));assert wr['warm']==1 and physical.words(read('warm-legacy.bin'))==wr['leaf_words'];physical.leaf_balance(warm,wr)
 assert r['counts']==dict(actual_root_leaf_cases=6,independent_soil_cells=12,actual_new_leaf_calls=73,actual_old_leaf_calls=7,actual_invalid_input_refusals=33,exact_direct_retry_images=33,exact_old_warm_result_preservation_pairs=1)
 for k in ['bounded_retained_soil_skin_stateless_leaf_composition_qualified','root_liquid_mass_and_signed_enthalpy_internal_once','all_original_source_and_raw_bytes_unchanged']:assert r[k] is True
 for k in ['persistent_joint_worker_qualified','whole_SWAP_energy_qualified','whole_crop_energy_qualified','production_B1_heat_defect_established','original_default_B1_heat_source_changed','universal_private_rollback_qualified','runtime_robustness_qualified']:assert r[k] is False
 assert r['historical_scientific_equivalence']=='NOT_QUALIFIED' and r['compiler_executions']==r['model_executions']==r['new_heat_periods']==r['excluded_pair_actual_selections']==0
 return dict(input_context=context,maxima=r['maxima'],counts=r['counts'])

def selected89():
 p=pins();local,native=[RetainedArchive(p[k]) for k in ['local89','native89']]
 for a in [local,native]:
  for name in a.manifest['files']:a.read(name)
 reports=[]
 for opt in ['O0','O2']:
  r=load(local,'audit/LOCAL_'+opt+'_READ89_V1.json');assert r['actual_producer']=='4690deb06c0070f77fee619174f739eb200b3064' and r['actual_reader']=='2f471732ed73560e0e4b75d1e1e944d4324631e9'
  check_controls(load(local,'audit/LOCAL_'+opt+'_CONTROLS89_V1.json'),'f96c23205e70f743e1591ebb13cb13e062ce9521')
  reports.append(physical_report(lambda n:local.read('local-'+opt+'/'+n),r))
 mf=native.manifest;assert mf['actual_run']==49014027210 and mf['actual_producer']==mf['actual_independent_reader']==QUALIFIED and mf['selected_jobs_terminal_success']==4
 assert mf['counts']==dict(actual_compiles=12,actual_links=4,actual_leaf_fixture_processes=4,actual_new_leaf_calls=292,actual_old_warm_leaf_calls=28,actual_root_leaf_cases=24,independent_soil_cells=48,actual_invalid_input_refusals=132,exact_direct_retry_images=132,exact_old_warm_result_preservation_pairs=4,coherent_reader_corruptions_refused=136,new_soil_skin_heat_periods=0)
 run=load(native,'audit/ORIGINAL_RUN89.json');jobs=load(native,'audit/ORIGINAL_JOBS89.json');arts=load(native,'audit/ORIGINAL_ARTIFACTS89.json')
 assert run['head_sha']==QUALIFIED and run['id']==49014027210 and run['conclusion']=='success'
 assert len(jobs['jobs'])==len(arts['artifacts'])==4 and all(j['head_sha']==QUALIFIED and j['run_id']==49014027210 and j['conclusion']=='success' for j in jobs['jobs'])
 models=json.loads(git('show',QUALIFIED+':tests/nomacro_science89/SELECT_NATIVE89.json'))['source_sha256'];assert len(models)==3 and {p:H(v) for p,v in blobs('HEAD',models).items()}==models
 packages={};members=0
 for a in arts['artifacts']:
  aid=a['id'];raw=native.read('original-http/'+str(aid)+'.zip');assert len(raw)==a['size_in_bytes'] and 'sha256:'+H(raw)==a['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;packages[aid]=z
  for name,row in mf['original_HTTP_members'][str(aid)].items():body=z.read(name);assert len(body)==row['bytes'] and H(body)==row['sha256'];members+=1
  r=json.loads(z.read('PRODUCER_INDEPENDENT_READ89.json'));assert r==load(native,'fresh-independent-read/'+str(aid)+'-FRESH_READ89.json') and r['actual_reader']==r['actual_producer']==QUALIFIED
  reports.append(physical_report(z.read,r));c=json.loads(z.read('PRODUCER_READER_CONTROLS89.json'));assert c==load(native,'fresh-independent-read/'+str(aid)+'-FRESH_CONTROLS89.json');check_controls(c,QUALIFIED)
  b=json.loads(z.read('BUILD.json'));assert b['source_sha256']==models and b['actual_source']==QUALIFIED and b['all_three_objects_fresh_current_compiler'] and b['no_compiler_product_ABI_reuse'] and b['compiler_identity_queries']
 assert members==720
 fresh=load(native,'audit/FOUR_NATIVE_FRESH_READ89_V1.json');pairs=fresh['comparisons'];assert len(pairs)==966 and fresh['exact_binary_image_pair_comparisons']==966
 assert len({(v['left'],v['right'],v['path']) for v in pairs})==966
 expected={(a,b,n) for a,b in itertools.combinations(packages,2) for n in packages[a].namelist() if n.endswith('.bin')};assert expected=={(v['left'],v['right'],v['path']) for v in pairs}
 for pair in pairs:
  a,b=[packages[pair[k]].read(pair['path']) for k in ['left','right']];assert a==b and pair['exact'] and not pair['different_zero_based_word_offsets'] and H(a)==pair['left_sha256']==pair['right_sha256']
 return dict(actual_native_source=QUALIFIED,actual_native_run=49014027210,selected_native_jobs_terminal_success=4,original_HTTP_members_read=720,full_binary_image_pair_comparisons=966,exact_binary_image_pair_comparisons=966,native_counts=mf['counts'],local_reader_controls_refused=68,native_reader_controls_refused=136,reports=reports,bounded_retained_soil_skin_stateless_leaf_composition_qualified=True,persistent_joint_worker_qualified=False,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False)
