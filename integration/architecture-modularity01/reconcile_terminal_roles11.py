"""Preserve terminal status/log deltas; retain already immutable original roles."""
import argparse,copy,hashlib,io,json,subprocess,urllib.request,urllib.error,zipfile
from pathlib import Path
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**k):return None
def main():
    p=argparse.ArgumentParser();p.add_argument('--receipt',required=True);p.add_argument('--name',required=True);a=p.parse_args()
    oldpath=P/a.receipt;old=json.loads(oldpath.read_text());out=P/(a.name+'_RECEIPT.json');archive=P/(a.name+'_LOGS.zip');assert not out.exists() and not archive.exists()
    c=dict(x.split('=',1) for x in subprocess.check_output(['git','credential','fill'],input=b'protocol=https\nhost=github.com\n\n').decode().splitlines() if '=' in x)
    headers={'Authorization':'Bearer '+c['password'],'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'}
    def get(path):
        try:return urllib.request.build_opener(NoRedirect).open(urllib.request.Request('https://api.github.com/repos/abhedwig-cell/SWAP5'+path,headers=headers),timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code not in (301,302,303,307,308):raise
            return urllib.request.urlopen(e.headers['Location'],timeout=60).read()
    query='/actions/runs?head_sha='+old['head']+'&event='+old['event']+'&per_page=100';raw=get(query);page=json.loads(raw);runs=list(page['workflow_runs']);pages={'runs.json':raw}
    for i in range(2,(page['total_count']+99)//100+1):
        raw=get(query+'&page='+str(i));pages['runs-page-'+str(i)+'.json']=raw;runs.extend(json.loads(raw)['workflow_runs'])
    assert {r['id'] for r in runs}=={r['id'] for r in old['runs']};assert all(r['head_sha']==old['head'] and r['event']==old['event'] and r['head_branch']==old['branch'] and r['status']=='completed' for r in runs)
    fresh={r['id']:r for r in runs};result=copy.deepcopy(old);reused=[];patched=[]
    prior=P/old['logs_archive']['path'];assert H(prior.read_bytes())==old['logs_archive']['sha256']
    with zipfile.ZipFile(prior) as z:
        originals=json.loads(z.read('runs.json'))['workflow_runs']
        for n in z.namelist():
            if n.startswith('runs-page-'):originals.extend(json.loads(z.read(n))['workflow_runs'])
    attempts={r['id']:r['run_attempt'] for r in originals}
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
        for n,b in pages.items():z.writestr(n,b)
        for row in result['runs']:
            r=fresh[row['id']];assert r['run_attempt']==attempts[r['id']]
            if row['status']=='completed':assert row['conclusion']==r['conclusion'];reused.append(r['id']);continue
            raw=get('/actions/runs/'+str(r['id'])+'/jobs?per_page=100');z.writestr(str(r['id'])+'/jobs.json',raw);jobs=json.loads(raw)['jobs'];assert all(j['status']=='completed' for j in jobs)
            row.update(status='completed',conclusion=r['conclusion'],jobs=[{k:j.get(k) for k in ('id','name','status','conclusion','started_at','completed_at')} for j in jobs])
            try:
                logs=get('/actions/runs/'+str(r['id'])+'/logs')
                with zipfile.ZipFile(io.BytesIO(logs)) as nested:assert nested.testzip() is None
                z.writestr(str(r['id'])+'/original-logs.zip',logs);row['original_logs_sha256']=H(logs);row.pop('logs_unavailable_http',None)
            except urllib.error.HTTPError as e:row['logs_unavailable_http']=e.code
            patched.append(r['id'])
    with zipfile.ZipFile(archive) as z:assert z.testzip() is None
    result.update(all_roles_terminal=True,reconciled_from=dict(receipt=oldpath.name,checkout_sha256=H(oldpath.read_bytes()),unchanged_terminal_originals_reused=reused),terminal_patch_archive=dict(path=archive.name,sha256=H(archive.read_bytes()),bytes=archive.stat().st_size),patched_roles=patched)
    out.write_text(json.dumps(result,indent=2)+'\n');print(a.name,len(runs),'terminal; patched',patched)
if __name__=='__main__':main()
