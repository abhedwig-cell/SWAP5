"""Reconcile three late cancelled roles; reuse already retained terminal originals."""
import copy
import hashlib
import io
import json
from pathlib import Path
import subprocess
import time
import urllib.error
import urllib.request
import zipfile

P=Path(__file__).resolve().parent
HEAD='1c3badbffccf662873522a744f0a3b58d6bc7416'
API='https://api.github.com/repos/abhedwig-cell/SWAP5'
H=lambda b:hashlib.sha256(b).hexdigest()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None


def main():
    source=P/'CI_M8_AGGREGATE_RECEIPT.json';old=json.loads(source.read_text())
    archive=P/'CI_M8_AGGREGATE_TERMINAL_PATCH.zip'
    receipt=P/'CI_M8_AGGREGATE_TERMINAL_RECEIPT.json'
    assert not archive.exists() and not receipt.exists()
    assert old['head']==HEAD and old['event']=='pull_request'
    prior=P/old['logs_archive']['path'];assert H(prior.read_bytes())==old['logs_archive']['sha256']
    with zipfile.ZipFile(prior) as z:
        assert z.testzip() is None
        original=json.loads(z.read('runs.json'))['workflow_runs']
        for n in z.namelist():
            if n.startswith('runs-page-'):original.extend(json.loads(z.read(n))['workflow_runs'])
    attempts={r['id']:r['run_attempt'] for r in original}
    secret=subprocess.check_output(['git','credential','fill'],input=b'protocol=https\nhost=github.com\n\n').decode()
    fields=dict(s.split('=',1) for s in secret.splitlines() if '=' in s)
    headers={'Authorization':'Bearer '+fields['password'],'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'}
    def get(path):
        for attempt in range(3):
            try:
                try:
                    with urllib.request.build_opener(NoRedirect).open(urllib.request.Request(API+path,headers=headers),timeout=45) as r:return r.read()
                except urllib.error.HTTPError as e:
                    if e.code not in (301,302,303,307,308):raise
                    # Signed archive location receives no authenticated headers.
                    with urllib.request.urlopen(e.headers['Location'],timeout=45) as r:return r.read()
            except urllib.error.HTTPError as e:
                if e.code not in (502,503,504) or attempt==2:raise
                time.sleep(attempt+1)
    query='/actions/runs?head_sha='+HEAD+'&event=pull_request&per_page=100'
    raw=get(query);page=json.loads(raw);runs=list(page['workflow_runs']);pages={'runs.json':raw}
    for i in range(2,(page['total_count']+99)//100+1):
        raw=get(query+'&page='+str(i));pages['runs-page-'+str(i)+'.json']=raw;runs.extend(json.loads(raw)['workflow_runs'])
    assert len({r['id'] for r in runs})==page['total_count']==len(old['runs'])
    latest={r['id']:r for r in runs};assert set(latest)=={r['id'] for r in old['runs']}
    assert all(r['head_sha']==HEAD and r['event']=='pull_request' and r['head_branch']=='integration/f-ci-canonical' and r['status']=='completed' and r['run_attempt']==attempts[r['id']] for r in runs)
    pending={r['id'] for r in old['runs'] if r['status']!='completed'}
    assert pending=={49763142040,49763141599,49763138190}
    result=copy.deepcopy(old);reused=[]
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
        for n,b in pages.items():z.writestr(n,b)
        for row in result['runs']:
            fresh=latest[row['id']]
            if row['id'] not in pending:
                assert row['conclusion']==fresh['conclusion'];reused.append(row['id']);continue
            raw=get('/actions/runs/'+str(row['id'])+'/jobs?per_page=100');z.writestr(str(row['id'])+'/jobs.json',raw)
            jobs=json.loads(raw)['jobs'];assert all(j['status']=='completed' for j in jobs)
            logs=get('/actions/runs/'+str(row['id'])+'/logs')
            with zipfile.ZipFile(io.BytesIO(logs)) as nested:assert nested.testzip() is None
            z.writestr(str(row['id'])+'/original-logs.zip',logs)
            row.update(status='completed',conclusion=fresh['conclusion'],original_logs_sha256=H(logs),jobs=[{k:j.get(k) for k in ('id','name','status','conclusion','started_at','completed_at')} for j in jobs])
    with zipfile.ZipFile(archive) as z:assert z.testzip() is None
    result.update(reconciled_from=dict(receipt=source.name,sha256=H(source.read_bytes()),unchanged_terminal_originals_reused=reused),
                  terminal_patch_archive=dict(path=archive.name,sha256=H(archive.read_bytes()),bytes=archive.stat().st_size),
                  all_roles_terminal=True,partial_original_preserved=True)
    receipt.write_text(json.dumps(result,indent=2)+'\n')
    print('All',len(runs),'roles terminal;',len(reused),'immutable terminal originals reused; three actual terminal log sets retained')


if __name__=='__main__':main()
