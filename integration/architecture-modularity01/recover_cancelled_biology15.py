"""One authenticated cancelled-prefix recovery; no ordinary restart waiver.

Receipt format: {run: raw REST run, jobs: raw REST jobs, artifacts: raw REST
artifacts}. The original archive/journal are retained without rewriting. Default
execution prepares and audits a distinct seed only; --execute permits one suffix.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import traceback
import zipfile

RUN = 50019478567
JOB = 154188986125
ARTIFACT = 17105314315
ACTOR = 'e4425926f3deb5a2a555b76b5c3ee1b05fa075f0'
PRODUCER = '62e3a784ca69ed59e0b6297a7d3cb31aa8aa2fef'
DIGEST = 'e6aa02d5c42ce0b4eeb449230463ee5e0858e96827d5ee44b596c9c8039ee37d'
H = lambda body: hashlib.sha256(body).hexdigest()


def authenticate_receipt(receipt):
    run = receipt['run']
    assert run['id'] == RUN and run['head_sha'] == ACTOR
    assert run['status'] == 'completed'
    job = next(row for row in receipt['jobs']['jobs'] if row['id'] == JOB)
    assert job['run_id'] == RUN and job['name'] == 'biology-macro-seasons (O0, wofost)'
    assert job['status'] == 'completed' and job['conclusion'] == 'cancelled'
    artifact = next(row for row in receipt['artifacts']['artifacts'] if row['id'] == ARTIFACT)
    assert artifact['name'] == 'arch-mod14-wofost-O0'
    assert artifact['workflow_run']['id'] == RUN
    assert artifact['workflow_run']['head_sha'] == ACTOR
    assert artifact['digest'] == 'sha256:' + DIGEST
    return artifact


def validate_boundary(journal, record, rows, soil, crop, execution, last):
    # This is intentionally a single observed publication race, not a generic
    # permission to advance a failed or incomplete journal.
    assert journal['status'] == 'RUNNING' and journal['requested_days'] == 481
    assert journal['accepted_day'] == 471 and record['day'] == 472
    assert record['day'] == journal['accepted_day'] + 1
    assert journal['binding'] == record['binding']
    assert len(record['rows']) == record['day'] and rows == record['rows']
    assert [row['day'] for row in rows] == list(range(1, 473))
    assert H(soil) == record['native_sha256'] == rows[-1]['native_sha256']
    assert H(crop) == record['biology_sha256'] == rows[-1]['biology_sha256']
    assert soil == (last / 'native.bin').read_bytes()
    assert crop == (last / 'native.bin-crop.bin').read_bytes()
    assert execution['day'] == 472 and execution['binding'] == record['binding']
    assert execution['returncode'] == 0 and execution['censored'] is False
    assert execution['seconds'] <= execution['limit_seconds'] == 20
    assert execution['deadline_includes_process_creation'] is True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('archive', 'receipt', 'producer', 'current', 'current-prefix', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--execute', action='store_true')
    args = parser.parse_args()
    assert not args.output.exists(), 'Recovery output must be new'
    args.output.mkdir(parents=True)
    report = dict(status='RUNNING', automatic_retries=0, full_period_reexecuted=False,
                  original_archive_sha256=H(args.archive.read_bytes()), events=[])

    def save():
        (args.output / 'RECOVERY15.json').write_text(json.dumps(report, indent=2) + '\n')

    save()
    try:
        receipt = json.loads(args.receipt.read_bytes())
        descriptor = authenticate_receipt(receipt)
        assert report['original_archive_sha256'] == DIGEST
        assert args.archive.stat().st_size == descriptor['size_in_bytes']
        actual_head = subprocess.check_output(
            ['git', 'rev-parse', 'HEAD'], cwd=args.producer, text=True).strip()
        assert actual_head == PRODUCER, 'Use the frozen actual coherent producer'
        assert not subprocess.check_output(['git', 'status', '--porcelain'], cwd=args.producer)
        sys.path[:0] = [str(args.producer / 'app/hybrid_water'),
                        str(args.producer / 'integration/architecture-modularity01')]
        from coherent_actor14 import verify_equivalent
        from macro_biology14 import verify_bundle, joint_checkpoint
        from audit_biology14 import audit

        retained = args.output / 'retained'
        retained.mkdir()
        with zipfile.ZipFile(args.archive) as archive:
            assert archive.testzip() is None
            names = archive.namelist()
            assert len(names) == len(set(names))
            for name in names:
                assert (retained / name).resolve().is_relative_to(retained.resolve())
                assert not name.startswith(('/', '\\')) and ':' not in name
                assert (archive.getinfo(name).external_attr >> 16) & 0o170000 != 0o120000
            archive.extractall(retained)
        old = retained / 'biology14'
        previous = old / 'bundle'
        prefix = old / 'focus/two-days'
        run = old / 'full481'
        old_meta, proof = verify_equivalent(previous, args.current)
        current_meta, _ = verify_bundle(args.current)
        assert current_meta['build']['optimization'] == 'O0'
        assert current_meta['native_limit_seconds'] == 20
        journal = json.loads((run / 'RESULT.json').read_bytes())
        original_journal_hash = H((run / 'RESULT.json').read_bytes())
        capsule = run / 'latest-accepted.zip'
        with zipfile.ZipFile(capsule) as checkpoint:
            assert set(checkpoint.namelist()) == {'native.bin', 'biology.bin', 'record.json'}
            record = json.loads(checkpoint.read('record.json'))
            soil, crop = checkpoint.read('native.bin'), checkpoint.read('biology.bin')
        rows = [json.loads(line) for line in (run / 'daily.jsonl').read_text().splitlines()]
        last = run / 'day-0472'
        execution = json.loads((last / 'NATIVE_EXECUTION14.json').read_bytes())
        validate_boundary(journal, record, rows, soil, crop, execution, last)
        assert record['binding'] == old_meta['binding']
        for day in (1, 2):
            for name in ('native.bin', 'native.bin-initial.bin', 'native.bin-crop.bin',
                         'native.bin-crop-initial.bin'):
                assert (prefix / f'day-{day:04d}' / name).read_bytes() == (
                    args.current_prefix / f'day-{day:04d}' / name).read_bytes()
        assert (prefix / 'daily.jsonl').read_bytes() == (args.current_prefix / 'daily.jsonl').read_bytes()
        audited = audit(previous, prefix, run, False, False, args.current)
        assert audited['status'] == 'ACTUAL_PREFIX_READBACK_PASS' and audited['days'] == 472
        seed = args.output / 'distinct-source-image-proved-seed-472.zip'
        joint_checkpoint(seed, last / 'native.bin', last / 'native.bin-crop.bin',
                         dict(record, binding=current_meta['binding']))
        inherited = dict(role='EXACT_IMAGE_TEST_ONLY_WOFOST_RESUMPTION_NOT_NEW_FULL_RUN',
                         through_day=472, previous_run=str(run.resolve()),
                         previous_prefix=str(prefix.resolve()), original_outer_cancelled=True,
                         original_running_journal_accepted_day=471,
                         original_journal_sha256=original_journal_hash,
                         source_and_execution_image_authority=proof,
                         all_accepted_prior_days_readback=audited,
                         original_capsule_sha256=H(capsule.read_bytes()),
                         distinct_test_seed_sha256=H(seed.read_bytes()),
                         public_wrong_build_fence_unchanged=True)
        report.update(status='AUTHENTICATED_CANCELLED_PREFIX472_AUDITED_SEED_PREPARED',
                      inherited_authority=inherited, remaining_days=list(range(473, 482)),
                      receipt_sha256=H(args.receipt.read_bytes()), native_requests_executed=0)
        save()
        if args.execute:
            suffix = args.output / 'suffix473-481'
            command = [sys.executable, '-B', args.producer / 'tools/solute/run_water.py',
                       '--macro-v5-crop-project', '--full-seasons', '--macro-biology', 'wofost',
                       '--build-bundle', args.current, '--restart', seed, '--output', suffix]
            with (args.output / 'suffix.stdout').open('wb') as stdout, (
                    args.output / 'suffix.stderr').open('wb') as stderr:
                result = subprocess.run(list(map(str, command)), cwd=args.producer,
                                        stdout=stdout, stderr=stderr,
                                        env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'})
            report['events'].append(dict(argv=list(map(str, command)), returncode=result.returncode))
            if suffix.exists():
                (suffix / 'INHERITED_SEGMENT14.json').write_text(json.dumps(inherited, indent=2) + '\n')
            save()
            assert result.returncode == 0, 'Suffix failed; do not retry automatically'
            final = json.loads((suffix / 'RESULT.json').read_bytes())
            assert final['status'] == 'FULL_ORIGINAL_PERIOD_COMPLETED' and final['accepted_day'] == 481
            assert [row['day'] for row in final['day_routes']] == list(range(473, 482))
            assert all(row['seconds'] <= row['limit_seconds'] == 20 and not row['censored']
                       and row['returncode'] == 0 and row['deadline_includes_process_creation']
                       for row in final['day_routes'])
            full_audit = audit(args.current, args.current_prefix, suffix)
            assert full_audit['days'] == 481
            report.update(status='ACTUAL_RECOVERED_PREFIX472_AND_SINGLE_SUFFIX_TO481_AUDIT_PASS',
                          native_requests_executed=9, full_audit=full_audit,
                          independent_donor_and_late_current_gates='STILL_REQUIRED')
        assert H(args.archive.read_bytes()) == DIGEST
        assert H((run / 'RESULT.json').read_bytes()) == original_journal_hash
        assert H(capsule.read_bytes()) == inherited['original_capsule_sha256']
    except Exception as error:
        report.update(status='ACTUAL_RECOVERY_FAILURE_RETAINED', error=repr(error),
                      traceback=traceback.format_exc())
        raise
    finally:
        save()
    print(report['status'])


if __name__ == '__main__':
    main()
