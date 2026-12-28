"""Compare the SWRAIN3 adapter against decimal source amounts, then test the matrix."""
from datetime import date
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAIN = ROOT / 'reference/swap-4.3.1/projects/3.macroporeflow/andelst_rain.998'
SOURCE = 'a65461b5291bb146033302cc86a13713885585c1a262ed1a4bcb3eab165b7f62'


def source_events(raw):
    assert hashlib.sha256(raw).hexdigest() == SOURCE
    previous = total = Fraction(0)
    events = []
    for line in raw.decode('ascii').splitlines()[2:]:
        station, day, month, year, fraction, mm = line.split()
        assert station == "'ANDE-M'"
        calendar = date(int(year), int(month), int(day))
        end = (calendar - date(1998, 1, 1)).days + Fraction(fraction)
        if end == 0:
            assert previous == total == 0 and Fraction(mm) == 0
            continue
        assert end > previous
        rate = Fraction(mm) / (10 * (end - previous))
        until = min(end, Fraction(2))
        total += rate * (until - previous)
        events.append((float(until), float(rate), float(total)))
        if end >= 2:
            break
        previous = end
    assert len(events) == 24 and total == Fraction('1.2341') and events[-1][0] == 2
    return events


def check(output, expected, grid):
    lines = output.splitlines()
    def rows(tag):
        return [list(map(float, s.split()[1:])) for s in lines if s.startswith(tag + ' ')]
    assert lines[-1] == 'AND_RAIN_MATRIX=PASS'
    events = rows('EVENT')
    assert len(events) == len(expected)
    for i, (row, want) in enumerate(zip(events, expected), 1):
        assert len(row) == 9 and row[0] == i
        assert all(abs(a - b) < 1e-10 for a, b in zip(row[1:4], want)), (row, want)
    day, = rows('DAY2')
    assert day[0] == grid and day[3] <= 1e-10 and day[4] == 2267 * (grid // 2000)
    peaks = rows('PEAK')
    if grid == 2000:
        limit, = rows('WORK_LIMIT')
        assert abs(limit[0] - 1.041) < 1e-12 and limit[3] == 128 and limit[4] > 0
        assert [x[0] for x in peaks] == [128000, 256000, 512000, 1024000, 2048000]
        assert max(abs(x - y) for x, y in zip(peaks[-2][2:], peaks[-1][2:])) < 1e-3
    return dict(events=events, day=day, peak=peaks)


def main(build):
    if not __debug__:
        raise RuntimeError('Assertions required')
    build = build.resolve()
    expected = source_events(RAIN.read_bytes())
    name = 'andelst_rain_matrix'
    cmd = [sys.executable, '-B', str(HERE / 'run_linked_probe.py'), '--build', str(build),
           '--driver', (HERE / (name + '.f90')).relative_to(ROOT).as_posix(), '--name', name,
           '--args', str(RAIN), '2000']
    subprocess.run(cmd, check=True, cwd=ROOT)
    linked = json.loads((build / ('ADDITIONAL_' + name + '.json')).read_text())
    assert linked['link']['returncode'] == linked['run']['returncode'] == 0
    coarse = check(linked['run']['stdout'], expected, 2000)
    start = time.monotonic()
    run = subprocess.run([linked['run']['argv'][0], str(RAIN), '8000'], cwd=build, timeout=20,
                         capture_output=True, text=True)
    elapsed = time.monotonic() - start
    assert run.returncode == 0, run.stderr
    fine = check(run.stdout, expected, 8000)
    diff = max(abs(x - y) for a, b in zip(coarse['events'], fine['events'])
               for x, y in zip(a[5:], b[5:]))
    result = dict(head=linked['source_head'], source_sha256=SOURCE, source_events=expected,
                  fine_run=vars(run), fine_seconds=elapsed, max_event_delta_2000_8000_cm=diff,
                  scope='Prescribed rain on a synthetic matrix. No field or full trajectory accuracy claim.')
    (build / 'RAIN31.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    print('RAIN31_INPUT_AND_RESTART_PASS', diff)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
