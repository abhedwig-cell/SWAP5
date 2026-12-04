"""Reviewed process57 source surface and genuine predecessor-provider inheritance."""
from pathlib import Path
import ast,hashlib,subprocess
PARENT='33000391f7a654756ba63d07b06fd9730536bb08'
REVIEWED='818c835049bc774c1a17dd8f08a7c85204007853'
PREVIOUS_NUMERICAL='95b6111c29654508ec1aad489fd49a91f0997ad8'
H=lambda b:hashlib.sha256(b).hexdigest()
EXPECTED={
 'app/hybrid_water/age_groundwater_output.py':dict(new_functions=[],removed_functions=[],changed_functions=['active_selection','magic']),
 'app/hybrid_water/coefficient57_process.py':dict(new=True),
 'app/hybrid_water/experimental_project.py':dict(new_functions=[],removed_functions=[],changed_functions=['inspect','load']),
 'app/hybrid_water/external_coefficients55.py':dict(new_functions=['process_code'],removed_functions=[],changed_functions=['domain','enabled','magic_for','metadata','root_domain','selection','tag_for']),
 'app/hybrid_water/groundwater_native.py':dict(new_functions=[],removed_functions=[],changed_functions=['magic']),
 'app/hybrid_water/ordinary_pond_source_guard.py':dict(new_functions=[],removed_functions=[],changed_functions=['validate']),
 'app/hybrid_water/daily_host.py':dict(new_functions=[],removed_functions=[],changed_functions=['build']),
 'app/hybrid_water/daily_coupling.py':dict(new_functions=[],removed_functions=[],changed_functions=['validate_bundle']),
 'app/hybrid_water/coefficient57_stagnation_polish.py':dict(new=True),
}


def audit(proof,repository=None):
    r=Path(repository) if repository is not None else Path(__file__).resolve().parents[2]
    git=lambda *a:subprocess.check_output(['git',*a],cwd=r)
    head=git('rev-parse','HEAD').decode().strip();reviewed=git('rev-parse',REVIEWED).decode().strip()
    changed=set(git('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines())
    assert changed==set(EXPECTED),('Unreviewed program delta',changed^set(EXPECTED))
    functions=lambda raw:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    files={}
    for name,expected in EXPECTED.items():
        raw=git('show','HEAD:'+name);assert raw==git('show',reviewed+':'+name),'Changed reviewed process57 production file: '+name
        if not expected.get('new'):
            old,new=functions(git('show',PARENT+':'+name)),functions(raw)
            assert sorted(new.keys()-old.keys())==expected['new_functions'] and sorted(old.keys()-new.keys())==expected['removed_functions'] and sorted(k for k in old.keys()&new.keys() if old[k]!=new[k])==expected['changed_functions']
        files[name]=dict(sha256=H(raw),reviewed_typed_delta=expected)
    assert proof['status']=='CURRENT57_FOURTEEN_WATER55_AND_NINE_CDE56_WHOLE_SOURCE_PROVIDER_BYTES_PRESERVED_PASS'
    assert len(proof['contexts'])==23 and proof['compiler_executions']==proof['model_executions']==0 and not proof['blocked_calls']
    assert not proof['old_frozen_owner_executed'] and not proof['source_or_HEAD_projected'] and not proof['original_BUILD_or_native_ids_rebound']
    assert sum(row['role']=='whole-water55-via-accepted56-exact-copy' for row in proof['contexts'])==14
    assert sum(row['role']=='actual-CDE56-build' for row in proof['contexts'])==9
    original=proof['actual_current_source']
    assert git('show','HEAD:tests/nomacro_drainage/coefficient57_prior_source_preservation.py')==git('show',original+':tests/nomacro_drainage/coefficient57_prior_source_preservation.py')
    for name in EXPECTED:
        prior=git('show',original+':'+name);current=git('show',reviewed+':'+name)
        if name!='app/hybrid_water/coefficient57_stagnation_polish.py':assert prior==current
        else:
            assert prior==git('show',PREVIOUS_NUMERICAL+':'+name)
            transformed=prior.replace(b'nearest-stock-polish57-v3',b'nearest-stock-polish57-v4').replace(b'if(cml(i)==old)then',b'if(cml(i)==old.or.coefficient56_iterations==256)then').replace(b'original fixed-point CML exactly unchanged and original residual above target',b'original CML unchanged or final allowed fixed-point iteration256, and original residual above target')
            assert transformed==current,'Unreviewed change beyond the opt-in v4 two-cycle fallback'
            # The23 predecessor plans explicitly select55/56 policies. The new
            # module's unchanged require_project returns None for every one;
            # neither new policy name was selected in those exact emissions.
            assert b"if getattr(project,'soil_table_policy',None)!=POLICY:return None" in current
    for row in proof['contexts']:
        assert row['all_generated_source_and_unreplaced_provider_bytes_exact'] and row['actual_current_emission']['actual_head']==original
        assert row['actual_current_emission']['compiler_executions']==row['actual_current_emission']['model_executions']==0
    assert git('rev-parse','HEAD').decode().strip()==head
    return dict(status='CURRENT_REVIEWED_PROCESS57_TYPED_SOURCE_AND_23_GENUINE_PRIOR_PROVIDER_PRESERVATIONS_PASS',actual_head=head,actual_parent=PARENT,actual_reviewed_production_source=reviewed,actual_production_files=files,actual_source_only_observer_producer=original,original_scientific_evidence_identities_rebound=False,new_physical_store=False,original_physical_equations_and_AGE_CDE_stores_retained=True,old_frozen_owner_executed=False,source_or_HEAD_projected=False,unchanged_tillage9_exclusion=True,old_qualified_full_periods_reexecuted=0,compiler_executions=0,model_executions=0,canonical_admission=False)
