"""Audit the original V3 trace, retaining its debugger wall-cap censor role."""
from contextlib import ExitStack
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

R = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'tests/nomacro_drainage'), str(R / 'tests/nomacro_scheduled_subsurface')]
from aquifer_exchange29_archives import Archive
from frost_boundary_git_archive import GitArchiveSource

SHA = lambda raw: hashlib.sha256(raw).hexdigest()


def scalars(items):
    result = {}
    for key, item in items.items():
        raw = bytes.fromhex(item['raw_little_endian_hex'])
        value = struct.unpack('<d' if len(raw) == 8 else '<i', raw)[0]
        assert math.isfinite(value) and value == item['value'], key
        result[key] = value
    return result


def audit(revision):
    with ExitStack() as stack:
        proof = GitArchiveSource(R, revision)
        store = Archive(proof, 'AQUIFER_EXCHANGE29_BRACKET_OBSERVATION_UBUNTU_O0_ORIGINAL_V1', stack)
        original = Archive(proof, 'AQUIFER_EXCHANGE29_BRACKET_FIRST_UBUNTU_O0_ORIGINAL_V1', stack)
        assert store.record['sha256'] == '186a5ff829406265b557181319e16e4693c750231fb6fbdd635a29df7345ee39'
        q = json.loads(store.get('observations/RESULT.json'))
        assert q['actual_observer'] == 'c8cdaec9280a04f4eb5d467ca83849f8a5fd8583'
        assert q['actual_original_binary_producer'] == 'efe54107a920d83d94690126c2853491b07d0a43'
        assert q['original_official_run'] == 46726858897 and q['original_official_artifact'] == 15530048420
        assert q['original_checkpoint_day'] == 1053
        assert q['original_checkpoint_sha256'] == SHA(original.get('runtime/soil-transfer-full/continuation/accepted-column-1-day-1053.zip'))
        assert q['original_BUILD_sha256'] == SHA(original.get('compiled/soil-transfer/bundle/BUILD.json'))
        assert q['compiler_executions'] == q['qualified_original_primary_days_repeated'] == 0
        assert q['selected_attempted_model_days'] == len(q['contexts']) == 2
        assert not q['original_source_BUILD_or_native_envelopes_rewritten']
        assert not q['original_executable_file_or_physical_state_rewritten']
        control, observed = q['contexts']
        assert control['kind'] == 'original-cold-control' and not control['instrumented']
        assert observed['kind'] == 'original-cold-gdb-observation' and observed['instrumented']
        assert not control['original_process_returned'] and not observed['original_process_returned']
        assert observed['error'] == "TimeoutError('Model wall cap 600s')" and observed['seconds'] >= 600
        for item in q['contexts']:
            root = 'observations/' + item['kind'] + '/original/'
            stdout = store.get(root + 'donor.stdout')
            assert b'HYBRID_READY' in stdout and b'HYBRID_DAY_RETURN' not in stdout
        assert b'Implicit original retry reached clock resolution' in store.get('observations/original-cold-control/original/donor.stderr')
        raw = store.get('observations/original-cold-gdb-observation/actual-persisted-v3-mark-and-choice.jsonl')
        rows = [json.loads(line) for line in raw.splitlines()]
        assert len(rows) == observed['actual_observation_records'] == 4207
        choices = []; marks = 0; lost_flags = 0; midpoints = 0; endpoints = 0
        for row in rows:
            assert not row['original_physical_or_numerical_state_written_by_observer']
            assert not row['original_function_called_by_observer']
            before, after = scalars(row['before']), scalars(row['after'])
            if row['kind'] == 'actual-persisted-v3-mark':
                arguments = scalars(row['original_arguments'])
                expected = bool(arguments['rejected']) and arguments['limit'] < .5 * math.ulp(arguments['stock'])
                assert bool(after['mass_limited']) == expected
                marks += 1
            else:
                assert row['kind'] == 'actual-persisted-v3-retry-choice'
                assert before['dt'] > 0 and before['fact_dt_fldect'] == 3
                prior = row['actual_prior_mark_summary']
                assert prior['mark_calls'] > 0
                scalars(prior['last_original_arguments'])
                if prior['returned_mass_limited_true'] and not before['mass_limited']:
                    lost_flags += 1
                if before['bracket_phase'] == 1:
                    assert 0 < before['original_lower'] < before['dt']
                    expected = before['original_lower']; endpoints += 1
                    assert after['bracket_phase'] == 0 and after['original_lower'] == 0
                else:
                    assert before['bracket_phase'] == 0 and before['original_lower'] == 0
                    lower = before['dt'] / before['fact_dt_fldect']
                    if before['mass_limited']:
                        expected = .5 * (before['dt'] + lower); midpoints += 1
                        assert lower < expected < before['dt']
                        assert after['bracket_phase'] == 1 and after['original_lower'] == lower
                    else:
                        expected = lower
                        assert after['bracket_phase'] == 0 and after['original_lower'] == 0
                assert after['dt'] == expected and not after['mass_limited']
                for key in before.keys() - {'dt', 'mass_limited', 'bracket_phase', 'original_lower'}:
                    assert row['before'][key] == row['after'][key], key
                choices.append(dict(dt_before=before['dt'], dt_after=after['dt'], tcum=before['tcum'],
                                    phase_before=before['bracket_phase'], prior_mark_calls=prior['mark_calls']))
        assert marks == 4096 and len(choices) == 111 and midpoints + endpoints == 111
        assert lost_flags == 0 and all(row['before']['mass_limited']['value'] for row in rows if row['kind'].endswith('retry-choice'))
        return dict(status='ORIGINAL_V3_CONTROL_CLOCK_FAILURE_AND_CENSORED_DEBUGGER_TRACE_INDEPENDENTLY_VERIFIED_NO_FULL_PASS',
                    archive_source=revision, actual_controller_sha256=SHA(Path(__file__).read_bytes()),
                    original_trace_sha256=SHA(raw), sampled_marks=marks, actual_retry_choices=len(choices),
                    midpoint_choices=midpoints, original_endpoint_choices=endpoints, observed_lost_mass_flags=lost_flags,
                    original_control_status='CLOCK_RESOLUTION_REFUSAL', debugger_status='CENSORED_AT_600_SECONDS',
                    choices=choices, accepted_day1054=False, full_period_passes=0,
                    inference='The sampled V3 retry trigger and midpoint/original-endpoint sequence operate as implemented. No sampled lost flag supports a sticky-flag change. The censored prefix does not establish the final instrumented outcome or failure of every possible trial.',
                    model_executions=0, compiler_executions=0, canonical_admission=False)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--revision', required=True); p.add_argument('--output', type=Path, required=True)
    a = p.parse_args(); result = audit(a.revision)
    with a.output.open('x', encoding='utf8') as stream: stream.write(json.dumps(result, indent=2) + '\n')
    print(result['status'], flush=True)
