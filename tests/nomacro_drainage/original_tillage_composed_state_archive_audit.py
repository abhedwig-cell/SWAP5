"""Read both real phase streams and invert each appended source seam separately."""
from contextlib import ExitStack
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'tests/nomacro_drainage'), str(R / 'tests/nomacro_scheduled_subsurface')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from original_tillage_initial_state_archive_audit import audit as initial_audit, SDK

SHA = lambda raw: hashlib.sha256(raw).hexdigest()


def remove(raw, start, end):
    assert raw.count(start) == raw.count(end) == 1
    lo = raw.index(start); hi = raw.index(end, lo) + len(end)
    return raw[:lo] + raw[hi:], raw[lo:hi]


def audit(revision):
    inherited = initial_audit(revision)
    with ExitStack() as stack:
        proof = GitArchiveSource(R, revision)
        store = Archive(proof, 'ORIGINAL_TILLAGE_COMPOSED32_WINDOWS_RAW_V2', stack)
        prior = Archive(proof, 'ORIGINAL_TILLAGE_INITIAL_STATE32_WINDOWS_RAW_V1', stack)
        post = Archive(proof, 'ORIGINAL_TILLAGE_POST_EVENT_PRIVATE_STATE_RAW_V2', stack)
        sdk = Archive(GitArchiveSource(R, SDK), 'CLOSED_DEFAULT_CALENDAR_STATE14_ORIGINAL_MIXED_J_SDK_RAW_V5', stack)
        original = sdk.get('original-provider-build/swap-selected/tillage.f90')
        q = json.loads(store.get('observations/RESULT.json'))
        assert q['status'] == 'TWO_ORIGINAL_TILLAGE_PRE_POST_COMPOSED_STATE_COMPONENTS_PASS_NO_PHYSICAL_QUALIFICATION'
        assert q['model_days'] == q['model_executions'] == 0
        assert q['compiler_executions'] == 4 and q['link_executions'] == 2
        assert q['technical_process_executions'] == q['technical_cold_process_executions'] == 2
        assert q['technical_negative_process_executions'] == 16
        producer = q['actual_compiler_source']
        assert producer.startswith('6cb1cbcf46')
        reports = []
        for item in q['contexts']:
            opt = item['optimization']; prefix = 'builds/' + opt + '/'
            raw = store.get(prefix + 'tillage.f90')
            assert SHA(raw) == item['generated_source_sha256']
            initial_end = b'   public :: hybrid_tillage_write_initial, hybrid_tillage_read_initial\r\n'
            remaining, initial_decl = remove(raw, b'   ! Explicit pre-event checkpoint;', initial_end)
            remaining, initial_body = remove(remaining, b'   logical function hybrid_tillage_initial_valid',
                                             b'   end subroutine hybrid_tillage_read_initial\r\n\r\n')
            before = prior.get(prefix + 'tillage.f90')
            _, old_decl = remove(before, b'   ! Explicit pre-event checkpoint;', initial_end)
            _, old_body = remove(before, b'   logical function hybrid_tillage_valid',
                                 b'   end subroutine hybrid_tillage_read_initial\r\n\r\n')
            assert initial_decl == old_decl
            assert initial_body.replace(b'hybrid_tillage_initial_valid', b'hybrid_tillage_valid') == old_body
            post_prefix = 'builds/closure17-tillage-private-' + opt + '-v2/'
            assert remaining == post.get(post_prefix + 'tillage.f90')
            remaining, _ = remove(remaining, b'   ! Explicit post-event checkpoint;',
                                  b'   public :: hybrid_tillage_write_post_event, hybrid_tillage_read_post_event\r\n')
            remaining, _ = remove(remaining, b'   logical function hybrid_tillage_valid',
                                  b'   end subroutine hybrid_tillage_read_post_event\r\n\r\n')
            assert remaining == original
            assert store.get(prefix + 'state.bin') == prior.get(prefix + 'state.bin')
            post_native = store.get(prefix + 'post-state.bin')
            assert post_native == post.get(post_prefix + 'state.bin') and len(post_native) == 440
            assert struct.unpack_from('<8s', post_native)[0] == b'SW5TIL01'
            assert struct.unpack_from('<i', post_native, 144)[0] == 2
            assert struct.unpack_from('<i', store.get(prefix + 'state.bin'), 144)[0] == 1
            assert b'ORIGINAL_TILLAGE_COMPOSED_PHASES_AND_CROSS_CODECS_PASS' in store.get(prefix + '3.stdout')
            assert len(item['commands']) == 13
            for index, command in enumerate(item['commands']):
                assert command['returncode'] == 0 and not store.get(prefix + str(index) + '.stderr')
                if command['kind'] == 'technical_negative_process':
                    assert b'ORIGINAL_PRIVATE_TILLAGE_COLD_CORRUPTION_REFUSED_NO_MUTATION' in store.get(prefix + str(index) + '.stdout')
            for name, digest in item['unchanged_original_objects'].items():
                assert SHA(sdk.get('original-provider-build/swap-obj/' + name)) == digest
            assert SHA(store.get(prefix + 'technical-state.exe')) == item['executable_sha256']
            reports.append(dict(optimization=opt, both_original_source_inverses_exact=True,
                                initial_native_bytes=344, post_event_native_bytes=440,
                                both_previous_native_formats_and_bytes_preserved=True,
                                reciprocal_stream_refusals=2, phase_capture_exclusion=True, cold_corrupt_refusals=8))
        assert store.get('builds/O0/post-state.bin') == store.get('builds/O2/post-state.bin')
        return dict(status='INDEPENDENT_WINDOWS_BOTH_TILLAGE_STATE_OWNERS_AND_PREVIOUS_NATIVE_BYTES_PRESERVED_NOT_ACTIVE_ADMISSION',
                    archive_source=revision, actual_controller_sha256=SHA(Path(__file__).read_bytes()),
                    inherited_initial_component=inherited, contexts=reports, model_executions=0,
                    compiler_executions=0, canonical_admission=False, physical_qualification=False)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--revision', required=True); p.add_argument('--output', type=Path, required=True)
    a = p.parse_args(); q = audit(a.revision)
    with a.output.open('x', encoding='utf8') as stream: stream.write(json.dumps(q, indent=2) + '\n')
    print(q['status'], flush=True)
