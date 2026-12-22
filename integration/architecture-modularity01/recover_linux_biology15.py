"""One Linux O0 recovery campaign using retained Git evidence and frozen owners.

This qualifies the manufactured WOFOST composition only. It neither admits its
prototype wrapper into canonical nor regenerates the first 471 fully evidenced days.
All mutable materializations and logs belong under a new --work directory.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import traceback
import zipfile

from recover_cancelled_biology15 import PRODUCER, DIGEST, authenticate_receipt

D = Path(__file__).resolve().parent
R = D.parents[1]
H = lambda body: hashlib.sha256(body).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--producer', type=Path, required=True)
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--work', type=Path, required=True)
    args = parser.parse_args()
    args.producer = args.producer.resolve()
    args.archive = args.archive.resolve()
    args.receipt = args.receipt.resolve()
    args.work = args.work.resolve()
    assert not args.work.exists(), 'No overwrite, implicit restart or automatic retry'
    assert not args.work.is_relative_to(args.producer)
    args.work.mkdir(parents=True)
    report = dict(status='RUNNING', events=[], automatic_retries=0,
                  original_prefix_days_reexecuted=0, suffix_days=list(range(472, 482)),
                  original_negative_role='CANCELLED_OUTER_JOB_RUNNING471_JOURNAL_NOT_FULL_PASS',
                  scope='Manufactured WOFOST active macro composition; no new canonical profile admission')

    def save():
        (args.work / 'LINUX_RECOVERY15.json').write_text(json.dumps(report, indent=2) + '\n')

    def git(*argv):
        return subprocess.check_output(['git', *argv], cwd=args.producer, text=True).strip()

    def call(label, argv):
        started = time.monotonic()
        with (args.work / (label + '.stdout')).open('wb') as stdout, (
                args.work / (label + '.stderr')).open('wb') as stderr:
            result = subprocess.run(list(map(str, argv)), cwd=args.producer,
                                    stdout=stdout, stderr=stderr,
                                    env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1',
                                         'PYTHONUTF8': '1', 'OMP_NUM_THREADS': '1'})
        report['events'].append(dict(label=label, argv=list(map(str, argv)),
                                     returncode=result.returncode, seconds=time.monotonic()-started))
        save()
        assert result.returncode == 0, label + ': failure retained; no automatic retry'

    def script(name, *argv):
        return [sys.executable, '-B', args.producer / 'integration/architecture-modularity01' / name, *argv]

    def checked_json(path, status):
        value = json.loads(path.read_bytes())
        assert value['status'] == status, (path, value['status'])
        return value

    save()
    try:
        assert sys.platform == 'linux', 'Loaded-image equivalence must be demonstrated on Linux'
        assert git('rev-parse', 'HEAD') == PRODUCER
        assert not git('status', '--porcelain'), 'Frozen source must be clean'
        assert H(args.archive.read_bytes()) == DIGEST
        receipt_hash = H(args.receipt.read_bytes())
        descriptor = authenticate_receipt(json.loads(args.receipt.read_bytes()))
        assert args.archive.stat().st_size == descriptor['size_in_bytes']
        report.update(producer_head=PRODUCER, original_archive_sha256=DIGEST,
                      receipt_sha256=receipt_hash,
                      helper_source_head=subprocess.check_output(
                          ['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip(),
                      helper_sha256={name: H((D / name).read_bytes()) for name in (
                          'recover_linux_biology15.py', 'recover_cancelled_biology15.py')})
        save()
        call('frozen-source-guard-tests', script('test_scope.py'))
        call('frozen-source-guard', script('verify_scope.py', '--output', args.work / 'SOURCE15.json'))
        # Materialize only the original bundle for authentication and normal build.
        # The recovery helper independently extracts and checks the full original.
        original = args.work / 'original-bundle'
        original.mkdir()
        with zipfile.ZipFile(args.archive) as archive:
            names = archive.namelist()
            assert len(names) == len(set(names)) and archive.testzip() is None
            for name in names:
                if not name.startswith('biology14/bundle/'):
                    continue
                assert (original / name).resolve().is_relative_to(original)
                assert not name.startswith(('/', '\\')) and ':' not in name
                assert ((archive.getinfo(name).external_attr >> 16) & 0o170000) != 0o120000
                archive.extract(name, original)
        old_bundle = original / 'biology14/bundle'
        sys.path[:0] = [str(args.producer / 'app/hybrid_water'),
                        str(args.producer / 'integration/architecture-modularity01')]
        from coherent_actor14 import authenticate, verify_equivalent
        old_meta, _, authority = authenticate(old_bundle)
        assert old_meta['build']['optimization'] == 'O0'
        report['original_actor_authority'] = authority
        save()
        # gfortran embeds compile/output-directory details in loaded ELF
        # sections under the retained debug/check flags. Rebuild at the exact
        # authenticated original output path so a byte-identical loaded image
        # is a meaningful recovery prerequisite, then retain an exact copy in
        # this run's artifact directory.
        retained_executable = Path(old_meta['build']['executable']).resolve()
        bundle = retained_executable.parent.parent
        runner_temp = Path(os.environ['RUNNER_TEMP']).resolve()
        assert bundle.is_relative_to(runner_temp), 'Authenticated build path outside runner temp'
        assert not bundle.exists(), 'Original build path already occupied; no overwrite'
        bundle.parent.mkdir(parents=True, exist_ok=True)
        call('normal-coherent-O0-build', [sys.executable, '-B',
             args.producer / 'tools/solute/run_water.py', '--macro-v5-crop-project',
             '--full-seasons', '--macro-biology', 'wofost', '--build-only',
             '--input', old_bundle / 'source' / old_meta['manifest_name'],
             '--output', bundle, '--kernel-opt', 'O0'])
        _, proof = verify_equivalent(old_bundle, bundle)
        report['exact_source_input_compiler_flags_and_loaded_image'] = proof
        retained_bundle = args.work / 'coherent-O0'
        shutil.copytree(bundle, retained_bundle)
        bundle = retained_bundle
        report['identity_build_path'] = str(retained_executable.parent.parent)
        report['retained_audit_copy'] = str(bundle)
        save()
        focus = args.work / 'focus'
        prefix = focus / 'two-days'
        call('current-first-two-cold-rollback-retry', script('focus_biology14.py',
             '--bundle', bundle, '--output', focus))
        checked_json(focus / 'FOCUS14.json', 'ACTUAL_JOINT_COLD_AND_REAL_REFUSAL_ROLLBACK_RETRY_PASS')
        call('current-public-negative-controls', script('preflight_biology14.py',
             '--bundle', bundle, '--origin', prefix / 'accepted-day-1.zip',
             '--output', args.work / 'preflight'))
        checked_json(args.work / 'preflight/PREFLIGHT14.json',
                     'ACTUAL_PUBLIC_SOURCE_PACKET_JOINT_HISTORY_PREFLIGHT_REFUSALS_PASS')
        recovered = args.work / 'recovered'
        call('single-prefix471-suffix472-481', [sys.executable, '-B',
             D / 'recover_cancelled_biology15.py', '--archive', args.archive,
             '--receipt', args.receipt, '--producer', args.producer,
             '--current', bundle, '--current-prefix', prefix, '--output', recovered, '--execute'])
        recovery = checked_json(recovered / 'RECOVERY15.json',
                     'ACTUAL_RECOVERED_PREFIX471_AND_SINGLE_SUFFIX_TO481_AUDIT_PASS')
        assert recovery['native_requests_executed'] == 10
        assert recovery['replayed_day472_matches_original_capsule'] is True
        full = recovered / 'suffix472-481'
        audit_path = args.work / 'AUDIT15.json'
        call('current-full-inherited-readback', script('audit_biology14.py',
             '--bundle', bundle, '--prefix', prefix, '--run', full, '--output', audit_path))
        audited = checked_json(audit_path, 'ACTUAL_FULL_JOINT_NATIVE_WEATHER_PHENOLOGY_ROOT_MASS_AUDIT_PASS')
        assert audited['days'] == 481
        call('literal-donor-source', script('prepare_donor14.py', '--output', args.work / 'donor-source'))
        call('full-independent-donor-and-negative', script('donor_biology14.py',
             '--bundle', bundle, '--prefix', prefix, '--run', full,
             '--source-cache', args.work / 'donor-source', '--output', args.work / 'donor'))
        donor = checked_json(args.work / 'donor/DONOR14.json',
                             'ACTUAL_FULL_CLASSIC_SOURCE_DONOR_ALL_OWNER_FIELDS_PASS')
        assert donor['days'] == 481
        # The suffix capsule already belongs to the current bundle. Prior daily
        # images are located by the authenticated INHERITED_SEGMENT14 manifest.
        # Thus the old-binding late-test waiver is neither needed nor applicable.
        call('current-late-cold-refusal-rollback-retry', script('late_biology14.py',
             '--bundle', bundle, '--prefix', prefix, '--run', full, '--output', args.work / 'late'))
        late = checked_json(args.work / 'late/LATE14.json',
                            'ACTUAL_LATE_JOINT_COLD_REFUSAL_FULL_ROLLBACK_RETRY_PASS')
        assert H(args.archive.read_bytes()) == DIGEST
        assert H(args.receipt.read_bytes()) == receipt_hash
        assert git('rev-parse', 'HEAD') == PRODUCER and not git('status', '--porcelain')
        report.update(status='ACTUAL_LINUX_O0_CANCELLED_PREFIX471_SINGLE_SUFFIX481_ALL_GATES_PASS',
                      accepted_days=481, recovered_native_requests=10,
                      full_joint_readback=audited['status'], independent_donor=donor['status'],
                      late_cold_refusal_rollback_retry=late['status'],
                      late_native_requests=len(late['events']),
                      prototype_wrapper_admitted=False, original_archive_unchanged=True)
    except Exception as error:
        report.update(status='ACTUAL_LINUX_RECOVERY_FAILURE_RETAINED', error=repr(error),
                      traceback=traceback.format_exc())
        raise
    finally:
        save()
    print(report['status'])


if __name__ == '__main__':
    main()
