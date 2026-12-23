"""Read actual sealed111 signatures and science under literal dependency inheritance."""
import hashlib,io,json,zipfile
from decimal import Decimal as D
from tests.nomacro_science71.git_bytes import RetainedArchive,H
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science112.inspect import binding,public,rollback,same
from tests.nomacro_science112.fresh_native import inspect as inspect_native
from tests.nomacro_science112.strict_native import compare

def previous111(pin):
 meta=RetainedArchive(pin);code=RetainedArchive(meta.manifest['code_admission_custody']);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
 assert ca['PR']==2092 and ca['M']==ma['P']=='90d259a9dc2e095788b21e6941351e1f87339557' and ma['M']=='1da6c7aa5702ef5db1931b9540a028dfb9dd4f12' and ma['PR']==2093 and ca['canonical_admitted'] is True
 assert ca['hard_guard_observed_tool_chunk']=='f2eddb' and ma['hard_guard_observed_tool_chunk']=='5477eb' and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 reports=[]
 def commit(raw,sha,tree):assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==sha and raw.splitlines()[0]==('tree '+tree).encode()
 for actor in ['C','S','M']:
  r=json.loads(code.read(actor+'111.json'));assert r['actual_head']==r['scope']['actual_head']==ca[actor] and r['actual_tree']==ca['actual_tree'];commit(code.read(actor+'_RAW_COMMIT111.bin'),ca[actor],ca['actual_tree']);assert json.loads(code.read(actor+'_CONTROLS111.json'))['count']==255
  r.pop('actual_head');r['scope'].pop('actual_head');reports.append(r)
  m=json.loads(meta.read('METADATA_'+actor+'_SCOPE111_V1.json'));assert m['actual_metadata_head']==ma[actor] and m['code_M']==ca['M'] and not m['sealed_code_or_science_owner_executed'];assert json.loads(meta.read('METADATA_'+actor+'_CONTROLS111_V1.json'))['count']==10;commit(meta.read('METADATA_'+actor+'_RAW_COMMIT111.bin'),ma[actor],ma['actual_tree'])
 assert reports[0]==reports[1]==reports[2] and ca['original_PR_HTTP_equals_genuine_S'] and ca['original_canonical_HTTP_equals_actual_M']
 s=reports[0]['current_selected111'];assert len(s['contexts'])==24 and s['actual_thermal_prefixes']==16972 and s['actual_completed_export_prefixes']==24 and s['active_interpretation_refusals']==80 and s['zero_export_NOT_APPLICABLE_nonPASS']==16
 prior=reports[0]['actual_retained_canonical110'];assert prior['source_controls_per_actor']==119 and prior['metadata_controls_per_actor']==10 and prior['original110_warm_profiles']==18 and prior['original110_selected_prefixes']==26734 and prior['original110_real_private_refusals']==54
 assert not reports[0]['whole_SWAP_energy_qualified'] and reports[0]['historical_scientific_equivalence']=='NOT_QUALIFIED' and not reports[0]['production_default_B1_patch_selected'] and not reports[0]['universal_private_rollback_qualified'] and not reports[0]['strict_private_E26_B1_rollback_qualified']
 return dict(status='ACTUAL111_CODE_METADATA_SIGNATURES_AND_IMMUTABLE_LITERAL_DEPENDENCY_INHERITANCE',code_admission={k:ca[k] for k in ['PR','P','C','S','M','actual_tree','hard_guard_observed_tool_chunk','PR_selected_terminal_success','canonical_selected_terminal_success']},metadata_admission=ma,source_controls_per_actor=255,metadata_controls_per_actor=10,original111_thermal_prefixes=16972,original111_completed_exports=24,original111_active_interpretation_refusals=80,original111_zero_export_NOT_APPLICABLE_nonPASS=16,actual_retained_prior110=prior,original_unequal_signed_zero_failure_censor_negative_and_operator_roles_unchanged=True,source_level_cause='NOT_ESTABLISHED',universal_cross_host_bitwise_qualified=False,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False)

