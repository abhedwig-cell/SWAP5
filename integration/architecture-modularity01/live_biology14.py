"""Read exact live repository state using existing Git credentials in memory only."""
import argparse,json,subprocess,urllib.request
from pathlib import Path
R=Path(__file__).resolve().parents[2]
def request(path,method='GET',body=None):
 c=dict(x.split('=',1)for x in subprocess.check_output(['git','credential','fill'],cwd=R,input=b'protocol=https\nhost=github.com\n\n').decode().splitlines()if '='in x)
 req=urllib.request.Request('https://api.github.com/repos/abhedwig-cell/SWAP5/'+path,method=method,data=None if body is None else json.dumps(body).encode(),headers={'Authorization':'Bearer '+c['password'],'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'})
 with urllib.request.urlopen(req,timeout=30)as q:raw=q.read();return json.loads(raw)if raw else None
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();base=request('git/ref/heads/integration/f-ci-canonical');b2=request('pulls/2122');j=dict(canonical=base['object']['sha'],B2=dict(number=2122,state=b2['state'],draft=b2['draft'],head=b2['head']['sha'],base=b2['base']['ref'],merged=b2['merged']),owned_branches=request('actions/runs?branch=codex%2Farchitecture-wofost-tsum-macro-seasons14&per_page=30'));a.output.write_text(json.dumps(j,indent=2)+'\n');print(json.dumps(dict(canonical=j['canonical'],B2=j['B2'],runs=[dict(id=x['id'],name=x['name'],head=x['head_sha'],status=x['status'],conclusion=x['conclusion'])for x in j['owned_branches']['workflow_runs']])))
if __name__=='__main__':main()
