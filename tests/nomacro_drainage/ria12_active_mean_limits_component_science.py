"""Read real original/corrected operator sources, raw outcomes and binary hashes."""
import hashlib,json,re,sys
from decimal import Decimal
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'app/hybrid_water'))
import ria12_active_mean_limits as limits
SHA=lambda b:hashlib.sha256(b).hexdigest()


def observe(store,prefix,opt,provider_get,prepared_raw):
    raw=store.get(prefix+'/RESULT.json');q=json.loads(raw)
    assert q['status']=='ACTUAL_COMMITTED_ACTIVE_RIA_ZERO_MEAN_LIMITS_COMPONENT_PASS_NOT_RUNTIME_ADMITTED'
    assert q['optimization']==opt and q['model_executions']==q['model_days']==0
    assert q['original_oracle_is_current_platform_SDK_not_Windows_ABI'] is True
    assert q['new_physical_state'] is q['native_codec_changed'] is q['original_K_or_pressure_floored'] is False
    prepared=json.loads(prepared_raw)
    assert SHA(prepared_raw)==q['actual_original_PREPARED_sha256']
    assert q['actual_toolchain']==prepared['toolchain']
    closure=q['original_object_closure'];assert closure and len({v['name'] for v in closure})==len(closure)
    for item in closure:
        assert '/' not in item['name'] and '\\' not in item['name'] and item['name'].endswith('.o')
        assert SHA(provider_get('swap-obj/'+item['name']))==item['sha256']
    assert SHA(provider_get('ttutil-obj/libttutil.a'))==prepared['provider_files']['build/ttutil-obj/libttutil.a']
    sources={name:store.get(prefix+'/'+name) for name in ['ria12_active_mean_limits.py','ria12_active_mean_limits_component.py','ria12_active_mean_limits_probe.f90','original_functions.f90','functions.f90','original_internal_dkmean.f90','mean_limits_probe.f90','original_mean_probe.f90']}
    fields={'actual_production_helper_sha256':'ria12_active_mean_limits.py','actual_controller_sha256':'ria12_active_mean_limits_component.py','actual_template_sha256':'ria12_active_mean_limits_probe.f90','original_functions_sha256':'original_functions.f90','actual_functions_sha256':'functions.f90','original_internal_dkmean_body_sha256':'original_internal_dkmean.f90','actual_generated_driver_sha256':'mean_limits_probe.f90','actual_original_driver_sha256':'original_mean_probe.f90'}
    for field,name in fields.items():assert SHA(sources[name])==q[field]
    for name in ['ria12_active_mean_limits.py']:
        assert sources[name].replace(b'\r\n',b'\n')==(R/'app/hybrid_water'/name).read_bytes().replace(b'\r\n',b'\n')
    for name in ['ria12_active_mean_limits_component.py','ria12_active_mean_limits_probe.f90']:
        assert sources[name].replace(b'\r\n',b'\n')==(R/'tests/nomacro_drainage'/name).read_bytes().replace(b'\r\n',b'\n')
    assert sources['functions.f90']==limits.render_functions(sources['original_functions.f90'])
    assert sources['original_functions.f90']==provider_get('swap-selected/functions.f90')
    body=sources['original_internal_dkmean.f90'];assert SHA(body.replace(b'\r\n',b'\n'))=='5ae0984846cd1bdf902cd06efdb734006e042e55fa3a4047b52ffa1858186168'
    template=sources['ria12_active_mean_limits_probe.f90'].replace(b'\r\n',b'\n');marker=b'! INSERT_EXACT_PRODUCTION_MEAN_PROCEDURES\n'
    assert template.count(marker)==1 and sources['mean_limits_probe.f90']==template.replace(marker,limits.CHAIN.encode()+body,1)
    original=template.replace(marker,body,1)
    original=original.replace(b'ria12_mean_chain(1d0,method,k1,k2,z1,z2)',b'dkmean(method,k1,k2,z1,z2)')
    for prefactor in [b'0d0',b'1d0']:original=original.replace(b'ria12_mean_chain('+prefactor+b',method,k1,k2,1d0,2d0)',b'dkmean(method,k1,k2,1d0,2d0)')
    assert original==sources['original_mean_probe.f90'] and b'ria12_mean_chain' not in original
    compiler_labels=['compile-actual-functions','compile-actual-caller','compile-original-caller','link-actual-caller','link-original-platform-caller']
    assert len(q['compiler'])==len(compiler_labels)
    for record,label in zip(q['compiler'],compiler_labels):
        assert record['returncode']==0 and '-'+opt in record['command']
        assert '-ffpe-trap=invalid,zero,overflow' in record['command'] and '-ffp-contract=off' in record['command']
        for kind in ['stdout','stderr']:assert SHA(store.get(prefix+'/'+label+'.'+kind))==record[kind+'_sha256']
    labels=['actual-original-platform-positive-values',*[f'actual-original-platform-zero-K-{i}' for i in range(2,7)],'actual-positive-original-values',*[f'actual-zero-K-{i}' for i in range(2,7)],'actual-undefined-geometric-bare-tangent']
    assert len(q['native'])==len(labels)==13
    outcomes={}
    for record,label in zip(q['native'],labels):
        streams={kind:store.get(prefix+'/'+label+'.'+kind) for kind in ['stdout','stderr']}
        for kind,value in streams.items():assert SHA(value)==record[kind+'_sha256']
        outcomes[label]=(record,streams)
    old=outcomes['actual-original-platform-positive-values'];new=outcomes['actual-positive-original-values']
    assert old[0]['returncode']==new[0]['returncode']==0 and not old[1]['stderr'] and not new[1]['stderr']
    assert old[1]['stdout']==new[1]['stdout']
    assert len(old[1]['stdout'].splitlines())==48 and all(v.startswith(b'ACTUAL_ORIGINAL_HYDRAULIC ') for v in old[1]['stdout'].splitlines())
    for i in range(2,7):
        old=outcomes[f'actual-original-platform-zero-K-{i}'];new=outcomes[f'actual-zero-K-{i}']
        assert old[0]['returncode']!=0 and old[1]['stderr']
        assert new[0]['returncode']==0 and not new[1]['stderr']
        values=[Decimal(row.split()[-1].decode()) for row in new[1]['stdout'].splitlines() if row.startswith((b'ACTIVE_RIA_ZERO_K_MEAN_VALUE ',b'ACTIVE_RIA_ZERO_K_DERIVATIVE_VALUE '))]
        assert values==[Decimal(0),Decimal(0)]
    undefined=outcomes['actual-undefined-geometric-bare-tangent']
    assert undefined[0]['returncode']!=0 and undefined[1]['stderr']
    assert b'ACTIVE_RIA_ZERO_K_MEAN_QUERY' in undefined[1]['stdout']
    for stem,field in [('active_mean_limits','actual_executable_sha256'),('original_mean_interfaces','actual_original_oracle_executable_sha256')]:
        names=[prefix+'/'+stem+ending for ending in ['', '.exe'] if prefix+'/'+stem+ending in store.names]
        assert len(names)==1 and SHA(store.get(names[0]))==q[field]
    assert q['original_positive_operator_rows_exact']==48 and q['original_platform_zero_K_interface_refusals']==5
    assert q['actual_dry_mean_value_and_composite_head_derivative_cases']==5 and q['undefined_bare_geometric_tangent_refusals']==1
    return dict(status='ACTUAL_CURRENT_AND_SAME_PLATFORM_ORIGINAL_OPERATOR_BYTES_AND_RAW_OUTCOMES_PASS',actual_original_record_sha256=SHA(raw),actual_producer=q['actual_source'],optimization=opt,positive_original_rows_exact=48,original_zero_interface_refusals=5,corrected_zero_mean_cases=5,undefined_bare_geometric_tangent_refusals=1,actual_toolchain=q['actual_toolchain'],exact_original_object_closure_members=len(closure),original_K_or_pressure_floored=False,model_executions=0,compiler_executions=0)
