"""Compare a current completed Andelst history to the literal retained release actor."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import zipfile

R = Path(__file__).resolve().parents[2]
RELEASE = '63ca89974a4b2d0552c462d410a18ea977a0eaed'
PREFIX = 'integration/release-consolidation01/raw/'
H = lambda b: hashlib.sha256(b).hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], cwd=R)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--checkpoint', type=Path, required=True)
    p.add_argument('--opt', choices=('O0','O2'), required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    manifest_raw = git('show', RELEASE + ':' + PREFIX + 'MANIFEST.json')
    manifest = json.loads(manifest_raw)
    actor = ('consolidation-O0/B-continuation/continued-full/latest-accepted.zip' if a.opt == 'O0'
             else 'consolidation-O2/B/macro-release06-evidence/public-run/latest-accepted.zip')
    member = manifest['members'][actor]
    locator = manifest['objects'][member['sha256']]
    part_path = PREFIX + locator['part']
    part = git('show', RELEASE + ':' + part_path)
    part_record = next(row for row in manifest['parts'] if row['path'] == locator['part'])
    assert H(part) == part_record['sha256'] and len(part) == part_record['bytes']
    with zipfile.ZipFile(io.BytesIO(part)) as archive:
        assert archive.testzip() is None
        old_zip = archive.read(locator['member'])
    assert H(old_zip) == member['sha256'] and len(old_zip) == member['bytes']
    current_zip = a.checkpoint.read_bytes()
    def unpack(raw):
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            return json.loads(z.read('record.json')), z.read('native.bin')
    old, old_native = unpack(old_zip)
    current, current_native = unpack(current_zip)
    assert old['day'] == current['day'] == 481
    native_equal = old_native == current_native
    history_equal = old['rows'] == current['rows']
    result = dict(status='PASS' if native_equal and history_equal else 'ACTUAL_DIFFERENCE_RETAINED',
        optimization=a.opt, actual_days=481, retained_release_ref=RELEASE,
        original_logical_member=actor, original_checkpoint_sha256=member['sha256'],
        manifest_git_blob=git('rev-parse', RELEASE+':'+PREFIX+'MANIFEST.json').decode().strip(),
        manifest_sha256=H(manifest_raw), original_CAS_locator=locator,
        original_part_git_blob=git('rev-parse', RELEASE+':'+part_path).decode().strip(),
        original_part_sha256=H(part), current_checkpoint=str(a.checkpoint.resolve()),
        current_checkpoint_sha256=H(current_zip), complete_native_byte_exact=native_equal,
        complete_481_day_physical_history_exact=history_equal,
        current_native_sha256=H(current_native), original_native_sha256=H(old_native),
        original_binding_rebound=False, full_checkpoint_envelopes_compared_as_physics=False,
        scope='Preservation of registered potential-wall-v5 water trajectory; no new model, thermal, full source crop-season or historical-equivalence qualification')
    a.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(result['status'], 'native', native_equal, 'full physical history', history_equal)
    assert result['status'] == 'PASS'


if __name__ == '__main__':
    main()
