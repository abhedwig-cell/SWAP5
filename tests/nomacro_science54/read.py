"""Independent native-word ownership reader; never compile or execute a model."""
import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[2]
H = lambda b: hashlib.sha256(b).hexdigest()


def assess(blobs, claimed):
    n = 34
    count = 14*n+14
    data = {}
    for name, body in blobs.items():
        assert len(body) == 8+count*8
        assert struct.unpack_from('<q', body)[0] == n
        row = struct.unpack_from('<'+str(count)+'d', body, 8)
        assert all(map(math.isfinite, row)), name
        data[name] = row
    origin = data['accepted-origin']
    dirty = data['dirty-trial']
    rejected = data['original-refusal']
    restored = data['caller-restored']
    retry = data['root-revalidated']
    physical = 2*n+2
    assert dirty[:2*n] != origin[:2*n]
    assert rejected[:physical] == restored[:physical] == origin[:physical]
    assert rejected[physical:] == restored[physical:] == dirty[physical:]
    assert rejected[physical:] != origin[physical:]
    assert blobs['root-revalidated'] == blobs['accepted-origin']
    assert claimed['physical_restore_exact'] is True
    assert claimed['full_private_inventory_qualified'] is False
    assert claimed['public_revalidation_guard_qualified'] is False
    assert claimed['whole_SWAP_energy_qualified'] is False
    assert claimed['historical_scientific_equivalence'] == 'NOT_QUALIFIED'
    assert claimed['accepted_model_intervals'] == claimed['accepted_model_days'] == 0
    assert claimed['excluded_pair_actual_selections'] == 0
    blocks = [('qrot', 'cm/day'), ('qpotrot', 'cm/day'), ('qredrwu', 'cm/day'),
              ('hroot', 'cm'), ('mroot', 'cm2/day'), ('mflux', 'cm2/day'),
              ('alpwet', '1'), ('alpdry', '1'), ('alpsol', '1'),
              ('alpfrs', '1'), ('alptot', '1'), ('UpwPot', 'cm/day')]
    changes = {}
    for i, (name, unit) in enumerate(blocks):
        begin = physical+i*n
        changes[name] = dict(unit=unit, maximum_absolute_change=max(
            abs(a-b) for a,b in zip(rejected[begin:begin+n], origin[begin:begin+n])))
    changes['PP'] = dict(unit='cm', maximum_absolute_change=abs(rejected[-5]-origin[-5]))
    changes['PL'] = dict(unit='cm', maximum_absolute_change=abs(rejected[-4]-origin[-4]))
    changes['c_top_active'] = dict(unit='kg/m3', maximum_absolute_change=max(
        abs(a-b) for a,b in zip(rejected[-3:], origin[-3:])))
    return changes


def main(directory, output):
    assert not subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT)
    actual = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT).decode().strip()
    build = json.loads((directory/'BUILD.json').read_bytes())
    result = json.loads((directory/'RESULT.json').read_bytes())
    assert len(build['executions']) == 3
    assert [r['label'] for r in build['executions']] == ['compile-newton_wrapper','link','component']
    assert all(r['exit_code'] == 0 for r in build['executions'])
    assert build['inherited_original_O2_objects'] == 62
    assert build['observation_complete_inverse'] is True
    assert build['complete_input_edit_inverse_exact'] is True
    assert build['manufactured_start_at_original_grass_cropstart'] == '2004-01-01'
    assert build['manufactured_fixed_irrigation_disabled'] is True
    assert build['observed_head_reuse']['wrapper_change_only'] == 'manufactured origin h=-4400 to -100 cm'
    exe = directory/'micro-oxygen-refusal.exe'
    assert H(exe.read_bytes()) == result['executable_sha256']
    marker = (directory/'case/actual-refusal.txt').read_text().split()
    assert marker[0] == 'T' and int(marker[1]) == 2 and float(marker[2]) == .01 and int(marker[3]) == 1
    names = ('accepted-origin', 'dirty-trial', 'original-refusal', 'caller-restored', 'root-revalidated')
    blobs = {name:(directory/'case'/(name+'.bin')).read_bytes() for name in names}
    for name, body in blobs.items():
        row = result['snapshots'][name]
        assert row['sha256'] == H(body) and row['bytes'] == len(body)
    changes = assess(blobs, result)
    controls = []
    bad = copy.deepcopy(blobs)
    bad['root-revalidated'] = bad['original-refusal']
    try:
        assess(bad, result)
    except AssertionError:
        controls.append('Dirty trial presented as revalidation rejected')
    else:
        raise AssertionError('False repair accepted')
    for key in ('full_private_inventory_qualified', 'public_revalidation_guard_qualified', 'whole_SWAP_energy_qualified'):
        bad = dict(result, **{key:True})
        try:
            assess(blobs, bad)
        except AssertionError:
            controls.append('Unsupported '+key+' rejected')
        else:
            raise AssertionError('Scope promotion accepted')
    report = dict(status='INDEPENDENT_ORIGINAL_MICRO_OXYGEN_LOCAL_REFUSAL_AND_OBSERVED_REVALIDATION_PASS',
                  actual_reader_source=actual, actual_reader_sha256=H(Path(__file__).read_bytes()),
                  original_actual_build_source=build['actual_binary_source'],
                  original_actual_method_source=build['actual_source'],
                  original_BUILD_sha256=H((directory/'BUILD.json').read_bytes()),
                  native_snapshots=result['snapshots'], observed_component_changes=changes,
                  false_claim_controls=controls,
                  physical_four_primary_restore_exact=True,
                  derived_root_outputs_not_automatically_restored=True,
                  explicit_root_revalidation_observed_native_image_exact=True,
                  observed_double_words_per_image=490,
                  private_module_allocation_descriptors_and_all_caches_observed=False,
                  direct_retry_Newton_solution_qualified=False,
                  public_revalidation_guard_qualified=False,
                  original_B1_numerical_defect_established=False,
                  whole_SWAP_energy_qualified=False,
                  historical_scientific_equivalence='NOT_QUALIFIED',
                  compiler_executions=0, model_executions=0, excluded_pair_actual_selections=0)
    output.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(json.dumps({k:v for k,v in report.items() if k not in ('native_snapshots', 'observed_component_changes')}))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--directory', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    main(a.directory, a.output)
