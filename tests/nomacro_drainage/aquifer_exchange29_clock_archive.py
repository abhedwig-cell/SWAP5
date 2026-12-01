"""Read exact original failed-trial doubles; success is observation, never admission."""
from contextlib import ExitStack
from decimal import Decimal, localcontext
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'tests/nomacro_drainage'), str(R / 'tests/nomacro_scheduled_subsurface'), str(R / 'app/hybrid_water')]
from aquifer_exchange29_archives import Archive
from frost_boundary_git_archive import GitArchiveSource

SHA = lambda raw: hashlib.sha256(raw).hexdigest()


def audit(revision):
    with ExitStack() as stack:
        proof = GitArchiveSource(R, revision)
        store = Archive(proof, 'AQUIFER_EXCHANGE29_ORIGINAL_CLOCK_OBSERVATION_UBUNTU_O0_V1', stack)
        original = Archive(proof, 'AQUIFER_EXCHANGE29_FIRST_UBUNTU_O0_ORIGINAL_V1', stack)
        q = json.loads(store.get('observations/RESULT.json'))
        assert store.record['sha256'] == '342c62d2d5e808fd7f9233c727ae60105f1d5884438c207185f77845e3636453'
        assert q['status'] == 'OBSERVATION_ONLY_TWO_ORIGINAL_COLD_DAY1054_ATTEMPTS_RECORDED_NOT_MODEL_QUALIFICATION'
        assert q['actual_original_binary_producer'] == '178c3e8321490800961830ea38704841703ff936'
        assert q['original_official_run'] == 46707873091 and q['original_official_artifact'] == 15520682007
        assert q['original_checkpoint_day'] == 1053
        assert q['original_checkpoint_sha256'] == SHA(original.get('runtime/soil-transfer-full/continuation/accepted-column-1-day-1053.zip'))
        assert q['original_BUILD_sha256'] == SHA(original.get('compiled/soil-transfer/bundle/BUILD.json'))
        assert q['compiler_executions'] == q['qualified_original_primary_days_repeated'] == 0
        assert q['selected_attempted_model_days'] == 2 and len(q['contexts']) == 2
        for item, name in zip(q['contexts'], ['original-cold-control', 'original-cold-gdb-observation']):
            assert item['kind'] == name and not item['original_process_returned']
            root = 'observations/' + name
            stdout = store.get(root + '/original/donor.stdout')
            stderr = store.get(root + '/original/donor.stderr')
            assert b'HYBRID_READY' in stdout and b'HYBRID_DAY_RETURN' not in stdout
            assert b'Implicit original retry reached clock resolution' in stderr
        raw = store.get('observations/original-cold-gdb-observation/original-candidate-terms.jsonl')
        records = [json.loads(line) for line in raw.splitlines()]
        assert len(records) == q['contexts'][1]['actual_observation_records'] == 33
        terms = []; retry = []
        with localcontext() as precision:
            precision.prec = 80
            for record in records:
                assert record['original_physical_state_written_by_observer'] is False
                fields = {}
                for key, value in record['original_candidate_scalars'].items():
                    native = struct.unpack('<d', bytes.fromhex(value['raw_little_endian_hex']))[0]
                    assert math.isfinite(native) and native == value['value']
                    fields[key] = native
                assert fields['tcum'] == 0 and fields['t1900'] == fields['budget_start'] == 38309
                assert fields['budget_total'] == 0 and fields['fact_dt_fldect'] == 3
                if record['kind'] == 'original-returned-complete-receipt':
                    assert record['original_function_called_by_observer'] is False
                    values = struct.unpack('<28d', bytes.fromhex(record['actual_original_28_double_terms_hex']))
                    assert list(values) == record['actual_original_28_double_terms'] and all(map(math.isfinite, values))
                    residual = sum(map(Decimal.from_float, values))
                    limit = Decimal('1e-10') * Decimal.from_float(fields['dt'])
                    assert abs(residual) > limit
                    terms.append(dict(dt=fields['dt'], exact_exported_double_sum=str(residual),
                                      unchanged_elapsed_day_limit=str(limit), exceeds_limit=True,
                                      original_soil_stock_ulp_cm=math.ulp(values[16]),
                                      limit_below_half_original_soil_stock_ulp=limit < Decimal.from_float(math.ulp(values[16])) / 2))
                else:
                    assert record['kind'] == 'original-next-retry'
                    for value in record['original_34_node_arrays_hex'].values():
                        assert len(bytes.fromhex(value)) == 34 * 8
                        assert all(map(math.isfinite, struct.unpack('<34d', bytes.fromhex(value))))
                    retry.append(fields)
        assert len(terms) == 24 and len(retry) == 9
        assert all(v['limit_below_half_original_soil_stock_ulp'] for v in terms)
        assert all(b['dt'] == a['dt'] / 3 for a, b in zip(retry, retry[1:]))
        floor = 8 * math.ulp(retry[-1]['t1900'])
        assert retry[-1]['dt'] > floor and retry[-1]['dt'] / 3 <= floor
        return dict(status='INDEPENDENT_ORIGINAL_DAY1054_CONTROL_AND33_DEBUGGER_RECORDS_CONFIRM_RETRY_TO_UNCHANGED_CLOCK_FLOOR_NOT_QUALIFIED',
                    archive_source=revision, actual_controller_sha256=SHA(Path(__file__).read_bytes()),
                    original_trace_sha256=SHA(raw), original_attempts=2, original_accepted_day1054=False,
                    original_returned_candidate_terms=terms, original_retry_scalars=retry, unchanged_clock_floor_days=floor,
                    inference='All sampled complete receipts fail the elapsed-day guard while its limit is below half a stock ULP; repeated reduction worsens this precision scale. This does not prove that every possible trial or every other timestep fails.',
                    model_executions=0, compiler_executions=0, canonical_admission=False)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--revision', required=True); p.add_argument('--output', type=Path, required=True)
    a = p.parse_args(); q = audit(a.revision)
    with a.output.open('x', encoding='utf8') as stream: stream.write(json.dumps(q, indent=2) + '\n')
    print(q['status'], flush=True)
