"""Preserve actual RC workflow metadata, terminal logs and original HTTP ZIPs.

Git credentials remain in memory. Redirect downloads never forward GitHub auth.
Only the named run is read; this tool does not dispatch, rerun or cancel jobs.
"""
import argparse,hashlib,io,json,subprocess,urllib.error,urllib.request,zipfile
from pathlib import Path
API='https://api.github.com/repos/abhedwig-cell/SWAP5'

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run',type=int,required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--download',action='store_true');a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['git','credential','fill'],input='protocol=https\nhost=github.com\n\n',text=True,capture_output=True,check=True)
    credentials=dict(line.split('=',1)for line in q.stdout.splitlines()if'='in line)
    headers={'Authorization':'Bearer '+credentials['password'],'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'}
    def get(path):
        with urllib.request.urlopen(urllib.request.Request(API+path,headers=headers),timeout=60)as r:return json.load(r)
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs):return None
    opener=urllib.request.build_opener(NoRedirect())
    def raw(path):
        try:
            with opener.open(urllib.request.Request(API+path,headers=headers),timeout=60)as r:return r.read()
        except urllib.error.HTTPError as error:
            if error.code not in(301,302,303,307,308):raise
            location=error.headers['Location']
        if not location.startswith('https://'):raise ValueError('Non-HTTPS artifact redirect')
        with urllib.request.urlopen(urllib.request.Request(location),timeout=120)as r:return r.read()
    def write(name,data):(a.output/name).write_text(json.dumps(data,indent=2)+'\n')
    run=get('/actions/runs/'+str(a.run));jobs=get('/actions/runs/'+str(a.run)+'/jobs?per_page=100');artifacts=get('/actions/runs/'+str(a.run)+'/artifacts?per_page=100')
    write('RUN.json',run);write('JOBS.json',jobs);write('ARTIFACTS.json',artifacts)
    if a.download:
        log_failures=[]
        for job in jobs['jobs']:
            target=a.output/('job-'+str(job['id'])+'.txt')
            if job['status']=='completed'and not target.exists():
                try:target.write_bytes(raw('/actions/jobs/'+str(job['id'])+'/logs'))
                except urllib.error.HTTPError as error:
                    log_failures.append(dict(job=job['id'],http=error.code,conclusion=job['conclusion'],log_available=False))
        write('LOG_FAILURES.json',log_failures)
        for artifact in artifacts['artifacts']:
            target=a.output/('artifact-'+str(artifact['id'])+'.zip')
            if not target.exists():target.write_bytes(raw('/actions/artifacts/'+str(artifact['id'])+'/zip'))
            body=target.read_bytes();members={}
            with zipfile.ZipFile(io.BytesIO(body))as z:
                assert z.testzip()is None
                for name in z.namelist():
                    if not name.endswith('/'):members[name]=hashlib.sha256(z.read(name)).hexdigest()
            write(target.stem+'-CUSTODY.json',dict(artifact_id=artifact['id'],original_name=artifact['name'],run_id=a.run,actual_run_source=run['head_sha'],sha256=hashlib.sha256(body).hexdigest(),bytes=len(body),members=members,all_original_members_read=True,recompressed=False))
    print(json.dumps(dict(run=a.run,status=run['status'],conclusion=run['conclusion'],source=run['head_sha'],jobs=[dict(id=j['id'],name=j['name'],status=j['status'],conclusion=j['conclusion'],current=[s['name']for s in j.get('steps',[])if s['status']=='in_progress'])for j in jobs['jobs']],artifacts=[dict(id=x['id'],name=x['name'])for x in artifacts['artifacts']])))

if __name__=='__main__':main()
