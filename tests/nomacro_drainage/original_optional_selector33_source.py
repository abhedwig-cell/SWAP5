"""Compare genuine source emissions for explicit and omitted original defaults."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'app/hybrid_water')]
import daily_host as host
import experimental_project as frontend

SHA = lambda raw: hashlib.sha256(raw).hexdigest()


def omit(raw, names):
    for name in names:
        raw, count = re.subn(rb'(?mi)^[ \t]*' + name.encode() + rb'[ \t]*=[^\r\n]*(?:\r?\n|$)', b'', raw)
        assert count == 1, name
    return raw


def main():
    p = argparse.ArgumentParser()
    for key in ['reference-work', 'work-root', 'output', 'original-hourly-input']: p.add_argument('--' + key, type=Path, required=True)
    a = p.parse_args(); git = lambda *args: subprocess.check_output(['git', *args], cwd=R)
    head = git('rev-parse', 'HEAD').decode().strip()
    assert not git('status', '--porcelain=v1', '--untracked-files=all', '--ignored')
    assert a.work_root.is_dir() and not list(a.work_root.iterdir())
    a.output.mkdir()
    original_root = R / 'reference/swap-4.3.1/projects'
    fixtures = [('hupsel', original_root / '1.hupselbrook'), ('grass', original_root / '2.grassgrowth'),
                ('salinity', original_root / '4.salinitystress-04dS'), ('original-hourly', a.original_hourly_input)]
    reports = []; real_run = subprocess.run
    for label, original in fixtures:
        base = (original / 'swap.swp').read_bytes()
        assert frontend.switches(base.decode('cp1252'))['SWPONDMX'] == 0
        variants = {'explicit': base, 'omitted-pond': omit(base, ['SWPONDMX'])}
        pairs = [('explicit', 'omitted-pond')]
        if label == 'hupsel':
            controlled, count = re.subn(rb'(?mi)^([ \t]*SWDIVIDE[ \t]*=[ \t]*)[+-]?\d+', rb'\g<1>0', base)
            assert count == 1
            variants.update({'controlled-explicit-zero': controlled,
                             'omitted-divide': omit(controlled, ['SWDIVIDE']),
                             'omitted-both': omit(controlled, ['SWDIVIDE', 'SWPONDMX'])})
            pairs += [('controlled-explicit-zero', 'omitted-divide'), ('controlled-explicit-zero', 'omitted-both')]
        generated = {}
        for name, body in variants.items():
            root = a.work_root / label / name; inputs = root / 'input'; inputs.mkdir(parents=True)
            for path in original.rglob('*'):
                relative = path.relative_to(original); target = inputs / relative
                assert not path.is_symlink()
                if path.is_dir(): target.mkdir(exist_ok=True)
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(body if relative.as_posix() == 'swap.swp' else path.read_bytes())
            # These accepted named/hourly fixtures all use compatibility output.
            # Their physical SWCSV cards are retained byte-for-byte; choosing a
            # different original-output pilot would add an unrelated domain.
            original_output = False
            project = frontend.load(inputs, original_output=original_output)
            build = root / 'source'; build.mkdir()
            def no_compiler(command, *args, **kwargs):
                assert Path(command[0]).name.lower() in ['git', 'git.exe'], command[0]
                return real_run(command, *args, **kwargs)
            subprocess.run = no_compiler
            try:
                result = host.build(a.reference_work, build, budget_retry=True, shared_pond_transfer=False,
                                    refresh_macro_final=False, runtime_checkpoint=True, donor_opt='O0', kernel_opt='O0',
                                    project=project, source_only=True)
            finally: subprocess.run = real_run
            assert result['compiler_executions'] == result['model_executions'] == 0
            assert not list(build.glob('*.o'))
            (root / 'RESULT.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf8')
            generated[name] = (result, build, frontend.inspect(inputs, original_output=original_output), project.case)
        for before_name, after_name in pairs:
            before, after = generated[before_name], generated[after_name]
            assert before[2]['selectors'] == after[2]['selectors']
            assert set(before[0]['generated']) == set(after[0]['generated'])
            for name in before[0]['generated']:
                assert (before[1] / name).read_bytes() == (after[1] / name).read_bytes(), (label, name)
            for key in ['donor_flags', 'unchanged_donor_objects', 'donor_modules', 'ttutil_modules', 'ttutil_library']:
                assert before[0][key] == after[0][key], key
            assert before[3] != after[3], 'Input identity must remain distinct despite equal physical defaults'
            reports.append(dict(fixture=label, explicit=before_name, omitted=after_name,
                                all_original_selectors_and_generated_bytes_flags_SDK_exact=True,
                                source_case_identity_distinct=True, explicit_case=before[3], omitted_case=after[3],
                                unchanged_original_input_inventory=frontend.inventory(original),
                                controlled_original_default_zero_composition=(before_name == 'controlled-explicit-zero')))
    q = dict(status='SIX_ORIGINAL_OPTIONAL_DEFAULT_SOURCE_PAIRS_EXACT_ALL_SUPPLIED_PHYSICAL_CARDS_PRESERVED_NOT_MODEL_QUALIFICATION',
             actual_source=head, actual_controller_sha256=SHA(Path(__file__).read_bytes()), contexts=reports,
             compiler_executions=0, model_executions=0, canonical_admission=False)
    assert len(reports) == 6
    (a.output / 'RESULT.json').write_text(json.dumps(q, indent=2) + '\n', encoding='utf8')
    print(q['status'], flush=True)


if __name__ == '__main__': main()
