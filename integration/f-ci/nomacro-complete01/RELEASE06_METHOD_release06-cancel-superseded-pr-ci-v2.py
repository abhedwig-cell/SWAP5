"""Stop only this task's replaced PR runs; preserve original/censored roles."""
import argparse,json,subprocess,urllib.request,urllib.error
from pathlib import Path
BASE='https://api.github.com/repos/abhedwig-cell/SWAP5/'
HEADERS={'User-Agent':'SWAP5-release06-observer'}
def get(path):return json.load(urllib.request.urlopen(urllib.request.Request(BASE+path,headers=HEADERS),timeout=30))
def main():
 p=argparse.ArgumentParser();p.add_argument('--old-head',required=True);p.add_argument('--current-head',required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args();assert a.old_head!=a.current_head
 pr=get('pulls/1867');assert pr['head']['sha']==a.current_head and pr['head']['ref']=='codex/nomacro-release06'
 runs=get('actions/runs?head_sha='+a.old_head+'&event=pull_request&per_page=100')['workflow_runs']
 process=subprocess.run(['git','credential','fill'],input='protocol=https\nhost=github.com\n\n',text=True,capture_output=True,check=True);credentials=dict(line.split('=',1) for line in process.stdout.splitlines() if '=' in line);rows=[]
 for item in runs:
  r=get('actions/runs/'+str(item['id']));assert r['head_sha']==a.old_head and r['event']=='pull_request' and r['head_branch']=='codex/nomacro-release06' and any(v['number']==1867 for v in r['pull_requests'])
  row=dict(id=r['id'],name=r['name'],original_head=a.old_head,current_head=a.current_head,status_before=r['status'],conclusion_before=r['conclusion'],reason='Replaced exact PR source after current MC authority dispatch repair; preserve original numerical PASS and old source-authority failure/censor roles, never promote partial runs')
  if r['status']!='completed':
   request=urllib.request.Request(BASE+'actions/runs/'+str(r['id'])+'/cancel',data=b'',method='POST',headers=dict(HEADERS,Authorization='Bearer '+credentials['password'],Accept='application/vnd.github+json'))
   try:
    with urllib.request.urlopen(request,timeout=30) as response:row['cancel_http_status']=response.status
   except urllib.error.HTTPError as error:
    if error.code!=409:raise
    row['already_terminal_on_cancellation']=True
  rows.append(row)
 a.report.write_text(json.dumps(rows,indent=2)+'\n',encoding='utf8');print([(r['name'],r.get('cancel_http_status','retained terminal')) for r in rows])
if __name__=='__main__':main()
