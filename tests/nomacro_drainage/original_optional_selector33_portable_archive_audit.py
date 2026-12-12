"""Independent original Ubuntu SDK/input/ledger/native audit; no model replay."""
from contextlib import ExitStack
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'tests/nomacro_drainage'), str(R / 'tests/nomacro_scheduled_subsurface')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from original_optional_selector33_archive_audit import audit as windows_audit, ledger, native
from ria12_temperature_routes_accepted_platform import AcceptedPlatform, STEM

SHA = lambda raw: hashlib.sha256(raw).hexdigest()
PRODUCER = 'd707470e65113f0e8f9b12a5369e98e7d98bc182'


def git(path): return subprocess.check_output(['git', 'show', PRODUCER + ':' + path], cwd=R)


def audit(revision):
    windows = windows_audit(revision)
    with ExitStack() as stack:
        proof = GitArchiveSource(R, revision)
        sdk = Archive(proof, STEM, stack)
        inputs = Archive(proof, 'ORIGINAL_OPTIONAL_SELECTOR33_FOUR_VALID_SWDIVIDE_SOURCE_PAIRS_RAW_V1', stack)
        results = []
        journals = {}
        for opt in ['O0', 'O2']:
            store = Archive(proof, 'ORIGINAL_SELECTOR33_UBUNTU_' + opt + '_ORIGINAL_V1', stack)
            assert store.record['original_run'] == 46743348147 and store.record['actual_compiler_source'] == PRODUCER
            q = json.loads(store.get('observations/RESULT.json'))
            assert q['status'] == 'ACTUAL_ORIGINAL_OPTIONAL_SWDIVIDE_TWO_CONTEXT_JOURNALS_NATIVE_COLD_EXACT_NOT_ADMITTED'
            assert q['actual_source'] == PRODUCER and q['actual_primary_days'] == 4 and q['actual_cold_windows'] == 2
            assert q['optimization'] == opt and q['unchanged_qualified_full_periods_repeated'] == 0
            assert [v['variant'] for v in q['contexts']] == ['controlled-explicit-zero', 'omitted-divide']
            original = AcceptedPlatform(sdk, opt)
            reuse = json.loads(store.get('original-reuse/RESULT.json'))
            assert reuse['compiler_executions'] == reuse['model_executions'] == 0 and reuse['current_toolchain_exact']
            assert not reuse['old_SOURCE_BUILD_or_path_fields_rewritten']
            assert reuse['original_provider_record_sha256'] == SHA(original.get('original-provider/PREPARED.json'))
            restored = json.loads(store.get('inputs/RESTORED.json'))
            assert restored['original_archive_sha256'] == inputs.record['sha256']
            assert restored['compiler_executions'] == restored['model_executions'] == 0
            for name, item in restored['files'].items():
                raw = store.get('inputs/' + name)
                assert raw == inputs.get(item['original_member']) and len(raw) == item['bytes'] and SHA(raw) == item['sha256']
            with tarfile.open(fileobj=io.BytesIO(store.get('controller-source.tar'))) as tar:
                for path in ['tests/nomacro_drainage/original_optional_selector33_runtime.py',
                             'tests/nomacro_drainage/original_optional_selector33_restore_inputs.py',
                             'tests/nomacro_drainage/ria12_inactive_aquifer_portable_provider.py']:
                    assert tar.extractfile(path).read() == git(path)
            assert store.get('actual-workflow.yml') == git('.github/workflows/nomacro-optional-selector33-native.yml')
            selection = json.loads(store.get('actual-selection.json'))
            assert selection['status'] == 'SELECTED_NOT_QUALIFIED' and selection['group'] == 'optional_selector33_Ubuntu_native'
            context_results = []; built = []; allnative = []
            for context in q['contexts']:
                variant = context['variant']; build = 'build/' + variant; root = 'observations/' + variant
                assert context['actual_binary_producer_source'] == PRODUCER and context['build_mode'] == 'FRESH_OWN_SOURCE'
                assert not context['original_BUILD_source_or_native_envelopes_rewritten']
                raw_meta = store.get(build + '/BUILD.json'); meta = json.loads(raw_meta); identity = meta['identity']
                assert SHA(raw_meta) == context['actual_BUILD_sha256'] and meta['binding']['build'] == identity
                assert identity['compiler_sha256'] == '3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'
                assert identity['donor_flags'][0] == identity['kernel_flags'][0] == '-' + opt
                assert identity['experimental_input_adapter'] == SHA(git('app/hybrid_water/experimental_project.py'))
                assert dict(context['input_inventory']) == meta['inputs']
                for name, digest in meta['inputs'].items(): assert SHA(store.get('inputs/' + variant + '/input/' + name)) == digest
                for name, digest in identity['donor_generated'].items(): assert SHA(store.get(build + '/' + name)) == digest
                for name, digest in identity['donor_objects'].items(): assert SHA(original.get('original-provider/build/swap-obj/' + name)) == digest
                assert identity['ttutil_library'] == SHA(original.get('original-provider/build/ttutil-obj/libttutil.a'))
                for key in ['donor', 'kernel']: assert SHA(store.get(build + '/day_' + key)) == meta['executable_sha256'][key]
                raw = store.get(root + '/trajectory/daily.jsonl'); rows, budget = ledger(raw); assert len(rows) == 2
                cold, _ = ledger(store.get(root + '/own1/daily.jsonl'))
                assert len(cold) == 1 and cold[0]['revision'] == 1 and rows[1]['revision'] == 2
                assert {k: v for k, v in cold[0].items() if k != 'revision'} == {k: v for k, v in rows[1].items() if k != 'revision'}
                warm_native, _ = native(store, root + '/trajectory', 2, meta, rows[1])
                cold_native, _ = native(store, root + '/own1', 2, meta, cold[0])
                assert warm_native == cold_native
                day1, _ = native(store, root + '/trajectory', 1, meta, rows[0])
                built.append(meta); allnative.append([day1, warm_native]); journals[(opt, variant)] = raw
                context_results.append(dict(variant=variant, actual_BUILD_sha256=SHA(raw_meta),
                                            exact_own_native_cold=True, independently_recomputed_water=budget))
            assert built[0]['identity'] == built[1]['identity'] and built[0]['binding'] != built[1]['binding']
            assert allnative[0] == allnative[1]
            assert journals[(opt, 'controlled-explicit-zero')] == journals[(opt, 'omitted-divide')]
            results.append(dict(optimization=opt, explicit_and_omitted_complete_journals_native_exact=True,
                                distinct_actual_bindings=True, contexts=context_results))
        return dict(status='INDEPENDENT_WINDOWS_UBUNTU_O0_O2_VALID_ORIGINAL_SWDIVIDE_OMISSION_SOURCE_LEDGER_NATIVE_AND_NEGATIVE_ROLES_PASS',
                    archive_source=revision, actual_controller_sha256=SHA(Path(__file__).read_bytes()), Windows=windows, Ubuntu=results,
                    Ubuntu_O0_O2_journals_exact=journals[('O0', 'omitted-divide')] == journals[('O2', 'omitted-divide')],
                    actual_primary_days_all_platforms=16, actual_own_cold_windows_all_platforms=8,
                    compiler_executions=0, model_executions=0, canonical_admission=False,
                    functional_completeness='PARTIAL_DENOMINATOR_UNKNOWN', scientific_equivalence='NOT_QUALIFIED')


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--revision', required=True); p.add_argument('--output', type=Path, required=True)
    a = p.parse_args(); q = audit(a.revision)
    with a.output.open('x', encoding='utf8') as stream: stream.write(json.dumps(q, indent=2) + '\n')
    print(q['status'], flush=True)
