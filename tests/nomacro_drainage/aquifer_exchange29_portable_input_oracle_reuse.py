"""Restore only the genuine original TTUTIL reader at its original CI paths."""
from contextlib import ExitStack
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / 'tests/nomacro_drainage'))
from aquifer_exchange29_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
SHA = lambda raw: hashlib.sha256(raw).hexdigest()


def main():
    p = argparse.ArgumentParser(); p.add_argument('--optimization', choices=['O0', 'O2'], required=True)
    p.add_argument('--output', type=Path, required=True); a = p.parse_args()
    git = lambda *v: subprocess.check_output(['git', *v], cwd=R)
    head = git('rev-parse', 'HEAD').decode().strip()
    assert not git('status', '--porcelain=v1', '--untracked-files=all', '--ignored')
    temporary = Path(os.environ['RUNNER_TEMP']).resolve(); assert str(temporary) == '/home/runner/work/_temp'
    original_root = temporary / 'exchange29-dtmax'; assert not original_root.exists()
    a.output.mkdir(); copied = {}
    stem = 'AQUIFER_EXCHANGE29_DTMAX_FIRST_UBUNTU_' + a.optimization + '_ORIGINAL_V1'
    with ExitStack() as stack:
        original = Archive(GitArchiveSource(R, head), stem, stack)
        assert original.record['original_run'] == 46718996246
        assert original.record['actual_scientific_producer'] == '3d53c67398d6ec1491a8909f918f1bebba5651ce'
        for name in sorted(original.names):
            if not name.startswith(('compiled/original-aquifer-reader/', 'runtime/original-aquifer-reader/')): continue
            relative = PurePosixPath(name); assert '..' not in relative.parts and not relative.is_absolute()
            target = original_root / name; assert target.resolve().is_relative_to(original_root)
            raw = original.get(name); target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream: stream.write(raw)
            copied[name] = dict(path=str(target), bytes=len(raw), sha256=SHA(raw))
        record = original_root / 'runtime/original-aquifer-reader/RESULT.json'
        oracle = json.loads(record.read_bytes()); executable = Path(oracle['executable'])
        assert executable == original_root / 'compiled/original-aquifer-reader/original_aquifer_reader'
        assert oracle['status'] == 'ACTUAL_ORIGINAL_TTUTIL_AQUIFER_INPUT_READER_BUILT_ZERO_MODEL_DAYS'
        assert oracle['actual_source'] == original.record['actual_scientific_producer'] and oracle['optimization'] == a.optimization
        assert SHA(executable.read_bytes()) == oracle['executable_sha256']
        assert SHA(Path(shutil.which('gfortran')).read_bytes()) == oracle['compiler_sha256']
        assert SHA((temporary / 'provider/build/ttutil-obj/libttutil.a').read_bytes()) == oracle['actual_original_ttutil_library_sha256']
        driver = git('show', oracle['actual_source'] + ':tests/nomacro_drainage/aquifer_exchange29_input_reference.f90')
        assert SHA(driver) == oracle['actual_driver_raw_sha256']
        assert driver == (R / 'tests/nomacro_drainage/aquifer_exchange29_input_reference.f90').read_bytes()
        executable.chmod(0o755)
        q = dict(status='EXACT_ORIGINAL_TTUTIL_READER_RESTORED_AT_UNCHANGED_PATH_WITH_ORIGINAL_SOURCE_COMPILER_SDK_IDENTITY',
                 actual_observer=head, actual_original_archive_sha256=original.record['sha256'],
                 actual_original_binary_producer=oracle['actual_source'], actual_original_record_sha256=SHA(record.read_bytes()),
                 copied=copied, original_source_path_or_record_fields_rewritten=False,
                 compiler_executions=0, model_executions=0, canonical_admission=False)
    (a.output / 'RESULT.json').write_text(json.dumps(q, indent=2) + '\n', encoding='utf8')
    print(q['status'], flush=True)


if __name__ == '__main__': main()