def selected(pins):
 audit=Archive(pins['qualified112_audit']);local=Archive(pins['local112']);before=json.loads(audit.read('audit/INDEPENDENT_RETAINED_LOCAL112_V2.json'));original=json.loads(audit.read('audit/INDEPENDENT_ORIGINAL_NATIVE112_V1.json'));contexts={};readers={};native_archives=[]
 for opt in ['O0','O2']:
  q=dict(binding=binding(local.read,'local/'+opt+'/build','input-cache',opt),public=public(local.read,'local/'+opt+'/public'),rollback=rollback(local.read,'local/'+opt+'/rollback'));assert same(q,before['contexts'][opt]);contexts['Local16.2-'+opt]=q;readers['Local16.2-'+opt]=lambda n,opt=opt:local.read('local/'+opt+'/public/'+n)
 for host in ['Windows','Ubuntu']:
  pin=pins['native112_'+host.lower()];a=Archive(pin);aid=str(pin['original_artifact_id']);body=a.read('original-http/'+aid+'.zip');assert H(body)==pin['original_HTTP_sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;native_archives.append(z);index=json.loads(a.read('original-http/'+aid+'-MEMBERS.json'))
  for name,row in index.items():raw=z.read(name);assert len(raw)==row['bytes'] and H(raw)==row['sha256']
  run=json.loads(a.read('original-http/actions_runs_49189840869.json'));jobs=json.loads(a.read('original-http/actions_runs_49189840869_jobs_per_page=100.json'));api=json.loads(a.read('original-http/actions_artifacts_'+aid+'.json'));head='776ef25a32cd73ab85076f14642e3492b833bbd3';assert run['id']==49189840869 and run['head_sha']==head and run['event']=='push' and run['head_branch']=='codex/nomacro-science112-export-private-interface' and run['conclusion']=='success' and run['status']=='completed'
  assert jobs['total_count']==len(jobs['jobs'])==2 and all(j['head_sha']==head and j['conclusion']=='success' for j in jobs['jobs']);assert api['id']==int(aid) and api['workflow_run']['head_sha']==head and api['workflow_run']['id']==49189840869 and api['digest']=='sha256:'+H(body)
  fresh=inspect_native(z.read,head);assert same(fresh,original['hosts'][host])
  for opt in ['O0','O2']:contexts[host+'15.2-'+opt]=fresh['contexts'][opt];readers[host+'15.2-'+opt]=lambda n,opt=opt,z=z:z.read(opt+'/public/'+n)
 strict_before=json.loads(audit.read('audit/STRICT_SIX_COMPILER_PROFILES112_V1.json'));strict={}
 for label,row in strict_before['pairs'].items():
  actual=compare(readers[row['left']],readers[row['right']],row['left'],row['right']);assert same(actual,row);strict[label]=dict(strict_equal_files=actual['strict_equal_files'],strict_unequal_files=actual['strict_unequal_files'])
 prefixes=sum(q['public']['selected_thermal_prefixes'] for q in contexts.values());exports=sum(q['public']['selected_export_prefixes'] for q in contexts.values());assert len(contexts)==6 and prefixes==25172 and exports==36
 private=sum(q['rollback']['ordinary_post_B1_private_refusals']+q['rollback']['additional_pending_post_B1_private_refusals'] for q in contexts.values());invalid=sum(q['rollback']['invalid_private_import_refusals'] for q in contexts.values());equal=sum(q['strict_equal_files'] for q in strict.values());unequal=sum(q['strict_unequal_files'] for q in strict.values());maximum=max(D(v['maximum_prefix_J_cm2']) for q in contexts.values() for k,v in q['public']['contexts'].items() if '/selected/' in k);assert (private,invalid,equal,unequal)==(24,36,128,64) and maximum<D('1e-9')
 return dict(status='SIX_PROFILE_CURRENT_E26_PUBLIC_ENERGY_PRIVATE_B1_EXPORT_OWNER_OLD_CALLER_COLD_AND_PENDING_WITNESS_RECOMPUTED_FROM_ACTUAL_GIT_BYTES',contexts=contexts,actual_selected_thermal_prefixes=prefixes,actual_selected_export_prefixes=exports,actual_private_managed_refusals=private,actual_invalid_private_import_refusals=invalid,actual_native_omitted_restore_reader_controls=4,maximum_absolute_declared_energy_prefix_J_cm2=str(maximum),fixed_energy_gate_J_cm2='1e-9',strict_native=strict,strict_compared_files=equal+unequal,strict_equal_files=equal,strict_unequal_files=unequal,source_level_cause='NOT_ESTABLISHED',universal_cross_host_bitwise_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',original_E26_periods_reexecuted=0,model_executions=0,compiler_executions=0)
