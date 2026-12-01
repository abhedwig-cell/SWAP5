"""Verify genuine Ubuntu state components against exact original SDK and Windows."""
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
from original_tillage_composed_state_archive_audit import audit as windows_audit
from ria12_temperature_routes_accepted_platform import AcceptedPlatform, STEM

SHA = lambda raw: hashlib.sha256(raw).hexdigest()
PRODUCER = '9506913771bf7892f486ed14014494c65b4a292c'


def git(path):
    return subprocess.check_output(['git', 'show', PRODUCER + ':' + path], cwd=R)


def audit(revision):
    inherited = windows_audit(revision)
    with ExitStack() as stack:
        proof = GitArchiveSource(R, revision)
        windows = Archive(proof, 'ORIGINAL_TILLAGE_COMPOSED32_WINDOWS_RAW_V2', stack)
        accepted = Archive(proof, STEM, stack)
        contexts = []
        for opt in ['O0', 'O2']:
            store = Archive(proof, 'ORIGINAL_TILLAGE32_UBUNTU_' + opt + '_ORIGINAL_V1', stack)
            assert store.record['original_run'] == 46736526791
            assert store.record['actual_compiler_source'] == PRODUCER
            raw_q = store.get('observations/RESULT.json'); q = json.loads(raw_q)
            assert q['status'] == 'ONE_ORIGINAL_TILLAGE_PRE_POST_COMPOSED_STATE_COMPONENTS_PASS_NO_PHYSICAL_QUALIFICATION'
            assert q['actual_compiler_source'] == PRODUCER and q['selected_optimizations'] == [opt]
            assert q['model_days'] == q['model_executions'] == 0
            assert q['compiler_executions'] == 2 and q['link_executions'] == 1
            assert q['technical_process_executions'] == q['technical_cold_process_executions'] == 1
            assert q['technical_negative_process_executions'] == 8
            assert q['actual_compiler_sha256'] == '3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'
            assert len(q['contexts']) == 1
            item = q['contexts'][0]; assert item['optimization'] == opt and item['actual_source'] == PRODUCER
            old = AcceptedPlatform(accepted, opt)
            prepared = old.get('original-provider/PREPARED.json')
            assert SHA(prepared) == q['actual_original_provider_record_sha256']
            reuse = json.loads(store.get('original-reuse/RESULT.json'))
            assert reuse['compiler_executions'] == reuse['model_executions'] == 0
            assert reuse['current_toolchain_exact'] and not reuse['old_SOURCE_BUILD_or_path_fields_rewritten']
            assert reuse['actual_admitted_parent'] == 'b574e1b677ceead5a80ccafb0bf28c3d9b571a4c'
            assert reuse['original_provider_record_sha256'] == SHA(prepared)
            for name, digest in item['unchanged_original_objects'].items():
                assert SHA(old.get('original-provider/build/swap-obj/' + name)) == digest
            assert len(item['unchanged_original_objects']) == 61
            for name in ['tillage.f90', 'state.bin', 'post-state.bin']:
                assert store.get('build/' + name) == windows.get('builds/' + opt + '/' + name)
            assert SHA(store.get('build/tillage.f90')) == item['generated_source_sha256']
            assert SHA(store.get('build/technical-state.exe')) == item['executable_sha256']
            assert SHA(git('app/hybrid_water/original_tillage_initial_checkpoint.py')) == q['actual_generator_sha256']
            assert store.get('actual-workflow.yml') == git('.github/workflows/nomacro-tillage-state32-component.yml')
            selection = json.loads(store.get('actual-selection.json'))
            assert selection['status'] == 'SELECTED_NOT_QUALIFIED' and selection['group'] == 'tillage_state32_component'
            with tarfile.open(fileobj=io.BytesIO(store.get('controller-source.tar'))) as tar:
                for path in ['tests/nomacro_drainage/original_tillage_initial_state_probe.py',
                             'tests/nomacro_drainage/original_tillage_composed_state_probe.py',
                             'tests/nomacro_drainage/ria12_inactive_aquifer_portable_provider.py']:
                    assert tar.extractfile(path).read() == git(path)
            assert b'ORIGINAL_TILLAGE_COMPOSED_PHASES_AND_CROSS_CODECS_PASS' in store.get('build/3.stdout')
            assert len(item['commands']) == 13
            for index, command in enumerate(item['commands']):
                assert command['returncode'] == 0 and not store.get('build/' + str(index) + '.stderr')
                if command['kind'] == 'technical_negative_process':
                    assert b'ORIGINAL_PRIVATE_TILLAGE_COLD_CORRUPTION_REFUSED_NO_MUTATION' in store.get('build/' + str(index) + '.stdout')
            for name, digest in item['actual_cold_corruption_refusals'].items():
                assert SHA(store.get('build/' + name + '.bin')) == digest
            contexts.append(dict(optimization=opt, genuine_original_compiler_sha256=q['actual_compiler_sha256'],
                                 all61_original_objects_exact=True, generated_original_module_exact_to_Windows=True,
                                 initial_and_post_event_native_bytes_exact_to_Windows=True, actual_cold_refusals=8,
                                 reciprocal_codec_refusals=2, original_result_sha256=SHA(raw_q)))
        return dict(status='INDEPENDENT_WINDOWS_UBUNTU_O0_O2_TILLAGE_STATE_COMPONENTS_PASS_ZERO_PHYSICAL_MODEL_DAYS',
                    archive_source=revision, actual_controller_sha256=SHA(Path(__file__).read_bytes()),
                    inherited_Windows=inherited, Ubuntu=contexts, model_executions=0, compiler_executions=0,
                    active_tillage_qualified=False, canonical_admission=False,
                    remaining='Authentic management/density inputs and complete coupled physical/native/process admission remain open.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--revision', required=True); p.add_argument('--output', type=Path, required=True)
    a = p.parse_args(); q = audit(a.revision)
    with a.output.open('x', encoding='utf8') as stream: stream.write(json.dumps(q, indent=2) + '\n')
    print(q['status'], flush=True)
