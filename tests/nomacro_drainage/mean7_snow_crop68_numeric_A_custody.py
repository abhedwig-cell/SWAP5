"""Bind reused lookup A to actual old/new module sources, objects and toolchains."""
from pathlib import Path
from contextlib import ExitStack
import argparse, hashlib, json, subprocess
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from mean7_table60_module import SOURCE_LF
R = Path(__file__).resolve().parents[2]
H = lambda b: hashlib.sha256(b).hexdigest()
WIN = 'SWKMEAN68_ORIGINAL_WINDOWS_B_JOINT_SNOW_CROP_EVENT_NATIVE_CACHE_ROOT_PUBLIC_AND_SOURCE_ROLES_RAW_V2'
OLDWIN = 'SWKMEAN67_ORIGINAL_SNOW_SOURCE_SEAMS_WINDOWS_B_EVENT_CACHE_NATIVE_PUBLIC_AND_FAILURE_ROLES_RAW_V2'


def compare(old, oldroot, new, newroot):
    before = json.loads(old.get(oldroot + '/BUILD.json'))
    after = json.loads(new.get(newroot + '/BUILD.json'))
    a, b = before['identity'], after['identity']
    key = 'mean7_table60' if 'mean7_table60' in a else 'mean7_constituents61'
    assert key in b and a['compiler_sha256'] == b['compiler_sha256'] and a['donor_flags'] == b['donor_flags']
    assert a[key]['header'] == b[key]['header'] and a[key]['input_sha256'] == b[key]['input_sha256']
    source = 'MOD_Kavg_Szym.f90'
    x, y = old.get(oldroot + '/' + source), new.get(newroot + '/' + source)
    assert H(x) == a['donor_generated'][source] and H(y) == b['donor_generated'][source]
    old_binding, new_binding = a[key]['input_binding'], b[key]['input_binding']
    xx, yy = x.decode('cp1252').replace('\r\n', '\n'), y.decode('cp1252').replace('\r\n', '\n')
    assert yy.count(new_binding) > 0 and yy.count(new_binding) == xx.count(old_binding)
    assert yy.replace(new_binding, old_binding) == xx
    old_object = old.get(oldroot + '/MOD_Kavg_Szym.o')
    new_object = new.get(newroot + '/MOD_Kavg_Szym.o')
    return dict(compiler_sha256=a['compiler_sha256'], donor_flags=a['donor_flags'], original_header=a[key]['header'],
                original_input_matrix_sha256=a[key]['input_sha256'], original_source_sha256=H(x), current_source_sha256=H(y),
                actual_original_object_sha256=H(old_object), actual_current_object_sha256=H(new_object),
                whole_generated_module_equal_except_explicit_immutable_project_binding=True,
                object_byte_equivalence_claimed=False, object_difference_role='Actual project-binding guards and original build provenance retained; no binary relabelling',
                old_input_binding=old_binding, current_input_binding=new_binding)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--data', required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    assert not a.output.exists()
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip()
    rows, numeric = [], []
    with ExitStack() as stack:
        current = GitArchiveSource(R, a.data)
        win = Archive(current, WIN, stack)
        oldwin = Archive(GitArchiveSource(R, '1ec22cb1a5f665b43d2213f70debd04b2f85b0c4'), OLDWIN, stack)
        for opt in ('O0', 'O2'):
            oldlinux = Archive(GitArchiveSource(R, '6a10ff45330125040dd5efb8df9566e79ddbd436'), 'SWKMEAN67_UBUNTU_' + opt + '_ORIGINAL_EVENT_CACHE_C_ARTIFACT_V3', stack)
            linux = Archive(current, 'SWKMEAN68_UBUNTU_' + opt + '_ORIGINAL_EVENT_CACHE_C_ARTIFACT_V3', stack)
            inputs = json.loads(linux.get('inputs/INPUTS.json'))
            for i, item in enumerate(inputs['cases']):
                kind = 'water' if item['kind'] == 'water' else 'cde'
                oldroot = 'actual-registered-work/SWKMEAN67_EVENT_B_' + opt + '_BUILD_ALLOCATION_V1/' + kind + '/bundle'
                newroot = 'actual-Windows-primary-builds/' + opt + '/c' + str(i) + '/bundle'
                rows.append(dict(host='Windows-' + opt, index=i, **compare(oldwin, oldroot, win, newroot)))
                rows.append(dict(host='Ubuntu-' + opt, index=i, **compare(oldlinux, 'builds/' + kind + '/bundle', linux, 'builds/' + kind + '-' + item['crop'] + '/bundle')))
            port = json.loads(linux.get('PORTABLE.json'))
            assert port['original_numeric_A_recovery']['toolchain_exact'] and port['inherited_original_numeric_A']['new_queries'] == 0
            original_raw = linux.get('retained-first-attempt/numeric-A/RESULT.json')
            original = json.loads(original_raw)
            assert H(original_raw) == port['inherited_original_numeric_A']['original_result_sha256']
            assert original['actual_source'] == port['inherited_original_numeric_A']['actual_source']
            assert original['status'] == 'SMALL_ACTUAL_ORIGINAL_MEAN7_NUMERIC_A_PASS_NOT_DISPATCHED_OR_ADMITTED'
            assert original['primary_model_periods'] == 0 and original['source_or_HEAD_projected'] is False
            assert sum(v['queries'] for v in original['tables']) == 20100
            prep_raw = linux.get('retained-first-attempt/original-provider/PREPARED.json')
            prep = json.loads(prep_raw)
            assert H(prep_raw) == port['actual_PREPARED_sha256'] == original['actual_provider_sha256']
            for name, pin in SOURCE_LF.items():
                body = linux.get('retained-first-attempt/original-provider/build/swap-selected/' + name)
                assert H(body.replace(b'\r\n', b'\n')) == pin and H(body) == prep['provider_files']['build/swap-selected/' + name]
            for name, pin in original['objects'].items():
                assert H(linux.get('retained-first-attempt/numeric-A-build/' + name)) == pin
            for name, pin in original['actual_module_files'].items():
                assert H(linux.get('retained-first-attempt/numeric-A-build/' + name)) == pin
            assert original['compiler']['sha256'] == next(v['compiler_sha256'] for v in rows if v['host'] == 'Ubuntu-' + opt)
            numeric.append(dict(optimization=opt, actual_original_numeric_source=original['actual_source'], original_result_sha256=H(original_raw),
                                original_queries=20100, new_queries=0, new_compiler_executions=0,
                                exact_original_objects_modules_provider_and_toolchain_retained=True))
    assert len(rows) == 16
    q = dict(status='EXACT_ORIGINAL_NUMERIC_A_AND_SIXTEEN_CURRENT_LOOKUP_MODULE_SOURCE_OBJECT_INPUT_TOOLCHAIN_BINDINGS_PASS',
             actual_observer=head, actual_data=a.data, actual_reader_sha256=H(Path(__file__).read_bytes()),
             module_comparisons=rows, inherited_original_numeric_A=numeric, new_numeric_queries=0,
             compiler_executions=0, model_executions=0, full_application_or_restart_qualified_by_A=False,
             unchanged_physical_interpolation_law=True, new_project_binding_guard_is_covered_by_current_B=True,
             original_SOURCE_BUILD_and_object_bytes_relabelled=False, canonical_admission=False)
    a.output.write_bytes(json.dumps(q, indent=2).encode() + b'\n')
    print(q['status'], flush=True)


if __name__ == '__main__':
    main()
