"""Source-only Snow/crop input factory; exact accepted crop inputs, no model calls."""
from pathlib import Path
import argparse, hashlib, json, re, subprocess

R = Path(__file__).resolve().parents[2]
H = lambda b: hashlib.sha256(b).hexdigest()
PARENT_DATA = '076d4bab0e510d51cc36af163ec26a361456d5b6'
PARENT_CANONICAL = '557eddb496e9b65b2a21b3debafa440a703fbfdc'
PREFIX = 'integration/f-ci/nomacro-complete01/'
ARCHIVE = 'SWKMEAN66_ORIGINAL_LABELLED_CROP_BOUNDARY_INPUT_DELTAS_SOURCE_REFUSALS_AND_ACTUAL_OBSERVER_ROLES_RAW_V1'
MANIFEST_SHA = '07e25b76947dd51b1e4b7441af7100fe70aec54ebd77ae4afcaee16694a0191d'


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--parent-inputs', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    g = lambda *v: subprocess.check_output(['git', *v], cwd=R)
    head = g('rev-parse', 'HEAD').decode().strip()
    assert not g('status', '--porcelain=v1', '--untracked-files=all', '--ignored')
    assert not a.output.exists()
    raw = (a.parent_inputs / 'INPUTS.json').read_bytes()
    assert H(raw) == MANIFEST_SHA
    archive = json.loads(g('cat-file', 'blob', PARENT_DATA + ':' + PREFIX + ARCHIVE + '.json'))
    assert archive['members']['actual-new-inputs/INPUTS.json'] == dict(bytes=len(raw), sha256=H(raw))
    parent = json.loads(raw)
    selected = [q for q in parent['cases'] if q['bottom'] in (5,6,8) and q['axis'] == 'ordinary'
                and q['temperature_route'] == 'numerical' and q['kind'] in ('water', 'conservative-cde')]
    assert len(selected) == 12 and {q['crop_type'] for q in selected} == {1, 2}
    a.output.mkdir()
    report = dict(status='SOURCE_ONLY_SNOW_LOWER_BOUNDARY69_INPUTS_NO_RUNTIME_SELECTION', actual_factory_source=head,
                  actual_parent_canonical=PARENT_CANONICAL, parent_data=PARENT_DATA,
                  parent_manifest_sha256=MANIFEST_SHA, parent_manifest_member='actual-new-inputs/INPUTS.json',
                  parent_archive=ARCHIVE, cases=[], compiler_executions=0, model_executions=0,
                  active_weather_or_model_period_selected=False, historical_field_calibration=False,
                  role='LABELLED_SYNTHETIC_SOFTWARE_FIXTURES_NOT_ORIGINAL_FIELD_CASES',
                  excluded_SWTILL1_SWBOTB9_model_or_negative_selections=0, canonical_admission=False)
    for q in selected:
        source = a.parent_inputs / q['name']
        original = {n: (source / n).read_bytes() for n in q['input_inventory']}
        assert all(H(b) == q['input_inventory'][n] for n, b in original.items())
        name = q['name'] + '-snow-undrained-source'
        inventories = {}
        for mean in (7, 2):
            files = dict(original)
            text = files['swap.swp'].decode('cp1252')
            text, count = re.subn(r'(?mi)^([ \t]*SWSNOW[ \t]*=[ \t]*)0(?=[ \t]*(?:!|$))',
                                  lambda m: m[1] + '1', text)
            assert count == 1
            text, count = re.subn(r'(?mi)^([ \t]*SWDRA[ \t]*=[ \t]*)[01](?=[ \t]*(?:!|$))', lambda m: m[1] + '0', text)
            assert count == 1
            if mean == 2:
                text, count = re.subn(r'(?mi)^([ \t]*SWKMEAN[ \t]*=[ \t]*)7(?=[ \t]*(?:!|$))',
                                      lambda m: m[1] + '2', text)
                assert count == 1
                # This is the original managed Snow native-parent control. It does
                # not claim the corrected WOFOST root-unit physical reference.
                control = json.loads(files.pop('mean7-crop-reference.json'))
                crop_file = control['crop_file']
                crop_text = files[crop_file].decode('cp1252')
                key = control['timing_override']['selector']
                original_value = control['timing_override']['original']
                crop_text, count = re.subn(r'(?mi)^([ \t]*' + key + r'[ \t]*=[ \t]*)0(?=[ \t]*(?:!|$))',
                                          lambda m: m[1] + str(original_value), crop_text)
                assert count == 1
                files[crop_file] = crop_text.encode('cp1252')
                assert H(files[crop_file]) == control['original_crop_sha256']
            files['swap.swp'] = text.encode('cp1252')
            target = a.output / ('mean' + str(mean)) / name
            target.mkdir(parents=True)
            for n, b in files.items():
                assert Path(n).name == n
                (target / n).write_bytes(b)
            inventories[mean] = {n: H(b) for n, b in files.items()}
        report['cases'].append(dict(q, name=name, parent_case=q['name'], drainage=0, original_boundary_values_unchanged=False, original_boundary_tables_unchanged=True,
                                   input_inventory=inventories[7], mean2_source_only_inventory=inventories[2],
                                   parent_input_inventory=q['input_inventory'], explicit_source_delta=dict(SWSNOW=[0, 1], SWDRA=[q['drainage'], 0]),
                                   mean2_native_parent_control_delta=dict(SWKMEAN=[7, 2], removed_control='mean7-crop-reference.json', restored_original_crop_sha256=q['original_crop_sha256'], restored_original_emergence_timing=True),
                                   mean2_native_parent_is_corrected_WOFOST_reference=False,
                                   new_weather_or_active_snow_period_selected=False))
    out = a.output / 'INPUTS.json'
    out.write_bytes(json.dumps(report, indent=2).encode() + b'\n')
    print(report['status'], len(report['cases']), H(out.read_bytes()), flush=True)


if __name__ == '__main__':
    main()
