"""Actual pre-correction HeadCalc body control against the same legacy probe."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

R = Path(__file__).resolve().parents[2]
REF = '63660e849c8'
SOURCE = 'src/legacy/b1_10_port/headcalc.f90'
H = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--build', type=Path, required=True)
    p.add_argument('--cache', type=Path, required=True)
    a = p.parse_args()
    build, cache = a.build.resolve(), a.cache.resolve()
    report = json.loads((build / 'REPORT.json').read_text())
    assert report['optimization'] == 'O0' and report['status'] == 'ALL_PASS'
    corrected = next(row for row in report['drivers'] if row['driver'] == 'legacy_optional')
    assert corrected['returncode'] == 0
    assert H(report['compiler']) == report['compiler_sha256']
    raw = subprocess.check_output(['git', 'show', REF + ':' + SOURCE], cwd=R)
    source = cache / 'headcalc-before-optional-guard.f90'
    source.write_bytes(raw)
    out = build / 'absence-control'
    out.mkdir()
    record = {'baseline_ref': subprocess.check_output(['git', 'rev-parse', REF], cwd=R).decode().strip(),
              'baseline_blob': subprocess.check_output(['git', 'rev-parse', REF + ':' + SOURCE], cwd=R).decode().strip(),
              'baseline_path': SOURCE, 'materialized_source': str(source), 'source_sha256': H(source),
              'decoding_recipe': 'literal git show bytes; no text conversion', 'events': [],
              'corrected_process': corrected, 'corrected_source_head': report['source_head']}
    flags = [x for x in report['flags'] if not x.startswith(('-J', '-I'))] + ['-I' + str(build), '-J' + str(out)]

    def command(cmd, label):
        tick = time.monotonic()
        q = subprocess.run(list(map(str, cmd)), cwd=out, capture_output=True, timeout=30,
                           env={**os.environ, 'OMP_NUM_THREADS': '1'})
        row = dict(label=label, argv=list(map(str, cmd)), returncode=q.returncode,
                   seconds=time.monotonic() - tick, stdout=q.stdout.decode(errors='replace'), stderr=q.stderr.decode(errors='replace'))
        record['events'].append(row)
        (out / 'ABSENCE_CONTROL.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
        return q.returncode

    obj = out / 'headcalc.o'
    assert command([report['compiler'], *flags, '-c', source, '-o', obj], 'compile_exact_old_body') == 0
    objects = []
    for name, digest in report['object_sha256'].items():
        path = build / name
        assert H(path) == digest
        objects.append(obj if name.endswith('-headcalc.o') else path)
    driver = R / 'integration/architecture-modularity01/legacy_optional_probe.f90'
    exe = out / ('legacy_optional_before.exe' if os.name == 'nt' else 'legacy_optional_before')
    rsp = out / 'link.rsp'
    rsp.write_text('\n'.join('"' + str(v).replace('\\', '/') + '"' for v in [*flags, driver, *objects, '-o', exe]))
    assert command([report['compiler'], '@' + str(rsp)], 'link_same_probe_and_other_objects') == 0
    record['baseline_executable_sha256'] = H(exe)
    record['same_driver_sha256'] = H(driver)
    code = command([exe], 'actual_pre_correction_native')
    record['actual_baseline_failed'] = code != 0
    record['corrected_same_probe_passed'] = corrected['returncode'] == 0
    record['only_one_original_object_replaced'] = True
    (out / 'ABSENCE_CONTROL.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    (cache / 'ABSENCE_CONTROL_SOURCE_PROVENANCE.json').write_text(json.dumps({key: record[key] for key in (
        'baseline_ref', 'baseline_blob', 'baseline_path', 'materialized_source', 'source_sha256', 'decoding_recipe')}, indent=2) + '\n', encoding='utf-8')
    assert code != 0, 'Actual baseline did not reproduce on this compiler; preserve its actual role'
    print('ACTUAL_BASELINE_ABSENT_OPTIONAL_FAILURE_AND_FIXED_SAME_PROBE_PASS', flush=True)


if __name__ == '__main__':
    main()
