"""Per-host actual M8 source emission: no cross-platform object-hash inheritance."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

R=Path(__file__).resolve().parents[2]
BASE='1c3badbffccf662873522a744f0a3b58d6bc7416'
OWNER='app/hybrid_water/daily_host.py'
H=lambda b:hashlib.sha256(b).hexdigest()


NORMALIZED13_PRODUCTION = {
    'app/hybrid_water/macro_project.py',
    'app/hybrid_water/macro_season13.f90',
    'app/hybrid_water/macro_season13.py',
    'app/hybrid_water/macro_season13_build.py',
    'src/adapter/mod_fmr_project_sources.f90',
    'tools/solute/run_water.py',
}
COMPACT14_PRODUCTION = {'app/hybrid_water/compact_module_state14.py','app/hybrid_water/private_process_state10.py'}
ARCH15_PRODUCTION = {
    'src/runtime/mod_fmr_parallel_worker_pool.f90',
    'src/runtime/mod_fmr_parallel_root_uptake_pool.f90',
    'src/runtime/mod_fmr_parallel_pool_publication.f90',
    'src/adapter/mod_wofost_crop_native_codec.f90',
    'src/adapter/mod_crop_soil_n_joint_restart_file.f90',
}
ARCH16_PRODUCTION = {'app/hybrid_water/daily_host.py','app/hybrid_water/private_process_state10.py','tools/solute/run_water.py'}
ARCH18_PRODUCTION = {
    'app/hybrid_water/biology_native14.py',
    'app/hybrid_water/macro_biology14.f90',
    'app/hybrid_water/macro_biology14.py',
    'app/hybrid_water/macro_biology14_build.py',
    'src/adapter/mod_fmr_macro_biology14_application.f90',
    'src/adapter/mod_fmr_project_sources.f90',
    'src/process/macropore/mod_macropore_hydraulic_wall_exchange.f90',
    'src/process/macropore/mod_macropore_hydraulic_wall_rates.f90',
    'src/process/macropore/mod_ppa_wu05a6_sorptivity_rate.f90',
    'src/runtime/mod_macropore_single_column_runtime.f90',
    'src/runtime/mod_ppa_wu05a16_inner_macropore_provider.f90',
    'tools/solute/run_water.py',
}


def require_emission_scope(changed):
    # The original M8 emission comparison below remains literal on the actual
    # provider. Only this finite ARCH15 successor is added; the live flat guard
    # binds every literal canonical entry and exact reviewed exception body.
    if changed == [OWNER]:
        return {'role': 'ORIGINAL_SEASON11_OWNER_ONLY'}
    expected={OWNER}|NORMALIZED13_PRODUCTION|COMPACT14_PRODUCTION|ARCH15_PRODUCTION
    biology_scope = changed == sorted(expected | ARCH18_PRODUCTION)
    if biology_scope:
        expected |= ARCH18_PRODUCTION
    assert changed==sorted(expected),changed
    from verify_scope import check
    closed = check()
    method=closed['proof_method']
    if biology_scope:
        assert method == 'literal_canonical16_tree_plus_exact18_postimage'
        assert ARCH18_PRODUCTION <= set(closed['changed18_paths']) | set(closed['new18_paths'])
        return {'role': 'EXACT_ARCH18_LITERAL_GUARDED_SUCCESSOR', 'closed_source': closed,
                'added_paths': sorted(expected-{OWNER}), 'historical_inverse_reexecuted': False,
                'literal_emitted_source_object_flag_module_library_checks_unchanged': True}
    assert method in ('literal_canonical_tree_plus_exact15_postimage','literal_candidate15_tree_plus_exact16_postimage')
    assert closed['historical_inverse_reexecuted'] is False
    if method=='literal_candidate15_tree_plus_exact16_postimage':
        assert ARCH16_PRODUCTION<=set(closed['changed16_paths'])
        assert closed['dependency_candidate']=='4bbb3962eca3918bc0ace509a92831c52436ee42'
        assert closed['dependency_canonical_admission_claim']is False
    return {'role': 'EXACT_ARCH16_LITERAL_GUARDED_SUCCESSOR'if method=='literal_candidate15_tree_plus_exact16_postimage'else'EXACT_ARCH15_LITERAL_GUARDED_SUCCESSOR',
            'closed_source': closed, 'added_paths': sorted(expected-{OWNER}),
            'historical_inverse_reexecuted': False,
            'literal_emitted_source_object_flag_module_library_checks_unchanged': True}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('provider','bundle','case','output','source-cache'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--opt',choices=('O0','O2'),required=True)
    a=p.parse_args();a.output.mkdir();a.source_cache.mkdir(parents=True,exist_ok=True)
    sys.path.insert(0,str(R/'app/hybrid_water'))
    from experimental_project import load,inspect
    from implicit_groundwater_state import enabled as implicit_groundwater
    from verify_scope import require_commit
    require_commit(BASE)
    raw=subprocess.check_output(['git','show',BASE+':'+OWNER],cwd=R)
    path=a.source_cache/'baseline_daily_host11.py'
    if path.exists():assert path.read_bytes()==raw
    else:path.write_bytes(raw)
    provenance=dict(retained_ref=BASE,path=OWNER,git_blob=subprocess.check_output(['git','rev-parse',BASE+':'+OWNER],cwd=R,text=True).strip(),
                    sha256=H(raw),materialized=str(path),decoding='Exact Git blob bytes; ROOT/APP explicitly rebound to byte-preserved current dependencies')
    (a.source_cache/'SOURCE_MATERIALIZATION11.json').write_text(json.dumps(provenance,indent=2)+'\n')
    spec=importlib.util.spec_from_file_location('baseline_host11',path);module=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=module;spec.loader.exec_module(module)
    module.ROOT=R;module.APP=R/'app/hybrid_water'
    project=load(a.case,original_output=True)
    current=json.loads((a.bundle/'BUILD.json').read_text())['identity']
    retry=project.solute or project.age or implicit_groundwater(project) or inspect(project.input_directory)['boundary']['SWBOTB']!=1
    emitted=module.build(a.provider,a.output,budget_retry=retry,runtime_checkpoint=True,project=project,
                         kernel_opt=a.opt,donor_opt=a.opt,source_only=True,
                         private_state_policy=current.get('private_process_state10',{}).get('policy'))
    assert emitted['compiler_executions']==emitted['model_executions']==0
    assert emitted['actual_generator_sha256']==H(raw)
    mapping={'generated':'donor_generated','donor_flags':'donor_flags','unchanged_donor_objects':'donor_objects',
             'donor_modules':'donor_modules','ttutil_modules':'ttutil_modules','ttutil_library':'ttutil_library'}
    assert all(emitted[k]==current[v] for k,v in mapping.items())
    changed=subprocess.check_output(['git','diff','--name-only',BASE,'HEAD','--','app/','src/','tools/solute/run_water.py'],cwd=R,text=True).splitlines()
    dependency_scope=require_emission_scope(changed)
    result=dict(status='ACTUAL_M8_EMITTED_COMPILE_INPUTS_LITERAL_NOT_MODEL_PASS',source=provenance,
                emitted=emitted,current_BUILD_sha256=H((a.bundle/'BUILD.json').read_bytes()),fields=list(mapping),
                actual_changed_production_paths=changed,dependency_scope=dependency_scope,compiler_executions=0,model_executions=0,
                scope='Eligibility on this actual provider/compiler platform. No Windows/Linux object identity or new seasonal PASS inferred.')
    (a.output/'EMISSION11.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])


if __name__=='__main__':main()
