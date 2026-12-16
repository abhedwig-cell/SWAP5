"""Materialize only the retained original provider, with exact CAS/member provenance."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import zipfile

R = Path(__file__).resolve().parents[2]
REF = 'd56aaaaf513f9dc060477ff4697043370e2e30f0'
BASE = 'integration/release-consolidation01/raw/'
PREFIX = 'consolidation-O0/A/three/provider/'


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--cache', type=Path, required=True)
    a = p.parse_args()
    cache = a.cache.resolve()
    target = cache / 'provider'
    assert cache.is_dir() and not target.exists()

    def git(*args):
        return subprocess.check_output(['git', *args], cwd=R)

    manifest_raw = git('show', REF + ':' + BASE + 'MANIFEST.json')
    manifest = json.loads(manifest_raw)
    rows = {path: row for path, row in manifest['members'].items() if path.startswith(PREFIX)}
    parts = {manifest['objects'][row['sha256']]['part'] for row in rows.values()}
    provenance = {'retained_ref': REF, 'manifest_blob': git('rev-parse', REF + ':' + BASE + 'MANIFEST.json').decode().strip(),
                  'manifest_sha256': hashlib.sha256(manifest_raw).hexdigest(),
                  'decoding_recipe': 'ZIP DEFLATE -> CAS sha256/member -> original provider relative path; no byte conversion',
                  'provider_relocation_is_not_executable_authentication': True, 'parts': {}, 'members': rows}
    for part in sorted(parts):
        raw = git('show', REF + ':' + BASE + part)
        pin = next(row for row in manifest['parts'] if row['path'] == part)
        assert len(raw) == pin['bytes'] and hashlib.sha256(raw).hexdigest() == pin['sha256']
        provenance['parts'][part] = dict(pin, git_blob=git('rev-parse', REF + ':' + BASE + part).decode().strip())
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            for path, row in rows.items():
                obj = manifest['objects'][row['sha256']]
                if obj['part'] != part:
                    continue
                body = z.read(obj['member'])
                assert len(body) == row['bytes'] and hashlib.sha256(body).hexdigest() == row['sha256']
                dest = (target / path[len(PREFIX):]).resolve()
                assert target in dest.parents
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(body)
                provenance['members'][path] = dict(row, archive=part, member=obj['member'])
        print(part, 'verified', flush=True)
    (cache / 'PROVENANCE.json').write_text(json.dumps(provenance, indent=2) + '\n', encoding='utf-8')
    print('MATERIALIZED_EXACT_PROVIDER', len(rows), flush=True)


if __name__ == '__main__':
    main()
