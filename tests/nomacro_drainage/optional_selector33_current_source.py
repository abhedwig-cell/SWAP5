"""Qualify actual isolated source emissions; compiler/model subprocesses forbidden."""
from contextlib import ExitStack
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'app/hybrid_water'), str(R / 'tests/nomacro_drainage'), str(R / 'tests/nomacro_scheduled_subsurface')]
import daily_host as host
from experimental_project import load
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource

SHA = lambda raw: hashlib.sha256(raw).hexdigest()


def copy_input(store, prefix, target):
    target.mkdir(parents=True)
    selected = [name for name in store.names if name.startswith(prefix)]
    assert selected
    for name in selected:
        relative = PurePosixPath(name.removeprefix(prefix))
        assert not relative.is_absolute() and '..' not in relative.parts
        path = target / relative; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(store.get(name))


def emit(reference, target, project, opt):
    target.mkdir(); original = subprocess.run
    def no_compiler(command, *args, **kwargs):
        assert Path(command[0]).name.lower() in ['git', 'git.exe'], command[0]
        return original(command, *args, **kwargs)
    subprocess.run = no_compiler
    try:
        q = host.build(reference, target, budget_retry=True, shared_pond_transfer=False, refresh_macro_final=False,
                       runtime_checkpoint=True, donor_opt=opt, kernel_opt=opt, project=project, source_only=True)
    finally: subprocess.run = original
    assert q['compiler_executions'] == q['model_executions'] == 0 and not list(target.glob('*.o'))
    (target / 'RESULT.json').write_text(json.dumps(q, indent=2) + '\n', encoding='utf8')
    return q


def main():
    p = argparse.ArgumentParser()
    for key in ['reference-work', 'work-root', 'output']: p.add_argument('--' + key, type=Path, required=True)
    a = p.parse_args(); head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R).decode().strip()
    assert not subprocess.check_output(['git', 'status', '--porcelain=v1', '--untracked-files=all', '--ignored'], cwd=R)
    assert a.work_root.is_dir() and not list(a.work_root.iterdir()); a.output.mkdir()
    proof = GitArchiveSource(R, head)
    with ExitStack() as stack:
        inputs = Archive(proof, 'ORIGINAL_OPTIONAL_SELECTOR33_FOUR_VALID_SWDIVIDE_SOURCE_PAIRS_RAW_V1', stack)
        previous = Archive(proof, 'ORIGINAL_OPTIONAL_SELECTOR33_VALID_OMITTED_SWDIVIDE_WINDOWS_RAW_V1', stack)
        hourly = a.work_root / 'hourly-input'
        copy_input(inputs, 'emissions/original-hourly/controlled-explicit-zero/input/', hourly)
        pairs = a.work_root / 'pairs'; pairs.mkdir()
        cmd = [sys.executable, '-B', 'tests/nomacro_drainage/original_optional_selector33_source.py',
               '--reference-work', str(a.reference_work), '--work-root', str(pairs),
               '--output', str(a.output / 'pairs'), '--original-hourly-input', str(hourly)]
        with (a.output / 'pairs.stdout').open('xb') as stdout, (a.output / 'pairs.stderr').open('xb') as stderr:
            result = subprocess.run(cmd, cwd=R, stdout=stdout, stderr=stderr, timeout=180)
        result.check_returncode()
        source_pairs = json.loads((a.output / 'pairs/RESULT.json').read_bytes())
        assert len(source_pairs['contexts']) == 4 and source_pairs['actual_source'] == head
        control = pairs / 'hupsel/controlled-explicit-zero'
        o0 = json.loads((control / 'RESULT.json').read_bytes())
        o2_dir = a.work_root / 'actual-O2-source'
        o2 = emit(a.reference_work, o2_dir, load(control / 'input', original_output=False), 'O2')
        for opt, item, folder in [('O0', o0, control / 'source'), ('O2', o2, o2_dir)]:
            old_meta = json.loads(previous.get('builds/' + opt + '/omitted-divide/BUILD.json'))['identity']
            assert item['generated'] == old_meta['donor_generated']
            assert item['donor_flags'] == old_meta['donor_flags']
            for name, old_name in [('unchanged_donor_objects', 'donor_objects'), ('donor_modules', 'donor_modules'),
                                   ('ttutil_modules', 'ttutil_modules'), ('ttutil_library', 'ttutil_library')]:
                assert item[name] == old_meta[old_name]
            for name, digest in item['generated'].items(): assert SHA((folder / name).read_bytes()) == digest
        groundwater = Archive(proof, 'GROUNDWATER_WATER_WINDOWS_O0_RAW_ARCHIVE', stack)
        reaction_input = a.work_root / 'accepted-reaction-input'
        copy_input(groundwater, 'groundwater-water-windows-O0-v1/short-explicit-history-step/input/', reaction_input)
        reaction_dir = a.work_root / 'actual-reaction-source'
        reaction = emit(a.reference_work, reaction_dir, load(reaction_input, original_output=True), 'O0')
        body = reaction_dir / 'mod_prescribed_groundwater_reaction.f90'
        assert body.is_file() and body.read_bytes() == (R / 'src/process/mod_prescribed_groundwater_reaction.f90').read_bytes()
    q = dict(status='ACTUAL_ISOLATED_CANONICAL_SOURCE_FOUR_DEFAULT_PAIRS_O0_O2_COMPILED_IMAGE_BRIDGE_AND_BOTH_PREMATURE_COMPILER_GUARDS_PASS',
             actual_source=head, actual_controller_sha256=SHA(Path(__file__).read_bytes()),
             source_pairs=source_pairs, actual_O0_O2_source_images_exact_to_genuine_qualified_compiled_images=True,
             original_reaction_route_source_sha256=SHA(body.read_bytes()), compiler_executions=0, model_executions=0,
             old_SOURCE_BUILD_or_HEAD_projected=False, canonical_admission=False)
    (a.output / 'RESULT.json').write_text(json.dumps(q, indent=2) + '\n', encoding='utf8')
    print(q['status'], flush=True)


if __name__ == '__main__': main()
