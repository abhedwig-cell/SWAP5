"""Restore only exact retained valid input decks; never restore/rebind a BUILD."""
from contextlib import ExitStack
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'tests/nomacro_drainage'), str(R / 'tests/nomacro_scheduled_subsurface')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource

SHA = lambda raw: hashlib.sha256(raw).hexdigest()


def main():
    p = argparse.ArgumentParser(); p.add_argument('--output', type=Path, required=True); a = p.parse_args()
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R).decode().strip()
    assert not a.output.exists(); a.output.mkdir()
    copied = {}
    with ExitStack() as stack:
        store = Archive(GitArchiveSource(R, head), 'ORIGINAL_OPTIONAL_SELECTOR33_FOUR_VALID_SWDIVIDE_SOURCE_PAIRS_RAW_V1', stack)
        for variant in ['controlled-explicit-zero', 'omitted-divide']:
            prefix = 'emissions/hupsel/' + variant + '/input/'
            names = sorted(name for name in store.names if name.startswith(prefix))
            assert names
            for name in names:
                relative = PurePosixPath(name.removeprefix(prefix))
                assert not relative.is_absolute() and '..' not in relative.parts
                target = a.output / variant / 'input' / relative
                assert target.resolve().is_relative_to(a.output.resolve())
                target.parent.mkdir(parents=True, exist_ok=True)
                raw = store.get(name)
                with target.open('xb') as stream: stream.write(raw)
                copied[target.relative_to(a.output).as_posix()] = dict(bytes=len(raw), sha256=SHA(raw), original_member=name)
    q = dict(status='EXACT_RETAINED_VALID_SWDIVIDE_INPUTS_RESTORED_NO_OLD_BUILD_OR_SOURCE_PROJECTION',
             actual_restorer=head, original_archive_sha256=store.record['sha256'], files=copied,
             scientific_role='CONTROLLED_ORIGINAL_DEFAULT_SELECTOR_COMPOSITION_NOT_NEW_FIELD_DATA',
             compiler_executions=0, model_executions=0, canonical_admission=False)
    (a.output / 'RESTORED.json').write_text(json.dumps(q, indent=2) + '\n', encoding='utf8')
    print(q['status'], flush=True)


if __name__ == '__main__': main()
