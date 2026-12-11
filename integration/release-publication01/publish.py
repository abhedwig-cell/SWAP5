"""Controlled owner-approved bounded release; credentials remain only in memory."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import urllib.error
import urllib.parse
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
API = 'https://api.github.com/repos/abhedwig-cell/SWAP5'


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=['preflight', 'create', 'upload', 'publish', 'verify', 'observe-ci'])
    p.add_argument('--cache', type=Path, required=True)
    p.add_argument('--run', type=int, default=48813458908)
    args = p.parse_args()
    m = json.loads((HERE / 'RELEASE_MANIFEST.json').read_text(encoding='utf-8'))
    tag = m['tag']['name']
    target = m['tag']['target_commit']
    assert m['publication_authorized'] is True
    assert target == '63ca89974a4b2d0552c462d410a18ea977a0eaed'
    result = subprocess.run(['git', 'credential', 'fill'],
        input='protocol=https\nhost=github.com\n\n', text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError('Git credential helper failed')
    credentials = dict(line.split('=', 1) for line in result.stdout.splitlines() if '=' in line)
    headers = {'Authorization': 'Bearer ' + credentials['password'],
        'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28',
        'User-Agent': 'SWAP5-owner-approved-release'}
    opener = urllib.request.build_opener(NoRedirect())

    def save(name, value):
        (HERE / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')

    def request(method, path, value=None, binary=None):
        url = path if path.startswith('https://') else API + path
        parsed = urllib.parse.urlsplit(url)
        assert parsed.scheme == 'https' and parsed.hostname in ('api.github.com', 'uploads.github.com')
        h = dict(headers)
        body = None
        if value is not None:
            body = json.dumps(value).encode()
            h['Content-Type'] = 'application/json'
        if binary is not None:
            body = binary
            h['Content-Type'] = 'application/octet-stream'
        with opener.open(urllib.request.Request(url, data=body, headers=h, method=method), timeout=60) as response:
            return json.load(response)

    def optional(path):
        try:
            return request('GET', path)
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return None
            raise

    def raw_asset(asset, api_accept='application/octet-stream'):
        h = dict(headers)
        h['Accept'] = api_accept
        try:
            with opener.open(urllib.request.Request(asset['url'], headers=h), timeout=60) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            if error.code not in (301, 302, 303, 307, 308):
                raise
            location = error.headers['Location']
        assert urllib.parse.urlsplit(location).scheme == 'https'
        # Fresh unauthenticated request: never forward GitHub credentials on redirects.
        with urllib.request.urlopen(urllib.request.Request(location), timeout=60) as response:
            return response.read()

    def sha(data):
        return hashlib.sha256(data).hexdigest()

    if args.action == 'observe-ci':
        run_path = '/actions/runs/' + str(args.run)
        run = request('GET', run_path)
        jobs = request('GET', run_path + '/jobs?per_page=100')
        assert run['head_sha'] == target
        save('TAG_CI_RUN.json', run)
        save('TAG_CI_JOBS.json', jobs)
        if run['status'] == 'completed':
            logs = raw_asset({'url': API + run_path + '/logs'}, api_accept='application/vnd.github+json')
            with zipfile.ZipFile(io.BytesIO(logs)) as archive:
                assert archive.testzip() is None
            (HERE / 'TAG_CI_LOGS.zip').write_bytes(logs)
            save('TAG_CI_CUSTODY.json', {'run_id': args.run, 'head_sha': target,
                'status': run['status'], 'conclusion': run['conclusion'],
                'logs': 'TAG_CI_LOGS.zip', 'sha256': sha(logs), 'bytes': len(logs),
                'archive_origin': API + run_path + '/logs', 'original_http_archive_preserved': True})
        print(json.dumps({'run_id': args.run, 'status': run['status'], 'conclusion': run['conclusion'],
            'jobs': [{'name': j['name'], 'status': j['status'], 'conclusion': j['conclusion'],
                'active_steps': [s['name'] for s in j['steps'] if s['status'] == 'in_progress']} for j in jobs['jobs']]}))
        return

    def tag_state():
        ref = request('GET', '/git/ref/tags/' + urllib.parse.quote(tag, safe=''))
        assert ref['object']['type'] == 'commit' and ref['object']['sha'] == target
        return ref

    assets = {'FINAL_SOURCE.zip': args.cache / 'FINAL_SOURCE.zip'}
    for name in ('RELEASE_MANIFEST.json', 'RELEASE_NOTES.md', 'OWNER_APPROVAL.json', 'VERIFICATION.json'):
        assets[name] = HERE / name
    assert sha(assets['FINAL_SOURCE.zip'].read_bytes()) == m['artifact']['sha256']
    if args.action == 'preflight':
        assert optional('/git/ref/tags/' + urllib.parse.quote(tag, safe='')) is None, 'Tag already exists'
        assert optional('/releases/tags/' + urllib.parse.quote(tag, safe='')) is None, 'Release already exists'
        page = 1
        while True:
            releases = request('GET', '/releases?per_page=100&page=' + str(page))
            assert not any(r['tag_name'] == tag or r['name'] == m['release_title'] for r in releases), 'Conflicting draft/release'
            if len(releases) < 100:
                break
            page += 1
        commit = request('GET', '/commits/' + target)
        assert commit['sha'] == target
        latest = optional('/releases/latest')
        record = {'tag_unused': True, 'release_unused': True, 'target_commit': target,
            'target_tree': commit['commit']['tree']['sha'],
            'latest_release_before': None if latest is None else {'id': latest['id'], 'tag': latest['tag_name']},
            'approval': m['owner_approval'], 'artifact_sha256': m['artifact']['sha256']}
        save('PREFLIGHT.json', record)
        print('PREFLIGHT PASS: exact target, unused tag/release, owner approval and package checked')
        return
    if args.action == 'create':
        assert (HERE / 'PREFLIGHT.json').exists()
        assert optional('/git/ref/tags/' + urllib.parse.quote(tag, safe='')) is None
        ref = request('POST', '/git/refs', {'ref': 'refs/tags/' + tag, 'sha': target})
        save('CREATED_TAG.json', ref)
        tag_state()
        release = request('POST', '/releases', {'tag_name': tag, 'target_commitish': target,
            'name': m['release_title'], 'body': (HERE / 'RELEASE_NOTES.md').read_text(encoding='utf-8'),
            'draft': True, 'prerelease': False, 'make_latest': 'false', 'generate_release_notes': False})
        save('DRAFT_RELEASE.json', release)
        print('Created exact tag and draft release:', release['id'])
        return
    draft = json.loads((HERE / 'DRAFT_RELEASE.json').read_text(encoding='utf-8'))
    path = '/releases/' + str(draft['id'])
    release = request('GET', path)
    tag_state()
    assert release['tag_name'] == tag and release['target_commitish'] == target
    assert release['body'] == (HERE / 'RELEASE_NOTES.md').read_text(encoding='utf-8')
    assert release['prerelease'] is False
    if args.action == 'upload':
        assert release['draft'] is True
        existing = {a['name']: a for a in request('GET', path + '/assets?per_page=100')}
        for name, file in assets.items():
            if name in existing:
                assert raw_asset(existing[name]) == file.read_bytes(), name
            else:
                url = release['upload_url'].split('{')[0] + '?name=' + urllib.parse.quote(name)
                request('POST', url, binary=file.read_bytes())
        remote_assets = request('GET', path + '/assets?per_page=100')
        assert {a['name'] for a in remote_assets} == set(assets)
        checks = []
        for asset in remote_assets:
            data = raw_asset(asset)
            assert data == assets[asset['name']].read_bytes(), asset['name']
            checks.append({'name': asset['name'], 'id': asset['id'], 'bytes': len(data), 'sha256': sha(data), 'remote_readback': 'PASS'})
        save('DRAFT_ASSET_READBACK.json', {'release_id': release['id'], 'assets': checks, 'result': 'ALL_EXACT_BYTES_PASS'})
        print('All five draft assets independently read back: exact bytes PASS')
    elif args.action == 'publish':
        assert release['draft'] is True
        readback = json.loads((HERE / 'DRAFT_ASSET_READBACK.json').read_text())
        assert readback['release_id'] == release['id'] and readback['result'] == 'ALL_EXACT_BYTES_PASS'
        for a in readback['assets']:
            assert sha(assets[a['name']].read_bytes()) == a['sha256']
        published = request('PATCH', path, {'draft': False, 'prerelease': False, 'make_latest': 'false'})
        save('PUBLISHED_RELEASE.json', published)
        assert published['draft'] is False and published['published_at']
        print('PUBLISHED:', published['html_url'])
    else:
        assert release['draft'] is False and release['published_at']
        assert request('GET', '/releases/tags/' + urllib.parse.quote(tag, safe=''))['id'] == release['id']
        remote_assets = request('GET', path + '/assets?per_page=100')
        assert {a['name'] for a in remote_assets} == set(assets)
        checks = []
        for a in remote_assets:
            data = raw_asset(a)
            assert data == assets[a['name']].read_bytes(), a['name']
            checks.append({'name': a['name'], 'asset_id': a['id'], 'sha256': sha(data), 'bytes': len(data), 'download_url': a['browser_download_url']})
        before = json.loads((HERE / 'PREFLIGHT.json').read_text())['latest_release_before']
        latest = optional('/releases/latest')
        after = None if latest is None else {'id': latest['id'], 'tag': latest['tag_name']}
        first_release_fallback = before is None and latest is not None and latest['id'] == release['id']
        if before is not None:
            assert latest is not None and latest['id'] == before['id']
        else:
            assert latest is None or first_release_fallback
        save('PUBLICATION_RECEIPT.json', {'result': 'PUBLISHED_AND_ALL_ASSETS_READ_BACK_EXACT',
            'url': release['html_url'], 'release_id': release['id'], 'tag': tag, 'target_commit': target,
            'published_at': release['published_at'], 'draft': False, 'prerelease': False,
            'make_latest_false_requested': True, 'latest_release_before': before,
            'latest_release_after': after, 'latest_release_pointer_preserved': before == after,
            'first_final_release_latest_fallback': first_release_fallback,
            'latest_platform_note': 'GitHub exposes the first final release through /latest despite make_latest:false. No earlier release pointer existed; this does not broaden scientific qualification.',
            'assets': checks,
            'profiles': m['profiles'], 'later_canonical_included': False, 'models_executed': 0})
        print('PUBLICATION VERIFIED:', release['html_url'])


if __name__ == '__main__':
    main()
