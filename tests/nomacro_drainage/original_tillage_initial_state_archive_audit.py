"""Independently verify original pre-event source ownership and native bytes."""
from contextlib import ExitStack
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import sys

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'tests/nomacro_drainage'), str(R / 'tests/nomacro_scheduled_subsurface')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource

SHA = lambda raw: hashlib.sha256(raw).hexdigest()
SDK = 'bd9b3b2e74e93fccb8bbcc8b06822efcd740f349'
BASE = 'e90b0297fb'  # Resolved below, before any GitArchiveSource use.


def git(*args):
    return subprocess.check_output(['git', *args], cwd=R)


def audit(revision):
    with ExitStack() as stack:
        store = Archive(GitArchiveSource(R, revision), 'ORIGINAL_TILLAGE_INITIAL_STATE32_WINDOWS_RAW_V1', stack)
        sdk = Archive(GitArchiveSource(R, SDK), 'CLOSED_DEFAULT_CALENDAR_STATE14_ORIGINAL_MIXED_J_SDK_RAW_V5', stack)
        original = sdk.get('original-provider-build/swap-selected/tillage.f90')
        assert SHA(original) == '731a873e0aa5ac25626a6d392c1668e66e57ee3fdc1d94b3eab127b8e343a486'
        q = json.loads(store.get('observations/RESULT.json'))
        assert q['status'] == 'TWO_REAL_ORIGINAL_PRIVATE_TILLAGE_INITIAL_COMPONENTS_PASS_PHYSICAL_QUALIFICATION_PENDING'
        assert q['model_executions'] == q['model_days'] == 0
        assert q['compiler_executions'] == 4 and q['link_executions'] == 2
        assert q['technical_process_executions'] == q['technical_cold_process_executions'] == 2
        assert q['technical_negative_process_executions'] == 16
        producer = q['actual_compiler_source']
        assert producer == '21eb1748d385683fc6a14a44beec0f738a4d4e2c'
        for path in ['app/hybrid_water/original_tillage_initial_checkpoint.py',
                     'tests/nomacro_drainage/original_tillage_initial_state_probe.py']:
            assert store.get('controller/' + path).replace(b'\r\n', b'\n') == git('show', producer + ':' + path)
        assert SHA(store.get('controller/app/hybrid_water/original_tillage_initial_checkpoint.py')) == q['actual_generator_sha256']
        base = git('rev-parse', BASE).decode().strip()
        assert git('diff', '--name-status', base, producer, '--', 'app', 'src').decode().strip() == 'A\tapp/hybrid_water/original_tillage_initial_checkpoint.py'
        # Derive the pre-event live set independently of either generator.
        expected = {'ntill', 'itill', 'ntypes', 'i_n_model', 'iredist', 'maxnumsoilho', 'maxnumsoilcp', 'max_z_tillage',
                    'type_tillage', 'itype_tillage', 'itt1', 'itt2', 'date_tillage', 'z_tillage', 'i_tillage',
                    'tab_rho_tillage', 'tab_rho_cons', 'tab_k_r_cons', 'tab_rho_match', 'tab_n_match'}
        undefined = {'rho_tillage', 'rho_cons', 'k_r_cons', 'rho_match', 'n_match', 'rho_last'}
        body = original.decode('cp1252')
        assert 'Slope_match = 0.0d0' in body
        assert 'if (iTill == 1) return' in body and 'iTill = 1' in body
        reports = []
        for item in q['contexts']:
            opt = item['optimization']; prefix = 'builds/' + opt + '/'
            actual = store.get(prefix + 'tillage.f90')
            assert SHA(actual) == item['generated_source_sha256']
            decl_start = actual.index(b'   ! Explicit pre-event checkpoint;')
            decl_end_tag = b'   public :: hybrid_tillage_write_initial, hybrid_tillage_read_initial\r\n'
            decl_end = actual.index(decl_end_tag) + len(decl_end_tag)
            declaration = actual[decl_start:decl_end]
            remaining = actual[:decl_start] + actual[decl_end:]
            routine_start = remaining.index(b'   logical function hybrid_tillage_valid')
            end_tag = b'   end subroutine hybrid_tillage_read_initial\r\n\r\n'
            routine_end = remaining.index(end_tag) + len(end_tag)
            routines = remaining[routine_start:routine_end].decode('cp1252')
            assert remaining[:routine_start] + remaining[routine_end:] == original
            captured = set()
            for line in declaration.decode().splitlines():
                if '::' not in line or 'type, public' in line or 'public ::' in line: continue
                for field in line.split('::', 1)[1].split(','):
                    captured.add(field.split('=')[0].split('(')[0].strip().lower())
            assert captured - {'schema'} == expected and not captured & (undefined | {'slope_match'})
            assert not re.search(r'\b(?:s|staged)%(?:' + '|'.join(undefined | {'slope_match'}) + r')\b', routines, re.I)
            capture = routines.split('   subroutine hybrid_tillage_capture_initial', 1)[1].split('   end subroutine', 1)[0]
            assert 'if (iTill /= 1) return' in capture
            assert 'if (any(Slope_match /= 0d0)) return' in capture
            restore = routines.split('   subroutine hybrid_tillage_restore_initial', 1)[1].split('   end subroutine', 1)[0]
            assert restore.index('if (.not.hybrid_tillage_valid(s)) return') < restore.index('Ntill = s%Ntill')
            for name in undefined | {'slope_match'}:
                assert ('allocate(pending_' + name + '(numlay),stat=io)') in restore.lower()
                assert ('call move_alloc(pending_' + name + ', ' + name + ')') in restore.lower()
                assert restore.lower().index('allocate(pending_' + name) < restore.index('Ntill = s%Ntill')
            assert 'pending_Slope_match = 0d0' in restore
            for name, digest in item['unchanged_original_objects'].items():
                assert SHA(sdk.get('original-provider-build/swap-obj/' + name)) == digest
            assert len(item['unchanged_original_objects']) == 61
            assert SHA(store.get(prefix + 'technical-state.exe')) == item['executable_sha256']
            native = store.get(prefix + 'state.bin')
            assert len(native) == 344 and SHA(native) == item['actual_original_native_sha256']
            header = struct.unpack_from('<8s64s64s8id', native)
            assert header == (b'SW5TIP01', SHA(original).encode(), b'a' * 64, 1, 2, 1, 2, 3, 2, 2, 2, 2.)
            assert struct.unpack_from('<8i', native, 176) == (1, 2) * 4
            assert struct.unpack_from('<17d', native, 208) == (1., 2., 3.) + (1., 2.) * 7
            commands = item['commands']; assert len(commands) == 13
            for index, command in enumerate(commands):
                assert command['returncode'] == 0 and not store.get(prefix + str(index) + '.stderr')
                if command['kind'] == 'technical_negative_process':
                    assert b'ORIGINAL_PRIVATE_TILLAGE_COLD_CORRUPTION_REFUSED_NO_MUTATION' in store.get(prefix + str(index) + '.stdout')
            for name, digest in item['actual_cold_corruption_refusals'].items():
                assert SHA(store.get(prefix + name + '.bin')) == digest
            reports.append(dict(optimization=opt, native_bytes=len(native), private_defined_fields=len(expected),
                                original_physical_body_inverse_exact=True, actual_cold_refusals=8,
                                undefined_working_arrays_not_serialized=True, original_workspace_allocation_restored=True))
        assert store.get('builds/O0/state.bin') == store.get('builds/O2/state.bin')
        return dict(status='INDEPENDENT_WINDOWS_O0_O2_PRE_EVENT_SOURCE_NATIVE_STATE_COMPONENT_PASS_NOT_ACTIVE_TILLAGE',
                    archive_source=revision, actual_controller_sha256=SHA(Path(__file__).read_bytes()), contexts=reports,
                    model_executions=0, compiler_executions=0, physical_qualification=False, canonical_admission=False,
                    remaining='Authentic active management/density case, complete external physical owner, original process defects and admission remain separate.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--revision', required=True); p.add_argument('--output', type=Path, required=True)
    a = p.parse_args(); q = audit(a.revision)
    with a.output.open('x', encoding='utf8') as stream: stream.write(json.dumps(q, indent=2) + '\n')
    print(q['status'], flush=True)
