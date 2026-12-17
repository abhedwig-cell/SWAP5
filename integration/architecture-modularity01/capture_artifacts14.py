"""Preserve actual14 selected terminal job bytes, including genuine failed actors."""
import argparse, hashlib, io, json, subprocess, urllib.request, urllib.error, zipfile
from pathlib import Path
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**k):return None
def main():
    p=argparse.ArgumentParser();p.add_argument('--run',type=int,required=True);p.add_argument('--head',required=True);p.add_argument('--name',required=True);p.add_argument('--artifact-name');p.add_argument('--original-cache',type=Path);p.add_argument('--completed-job');p.add_argument('--expected-conclusion',choices=('success','failure'),default='success');a=p.parse_args()
    assert not a.original_cache or a.artifact_name,'Cached original bytes require one explicit artifact'
    c=dict(x.split('=',1) for x in subprocess.check_output(['git','credential','fill'],input=b'protocol=https\nhost=github.com\n\n').decode().splitlines() if '=' in x)
    def get(path):
        q=urllib.request.Request('https://api.github.com/repos/abhedwig-cell/SWAP5/'+path,headers={'Authorization':'Bearer '+c['password'],'Accept':'application/vnd.github+json'})
        try:return urllib.request.build_opener(NoRedirect).open(q,timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code not in (301,302,303,307,308):raise
            return urllib.request.urlopen(e.headers['Location'],timeout=90).read()
    run_raw=get('actions/runs/'+str(a.run));run=json.loads(run_raw);assert run['head_sha']==a.head
    jobs_raw=get('actions/runs/'+str(a.run)+'/jobs?per_page=100');jobs=json.loads(jobs_raw)['jobs']
    if a.completed_job:
        job=next(j for j in jobs if j['name']==a.completed_job);assert job['status']=='completed' and job['conclusion']==a.expected_conclusion
    else:assert run['status']=='completed' and run['conclusion']==a.expected_conclusion
    raw=get('actions/runs/'+str(a.run)+'/artifacts?per_page=100');listing=json.loads(raw);assert listing['total_count']==len(listing['artifacts'])
    meta=P/(a.name+'_API.zip');assert not meta.exists()
    with zipfile.ZipFile(meta,'x',zipfile.ZIP_DEFLATED) as z:z.writestr('run.json',run_raw);z.writestr('artifacts.json',raw);z.writestr('jobs.json',jobs_raw)
    receipt=dict(head=a.head,run=a.run,original_api_archive=dict(path=meta.name,sha256=H(meta.read_bytes())),artifacts=[],selected_terminal_job=job if a.completed_job else None,full_run_terminal_success=run['status']=='completed'and run['conclusion']=='success',omitted_artifacts=[],decoding='For each artifact concatenate payload.bin from numbered containers in recorded order. These are exact original API ZIP bytes, not a regenerated archive.')
    for item in listing['artifacts']:
        if a.artifact_name and item['name']!=a.artifact_name:
            receipt['omitted_artifacts'].append({k:item[k]for k in('id','name','digest','size_in_bytes')});continue
        body=a.original_cache.read_bytes()if a.original_cache else get('actions/artifacts/'+str(item['id'])+'/zip');assert 'sha256:'+H(body)==item['digest']
        with zipfile.ZipFile(io.BytesIO(body)) as z:
            assert z.testzip() is None
            reports={n:json.loads(z.read(n)) for n in z.namelist() if n.endswith(('REPORT.json','REPORT12.json','PLATFORM_REPORT11.json','PLATFORM_REPORT12.json','REPORT13.json','PLATFORM13.json','AUDIT13.json','PLATFORM14.json','REQUALIFY14.json','AUDIT14.json','FOCUS14.json','LATE14.json','PREFLIGHT14.json','DONOR14.json','RESULT.json'))}
        record=dict(descriptor=item,original_bytes=len(body),original_sha256=H(body),parts=[],reports=reports)
        for i,start in enumerate(range(0,len(body),32*1024*1024),1):
            chunk=body[start:start+32*1024*1024];target=P/(a.name+'_'+item['name']+'_'+str(i).zfill(3)+'.zip');assert not target.exists()
            with zipfile.ZipFile(target,'x',zipfile.ZIP_STORED) as z:z.writestr('payload.bin',chunk)
            with zipfile.ZipFile(target) as z:assert z.read('payload.bin')==chunk
            record['parts'].append(dict(path=target.name,sha256=H(target.read_bytes()),payload_sha256=H(chunk),payload_bytes=len(chunk)))
        receipt['artifacts'].append(record);print(item['name'],len(body),'PRESERVED',flush=True)
    (P/(a.name+'_RECEIPT.json')).write_text(json.dumps(receipt,indent=2)+'\n')
if __name__=='__main__':main()
