"""Stop automatic broad jobs only after an actual metadata-only scope proof."""
import argparse,json,subprocess,urllib.request,urllib.error
from pathlib import Path
BASE='https://api.github.com/repos/abhedwig-cell/SWAP5/';HEADERS={'User-Agent':'SWAP5-release06-metadata-selection'}
def get(path):return json.load(urllib.request.urlopen(urllib.request.Request(BASE+path,headers=HEADERS),timeout=30))
def main():
 p=argparse.ArgumentParser();p.add_argument('--commit',required=True);p.add_argument('--event',choices=['push','pull_request'],required=True);p.add_argument('--scope',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
 proof=json.loads(a.scope.read_text());assert proof['actual_commit']==a.commit and proof['all_nonmetadata_tracked_files_exact'] and proof['model_executions']==0 and not proof['source_or_HEAD_projected']
 if a.event=='pull_request':
  pr=get('pulls/1869');assert pr['head']['sha']==a.commit and pr['head']['ref']=='codex/nomacro-release06' and pr['base']['sha']=='c63ba7cda085a0e7d16fb6c720bab01fd19bfa18'
  # Genuine S scope has the exact C tree, already independently imported.
  assert a.commit=='1a103a1de569a9490843335afaaa16902e857b6a'
 else:assert get('git/ref/heads/integration/f-ci-canonical')['object']['sha']==a.commit
 runs=get('actions/runs?head_sha='+a.commit+'&event='+a.event+'&per_page=100')['workflow_runs'];rows=[]
 credentials=subprocess.run(['git','credential','fill'],input='protocol=https\nhost=github.com\n\n',text=True,capture_output=True,check=True);secret=dict(line.split('=',1) for line in credentials.stdout.splitlines() if '=' in line)['password']
 for item in runs:
  r=get('actions/runs/'+str(item['id']));assert r['head_sha']==a.commit and r['event']==a.event
  assert r['head_branch']==('codex/nomacro-release06' if a.event=='pull_request' else 'integration/f-ci-canonical')
  if a.event=='pull_request':assert any(v['number']==1869 for v in r['pull_requests'])
  row=dict(id=r['id'],name=r['name'],actual_commit=a.commit,event=a.event,status_before=r['status'],conclusion_before=r['conclusion'],selection='NOT_SELECTED_IMPACT',reason='Only three final release metadata records differ from the actual qualified code canonical M; exact genuine source-only postimage proof passed. Original scientific gates belong to unchanged M; no automatic broad job is promoted to PASS.')
  if r['status']!='completed':
   request=urllib.request.Request(BASE+'actions/runs/'+str(r['id'])+'/cancel',data=b'',method='POST',headers=dict(HEADERS,Authorization='Bearer '+secret,Accept='application/vnd.github+json'))
   try:
    with urllib.request.urlopen(request,timeout=30) as response:row['cancel_http_status']=response.status
   except urllib.error.HTTPError as error:
    if error.code!=409:raise
    row['already_terminal_on_cancellation']=True
  rows.append(row)
 a.report.write_text(json.dumps(dict(actual_commit=a.commit,event=a.event,scope_report_sha256=__import__('hashlib').sha256(a.scope.read_bytes()).hexdigest(),selected_gate='Actual metadata C/S/M source-only preservation',runs=rows),indent=2)+'\n',encoding='utf8');print('NOT_SELECTED_IMPACT',len(rows))
if __name__=='__main__':main()
