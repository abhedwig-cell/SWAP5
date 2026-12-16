"""Pure current readers over exact accepted105 and original finite-canopy bytes."""
import copy,hashlib,io,json,zipfile
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science102.evidence import LogicalPath
from tests.nomacro_science105.evidence import previous104,selected as selected105
from tests.nomacro_science106.classify import classify
from tests.nomacro_science106.ledger import audit

def previous105(pins):
 meta=RetainedArchive(pins['unchanged_science105_metadata_admission']);code=RetainedArchive(meta.manifest['code_admission_custody']);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['PR']==2080 and ca['M']==ma['P']=='c30162cc6b62084a2c97cd5d9c4c22927d729070' and ca['canonical_admitted'] is True and ca['hard_guard_observed_tool_chunk']=='e1c4ee' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 assert ma['PR']==2081 and ma['M']=='87b8c1b6bf2bac2a90e954a34ee7a72d27a77a1e' and ma['hard_guard_observed_tool_chunk']=='d52035' and not ma['sealed_code_or_science_owner_executed']
 reports=[];custody={}
 def commit(raw,sha,tree):assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==sha and raw.splitlines()[0]==('tree '+tree).encode()
 for actor in ['C','S','M']:
  raw=code.read(actor+'105.json');r=json.loads(raw);assert r['actual_head']==r['scope']['actual_head']==ca[actor] and r['actual_tree']==ca['actual_tree'];commit(code.read(actor+'_RAW_COMMIT105.bin'),ca[actor],ca['actual_tree'])
  assert json.loads(code.read(actor+'_CONTROLS105.json'))['count']==82
  report=copy.deepcopy(r);report.pop('actual_head');report['scope'].pop('actual_head');reports.append(report)
  raw_scope=meta.read('METADATA_'+actor+'_SCOPE105_V1.json');s=json.loads(raw_scope);assert s['actual_metadata_head']==ma[actor] and s['code_M']==ca['M'] and not s['sealed_code_or_science_owner_executed'] and s['all_other_source_application_input_evidence_and_closed_owners_literal']
  commit(meta.read('METADATA_'+actor+'_RAW_COMMIT105.bin'),ma[actor],ma['actual_tree']);assert json.loads(meta.read('METADATA_'+actor+'_CONTROLS105_V1.json'))['count']==10
  custody[actor]=dict(code_commit=ca[actor],metadata_commit=ma[actor],original_code_report_sha256=H(raw),original_metadata_scope_sha256=H(raw_scope),code_source_controls=82,metadata_controls=10)
 assert reports[0]==reports[1]==reports[2]
 assert ca['original_PR_HTTP_equals_genuine_S'] and ca['original_canonical_HTTP_equals_actual_M'] and ca['original105_operator_harness_failures_preserved']
 # These are pure actual-byte readers, not the sealed105 owner at a new HEAD.
 previous=previous104(code.manifest['scientific_custody']);current=selected105(code.manifest['scientific_custody']);actor=git('rev-parse','HEAD').decode().strip();assert current.pop('current_binding_rechecked_at')==actor
 assert current['native_four_qualified'] and current['independent_energy_controls']==42 and current['independent_private_controls']==24 and current['public_literal_file_comparisons']==396 and current['native_unequal_pairs']==16 and current['unequal_frame_pairs']==2560
 return dict(status='ACTUAL105_CODE_METADATA_SIGNATURES_ROLES_AND_UNCHANGED_CURRENT_PRIVATE_B1_ENERGY_PROOFS_REAUDITED',code_admission={k:ca[k] for k in ['PR','P','C','S','M','actual_tree','hard_guard_observed_tool_chunk','PR_selected_terminal_success','canonical_selected_terminal_success','canonical_admitted']},metadata_admission=ma,original_source_and_metadata_report_custody=custody,unchanged_current105_scientific_custody=code.manifest['scientific_custody'],unchanged_current105_six_context_private_and_energy_proofs_rechecked=True,unchanged105_independent_energy_controls=42,unchanged105_independent_private_controls=24,unchanged105_literal_public_file_comparisons=396,unchanged102_public_thermal_callback_words=previous['unchanged102_public_thermal_callback_words'],all_original_failure_censor_unequal_and_operator_roles_preserved=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False)

def selected(pins):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');a=RetainedArchive(pins['prefix106']);q=classify(LogicalPath(a.read,'first-original-read'));original=q.pop('actual_classifier_source');assert original==actor
 expected=copy.deepcopy(a.manifest['qualification']);producer=expected.pop('actual_classifier_source');assert q==expected,'Retained original prefix classification changed'
 p=pins['original_energy24'];raw=git('cat-file','blob',p['data']+':'+p['path']);assert H(raw)==p['sha256'];z=zipfile.ZipFile(io.BytesIO(raw));m=json.loads(z.read('MANIFEST.json'));fresh_contexts=active=inactive=members=0
 for aid in p['original_HTTPs']:
  logical='audit/'+str(aid)+'.zip';body=z.read(logical);assert H(body)==m['files'][logical]['sha256'];h=zipfile.ZipFile(io.BytesIO(body));assert h.testzip() is None
  index=json.loads(a.read('first-original-read/'+str(aid)+'-ORIGINAL_MEMBERS106.json'))
  for name,row in index.items():b=h.read(name);assert len(b)==row['bytes'] and H(b)==row['sha256'];members+=1
  profile=json.loads(h.read('RESULT.json'));opt=profile['optimization'];host='Windows' if any(n.endswith('energy24-donor.exe') for n in h.namelist()) else 'Ubuntu'
  for kind in ['full','cold']:
   name=host+'-'+opt+'-'+kind;path=LogicalPath(h.read,'native/'+kind+'/original');book=audit(path,keep=True);assert book==json.loads(a.read('first-original-read/'+name+'-BOOK106.json'));fresh_contexts+=1
   for control,role in q['controls'][name].items():
    if role['status']=='INTERPRETATION_REFUSED':
     try:audit(path,control)
     except AssertionError as e:assert json.loads(json.dumps(e.args[0]))==role['reason'];active+=1
     else:raise AssertionError(('Active control lost its original discrimination',name,control))
    else:
     assert role['status']=='NOT_APPLICABLE_ZERO_ORIGINAL_GROSS_RAIN' and role['scientific_PASS'] is False
     assert q['rain_activity'][name]['all_original_gross_rain_volumes_zero'];audit(path,control);inactive+=1
  def native(kind):
   with zipfile.ZipFile(io.BytesIO(h.read('native/'+kind+'/accepted-column-1-day-3.zip'))) as c:assert c.testzip() is None;return {n:c.read(n) for n in ['result.end','macro.bin']}
  assert native('full')==native('cold')
 assert (fresh_contexts,active,inactive,members)==(8,68,4,4140)
 q.update(status='CURRENT_READ_OF_ORIGINAL_FINITE_CANOPY_ALL_PREFIX_ENERGY_LIQUID_DIAGNOSTIC_AND_APPLICABLE_CONTROLS_PASS',original_classifier_source=producer,current_binding_rechecked_at=actor,fresh_original_sequences_reaudited=8,fresh_active_interpretation_refusals=68,fresh_zero_rain_NOT_APPLICABLE_roles=4,fresh_original_regular_members_read_and_hashed=4140,all_original_native_complete_own_cold_images_rechecked=True,old_closed_owners_executed=False)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');return q
