"""Read actual115 source and pure metadata signatures, never old owners."""
import hashlib,json
from tests.nomacro_science71.git_bytes import RetainedArchive
from tests.nomacro_science113.retained import member


def previous115(pins):
    code=RetainedArchive(pins['unchanged_science115_code_admission'])
    meta=RetainedArchive(pins['unchanged_science115_metadata_admission'])
    ca=code.manifest['actual_admission'];ma=meta.manifest['actual_metadata_actors']
    assert ca['PR']==2098 and ma['PR']==2099
    assert ca['M']==ma['P']=='cce828c59a7094e789a376410058038febfb4d9e'
    assert ma['M']=='b2a39589643e581fee8af048113ffa59264d406a'
    assert ca['hard_guard_observed_tool_chunk']=='3f2f8a' and ma['hard_guard_observed_tool_chunk']=='7a98c8'
    assert ca['canonical_admitted'] and ca['PR_selected_terminal_success']==11 and ca['canonical_selected_terminal_success']==4
    assert pins['unchanged_science115_metadata_admission']['hard_guard_observed_tool_chunk']==ma['hard_guard_observed_tool_chunk']
    assert pins['unchanged_science115_metadata_admission']['custody_pin_header_erratum']['actual_manifest_and_observed_guard']==ma['hard_guard_observed_tool_chunk']
    def commit(raw,sha,tree):
        assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==sha
        assert raw.splitlines()[0]==('tree '+tree).encode()
    for n in code.manifest['files']:code.read(n)
    for n in meta.manifest['files']:meta.read(n)
    source=[];metadata=[]
    for actor in ['C','S','M']:
        q=json.loads(code.read(actor+'115.json'))
        assert q['actual_head']==q['scope']['actual_head']==ca[actor] and q['actual_tree']==ca['actual_tree']
        commit(code.read(actor+'_RAW_COMMIT115.bin'),ca[actor],ca['actual_tree'])
        assert json.loads(code.read(actor+'_CONTROLS115.json'))['count']==364
        q.pop('actual_head');q['scope'].pop('actual_head');source.append(q)
        m=json.loads(member(meta,'METADATA_'+actor+'_SCOPE115_V1.json')[0])
        assert m['actual_metadata_head']==ma[actor] and m['actual_metadata_tree']==ma['actual_tree'] and m['code_M']==ca['M']
        assert not m['sealed_code_or_science_owner_executed'] and m['compiler_executions']==m['model_executions']==0
        assert json.loads(member(meta,'METADATA_'+actor+'_CONTROLS115_V1.json')[0])['count']==10
        commit(member(meta,'METADATA_'+actor+'_RAW_COMMIT115.bin')[0],ma[actor],ma['actual_tree'])
        m.pop('actual_metadata_head');metadata.append(m)
    assert source[0]==source[1]==source[2] and metadata[0]==metadata[1]==metadata[2]
    q=source[0];s=q['current_selected115']
    assert q['new_source_findings_qualified'] and not q['new_physical_model_selected']
    assert s['original']['actual_cause']['actual_last_ten_backtrack_Newton_heads_exact_reconstructed']==33
    assert s['current_strict']['independently_read_boundary_decompositions']==12 and s['current_strict']['full_period_censored']
    assert not q['whole_SWAP_energy_qualified'] and not q['production_default_B1_patch_selected'] and q['historical_scientific_equivalence']=='NOT_QUALIFIED'
    return dict(status='ACTUAL115_C_GENUINE_S_M_SOURCE_AND_PURE_METADATA_SIGNATURES_READ',
        code_admission={k:ca[k] for k in ['PR','P','C','S','M','actual_tree','hard_guard_observed_tool_chunk','PR_selected_terminal_success','canonical_selected_terminal_success']},
        metadata_admission=ma,source_controls_per_actor=364,metadata_controls_per_actor=10,
        actual_code_logical_members_read=len(code.manifest['files']),actual_metadata_fresh_members_read=len(meta.manifest['files']),
        original_reconstructed_heads=33,original_negative_boundary_decompositions=12,current_full_period_censored=True,
        actual_retained_canonical113=q['actual_retained_canonical113'],
        old_closed_owners_executed=False,old_owner_HEAD_projected=False,
        original_failure_censor_unequal_and_operator_roles_preserved=True,
        model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False)
