"""Labelled joint Snow/melt/crop event fixtures; no field calibration or model."""
from pathlib import Path
import argparse, csv, hashlib, io, json, re, subprocess
R = Path(__file__).resolve().parents[2]
H = lambda b: hashlib.sha256(b).hexdigest()
PARENT_MANIFEST_SHA = 'cff5ce2792224bb94c6b111c602a1356f6abb1d8628d6b08fdb70bb0bc67b854'


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--parent', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    g = lambda *v: subprocess.check_output(['git', *v], cwd=R)
    head = g('rev-parse', 'HEAD').decode().strip()
    assert not g('status', '--porcelain=v1', '--untracked-files=all', '--ignored')
    assert not a.output.exists()
    raw = (a.parent / 'INPUTS.json').read_bytes()
    assert H(raw) == PARENT_MANIFEST_SHA
    old = json.loads(raw)
    assert len(old['cases']) == 12
    a.output.mkdir()
    weather = {(30, 4, 2002): (-5., -3., 6.), (1, 5, 2002): (-3., -1., 4.),
               (2, 5, 2002): (12., 20., 0.), (3, 5, 2002): (16., 24., 0.)}
    q = dict(status='LABELLED_SYNTHETIC69_SNOW_MELT_CROP_ROOT_GROUNDWATER_EVENT_INPUTS_NOT_FIELD_CALIBRATION',
             actual_factory_source=head, parent_manifest_sha256=H(raw), cases=[], compiler_executions=0,
             model_executions=0, canonical_admission=False, historical_field_calibration=False,
             expected_events='Accumulation before cold2; melt, warm active growth, future prescribed boundary knot where applicable and harvest before end4; activity must be measured.')
    for item in old['cases']:
        source = a.parent / 'mean7' / item['name']
        files = {n: (source / n).read_bytes() for n in item['input_inventory']}
        assert all(H(b) == item['input_inventory'][n] for n, b in files.items())
        text, count = re.subn(r'(?mi)^([ \t]*SNOWINCO[ \t]*=[ \t]*)[^!\r\n]+',
                              lambda m: m[1] + '0.0 ', files['swap.swp'].decode('cp1252'))
        assert count == 1
        files['swap.swp'] = text.encode('cp1252')
        lines = files['283.met'].decode('cp1252').splitlines()
        at = next(i for i, line in enumerate(lines) if line.startswith('Station,DD,MM,YYYY,'))
        reader = csv.DictReader(lines[at:])
        out = io.StringIO(newline='')
        writer = csv.DictWriter(out, fieldnames=reader.fieldnames, lineterminator='\r\n')
        writer.writeheader()
        seen, changes = set(), []
        for row in reader:
            key = tuple(int(row[k]) for k in ('DD', 'MM', 'YYYY'))
            if key in weather:
                before = dict(row)
                for k, v in zip(('Tmin', 'Tmax', 'Rain'), weather[key]):
                    row[k] = str(v)
                seen.add(key)
                changes.append(dict(date=key, before=before, after=dict(row)))
            writer.writerow(row)
        assert seen == set(weather)
        files['283.met'] = ('\r\n'.join(lines[:at]) + '\r\n' + out.getvalue()).encode('cp1252')
        name = item['name'].replace('-snow-undrained-source', '-snow-boundary-event')
        target = a.output / name
        target.mkdir()
        for n, b in files.items():
            (target / n).write_bytes(b)
        q['cases'].append(dict(item, name=name, parent_source_case=item['name'],
                              input_inventory={n: H(b) for n, b in files.items()},
                              parent_input_inventory=item['input_inventory'], synthetic_weather_changes=changes,
                              explicit_state_parameter_delta=dict(SNOWINCO=[22., 0.]), primary_days=4,
                              cold_from_day=2, cold_to_day=4, warm_growth_observation_day=3,
                              native_observation_days=[1, 2, 3, 4], new_weather_or_active_snow_period_selected=True))
    path = a.output / 'INPUTS.json'
    path.write_bytes(json.dumps(q, indent=2).encode() + b'\n')
    print(q['status'], len(q['cases']), H(path.read_bytes()), flush=True)


if __name__ == '__main__':
    main()
