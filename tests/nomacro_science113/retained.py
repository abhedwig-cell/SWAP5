"""Pure actual112 admission signatures and explicit retained member locators."""
import hashlib,json
from functools import lru_cache
from tests.nomacro_science71.git_bytes import RetainedArchive,H

@lru_cache(maxsize=12)
def archive(data,path,sha):return RetainedArchive(dict(data=data,path=path,sha256=sha))
def ar(pin):return archive(pin['data'],pin['path'],pin['sha256'])
def member(a,name):
 if name in a.manifest['files']:return a.read(name),dict(retained=a.pin,logical=name,locator=a.manifest['files'][name])
 row=a.manifest['reused_prior_audit_member_locators'][name];p=row['pin'];body,locator=member(ar(p),row['logical']);assert len(body)==row['bytes'] and H(body)==row['sha256'];return body,dict(retained=a.pin,logical=name,external=row,original=locator)

def actual112(pin):
 meta=ar(pin);code=ar(meta.manifest['code_admission_custody']);ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors'];assert ca['PR']==2094 and ca['M']==ma['P']=='d12f68c1efdcb3ddfefcf444ebc65560da24ae75' and ma['PR']==2095 and ma['M']=='a7b77d0226bf5212a91c66202d5d02c44e39394e'
 assert ca['hard_guard_observed_tool_chunk']=='78658e' and ma['hard_guard_observed_tool_chunk']=='b78918' and ca['canonical_admitted'] is True and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
 def commit(raw,sha,tree):assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==sha and raw.splitlines()[0]==('tree '+tree).encode()
 reports=[]
 for actor in ['C','S','M']:
  q=json.loads(code.read(actor+'112.json'));assert q['actual_head']==q['scope']['actual_head']==ca[actor] and q['actual_tree']==ca['actual_tree'];commit(code.read(actor+'_RAW_COMMIT112.bin'),ca[actor],ca['actual_tree']);assert json.loads(code.read(actor+'_CONTROLS112.json'))['count']==309;q.pop('actual_head');q['scope'].pop('actual_head');reports.append(q)
  m=json.loads(member(meta,'METADATA_'+actor+'_SCOPE112_V1.json')[0]);assert m['actual_metadata_head']==ma[actor] and m['actual_metadata_tree']==ma['actual_tree'] and m['code_M']==ca['M'] and not m['sealed_code_or_science_owner_executed'];assert json.loads(member(meta,'METADATA_'+actor+'_CONTROLS112_V1.json')[0])['count']==10;commit(member(meta,'METADATA_'+actor+'_RAW_COMMIT112.bin')[0],ma[actor],ma['actual_tree'])
 assert reports[0]==reports[1]==reports[2] and ca['original_PR_HTTP_equals_genuine_S'] and ca['original_canonical_HTTP_equals_actual_M'];q=reports[0];s=q['current_selected112'];assert len(s['contexts'])==6 and s['actual_selected_thermal_prefixes']==25172 and s['actual_selected_export_prefixes']==36 and s['actual_private_managed_refusals']==24 and s['actual_invalid_private_import_refusals']==36 and s['actual_native_omitted_restore_reader_controls']==4
 assert q['current_explicit112_E26_runtime_qualified'] and q['strict_private_explicit112_E26_B1_rollback_qualified'] and not q['production_default_B1_patch_selected'] and not q['whole_SWAP_energy_qualified'] and q['historical_scientific_equivalence']=='NOT_QUALIFIED'
 return dict(status='ACTUAL112_C_GENUINE_S_M_CODE_AND_PURE_METADATA_SIGNATURES_READ_NO_SEALED_OWNER_EXECUTION',code_admission={k:ca[k] for k in ['PR','P','C','S','M','actual_tree','hard_guard_observed_tool_chunk','PR_selected_terminal_success','canonical_selected_terminal_success']},metadata_admission=ma,source_controls_per_actor=309,metadata_controls_per_actor=10,original112_qualified_profiles=6,original112_selected_thermal_prefixes=25172,original112_selected_export_prefixes=36,original112_private_managed_refusals=24,original112_invalid_private_import_refusals=36,original112_strict_equal_files=128,original112_strict_unequal_files=64,actual_retained_prior111=q['actual_retained_canonical111'],original_manufactured_failure_censor_NA_unequal_and_operator_roles_preserved=True,old_closed_owners_executed=False,old_owner_HEAD_projected=False,model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False)
