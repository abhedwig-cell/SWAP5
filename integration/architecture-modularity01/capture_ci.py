"""Preserve original GitHub response bytes and terminal roles without credential redirects."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
from pathlib import Path
import subprocess
import time
import urllib.error
import urllib.request
import zipfile

R = Path(__file__).resolve().parents[2]
API = 'https://api.github.com/repos/abhedwig-cell/SWAP5'


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--head', required=True)
    p.add_argument('--name', required=True)
    p.add_argument('--artifacts-run', type=int)
    p.add_argument('--artifact-name', help='Retrieve only this exact artifact; retain complete API listing and explicit omission identities')
    p.add_argument('--event', choices=('pull_request', 'push','workflow_dispatch'), default='pull_request')
    p.add_argument('--branch', default='codex/architecture-closure02')
    a = p.parse_args()
    out = R / 'integration/architecture-modularity01'
    credential = subprocess.check_output(['git', 'credential', 'fill'],
        input=b'protocol=https\nhost=github.com\n\n', cwd=R).decode()
    fields = dict(line.split('=', 1) for line in credential.splitlines() if '=' in line)
    headers = {'Authorization': 'Bearer ' + fields['password'],
               'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28'}
    prefetched = {}

    def get(path):
        if path in prefetched:
            value = prefetched[path]
            if isinstance(value, urllib.error.HTTPError):
                raise value
            return value
        request = urllib.request.Request(API + path, headers=headers)
        try:
            return urllib.request.build_opener(NoRedirect).open(request, timeout=90).read()
        except urllib.error.HTTPError as error:
            if error.code not in (301, 302, 303, 307, 308):
                raise
            # Signed archive location: intentionally no authenticated headers.
            return urllib.request.urlopen(error.headers['Location'], timeout=90).read()

    receipt = {'head': a.head, 'event': a.event, 'branch': a.branch, 'runs': [], 'artifacts': [],
               'partial_cancelled_and_failed_roles_preserved': True,
               'unselected_model_execution_counts': 'UNKNOWN; original logs retained, no zero claim'}
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
        raw = get('/actions/runs?head_sha=' + a.head + '&event=' + a.event + '&per_page=100')
        archive.writestr('runs.json', raw)
        runs = json.loads(raw)['workflow_runs']
        total = json.loads(raw)['total_count']
        assert total <= 500, 'Explicit bounded custody required for larger run sets'
        for page in range(2, (total + 99)//100 + 1):
            later = get('/actions/runs?head_sha=' + a.head + '&event=' + a.event + '&per_page=100&page=' + str(page))
            archive.writestr('runs-page-' + str(page) + '.json', later)
            runs.extend(json.loads(later)['workflow_runs'])
        assert len({run['id'] for run in runs}) == total
        # Independent immutable original responses, bounded concurrency. ZIP
        # writes, role ordering and every checksum remain on the main thread.
        def prefetch(path):
            for attempt in range(3):
                try:
                    return path, get(path)
                except urllib.error.HTTPError as error:
                    if error.code not in (502,503,504) or attempt==2:
                        return path, error
                    time.sleep(attempt+1)
        paths = [path for run in runs for path in (
            '/actions/runs/' + str(run['id']) + '/jobs?per_page=100',
            '/actions/runs/' + str(run['id']) + '/logs')]
        with ThreadPoolExecutor(max_workers=4) as pool:
            prefetched.update(pool.map(prefetch, paths))
        for run in runs:
            assert run['head_sha'] == a.head and run['head_branch'] == a.branch and run['event'] == a.event
            rid = run['id']
            item = {key: run[key] for key in ('id', 'name', 'status', 'conclusion', 'html_url')}
            jobs_raw = get('/actions/runs/' + str(rid) + '/jobs?per_page=100')
            archive.writestr(str(rid) + '/jobs.json', jobs_raw)
            item['jobs'] = [{k: job.get(k) for k in ('id', 'name', 'status', 'conclusion', 'started_at', 'completed_at')}
                            for job in json.loads(jobs_raw)['jobs']]
            try:
                logs = get('/actions/runs/' + str(rid) + '/logs')
                with zipfile.ZipFile(io.BytesIO(logs)) as original:
                    assert original.testzip() is None
                archive.writestr(str(rid) + '/original-logs.zip', logs)
                item['original_logs_sha256'] = hashlib.sha256(logs).hexdigest()
            except urllib.error.HTTPError as error:
                item['logs_unavailable_http'] = error.code
            receipt['runs'].append(item)
            print(rid, run['conclusion'], flush=True)
    archive_path = out / (a.name + '_LOGS.zip')
    archive_path.write_bytes(buffer.getvalue())
    receipt['logs_archive'] = {'path': archive_path.name, 'bytes': archive_path.stat().st_size,
                              'sha256': hashlib.sha256(archive_path.read_bytes()).hexdigest()}
    if a.artifacts_run:
        raw = get('/actions/runs/' + str(a.artifacts_run) + '/artifacts?per_page=100')
        receipt['artifacts_api_response'] = json.loads(raw)
        receipt['artifact_name_filter']=a.artifact_name
        receipt['omitted_artifacts']=[]
        for artifact in json.loads(raw)['artifacts']:
            if a.artifact_name and artifact['name']!=a.artifact_name:
                receipt['omitted_artifacts'].append({k:artifact[k] for k in ('id','name','digest','size_in_bytes')})
                continue
            body = get('/actions/artifacts/' + str(artifact['id']) + '/zip')
            digest = hashlib.sha256(body).hexdigest()
            assert artifact['digest'] == 'sha256:' + digest
            name = a.name + '_' + artifact['name'].replace('arch-mod01-', '') + '_RAW.zip'
            target = out / name
            assert not target.exists(), target
            target.write_bytes(body)
            with zipfile.ZipFile(target) as z:
                assert z.testzip() is None
                reports = {}
                for member in z.namelist():
                    if member.endswith(('REPORT.json', 'NATIVE_CHECKS.json', 'arch-source.json')):
                        reports[member] = json.loads(z.read(member))
            receipt['artifacts'].append({'path': name, 'sha256': digest, 'bytes': len(body),
                                         'reports': reports})
    (out / (a.name + '_RECEIPT.json')).write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print('PRESERVED', archive_path.name, len(runs), flush=True)


if __name__ == '__main__':
    main()
