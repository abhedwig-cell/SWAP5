"""Verify bounded release metadata against retained Git bytes; no model calls."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import subprocess
import zipfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', default='.')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    manifest_bytes = (here / 'RELEASE_MANIFEST.json').read_bytes()
    m = json.loads(manifest_bytes)

    def git(*parts):
        return subprocess.check_output(['git', '-C', args.repo, *parts])

    def blob(ref, path):
        return git('show', ref + ':' + path)

    def sha(data):
        return hashlib.sha256(data).hexdigest()

    a = m['artifact']
    base = a['retained_ref']
    archive = blob(base, a['path'])
    assert len(archive) == a['bytes']
    assert sha(archive) == a['sha256']
    assert git('rev-parse', base + ':' + a['path']).decode().strip() == a['git_blob']
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        names = z.namelist()
        assert len(names) == len(set(names)) == a['members']
        assert z.testzip() is None
        for n in names:
            p = PurePosixPath(n)
            assert not p.is_absolute() and '..' not in p.parts
            assert '\\' not in n and ':' not in n
        embedded = json.loads(z.read('RELEASE_MANIFEST.json'))
        assert embedded['source_commit'] == a['source_commit']
        assert embedded['release_decision'] == 'CANDIDATE_ONLY_REQUIRES_OWNER_APPROVAL_FOR_FINAL_RELEASE_OR_TAG'
        files = embedded['files']
        assert len(files) == a['hashed_members']
        assert set(files) == set(names) - {'RELEASE_MANIFEST.json'}
        assert all(sha(z.read(n)) == expected for n, expected in files.items())
    for path, digest in m['evidence_sha256'].items():
        assert sha(blob(m['evidence_ref'], path)) == digest, path
    audit = m['final_canonical_audit']
    assert sha(blob(audit['retained_ref'], audit['path'])) == audit['sha256']
    rc_path = 'integration/release-consolidation01'
    assert not git('diff', '--name-only', base, m['observed_later_canonical'], '--', rc_path).strip()
    prefix = 'integration/release-final-preparation01/'
    changed = git('diff', '--name-only', base, 'HEAD').decode().splitlines()
    assert all(p.startswith(prefix) for p in changed), changed
    assert m['publication_authorized'] is False
    assert m['release_published'] is False
    assert m['proposed_tag']['created'] is False
    assert m['proposed_tag']['target_commit'] == base
    assert all(p['technical_decision'] == 'GO_WITHIN_RECORDED_SCOPE' for p in m['profiles'].values())
    result = {
        'verification': 'PASS',
        'release_manifest_sha256': sha(manifest_bytes),
        'release_notes_sha256': sha((here / 'RELEASE_NOTES.md').read_bytes()),
        'verifier_sha256': sha(Path(__file__).read_bytes()),
        'retained_artifact_ref': base,
        'artifact_git_blob': a['git_blob'],
        'artifact_sha256': a['sha256'],
        'archive_crc_and_all_3508_member_hashes': 'PASS',
        'pinned_evidence_hashes_checked': len(m['evidence_sha256']) + 1,
        'observed_later_canonical': m['observed_later_canonical'],
        'original_RC1_workunit_literal_vs_observed_later_canonical': True,
        'committed_preparation_delta_confined_to_metadata_directory': True,
        'models_executed': 0,
        'scientific_qualification': 'INHERITED_ONLY_FOR_EXACT_FROZEN_ARTIFACT_AND_RECORDED_SCOPES',
        'owner_publication_approval': 'PENDING',
        'release_or_tag_created_by_this_verifier': False,
    }
    encoded = json.dumps(result, indent=2) + '\n'
    if args.output:
        args.output.write_text(encoded, encoding='utf-8', newline='\n')
    print(encoded, end='')


if __name__ == '__main__':
    main()
