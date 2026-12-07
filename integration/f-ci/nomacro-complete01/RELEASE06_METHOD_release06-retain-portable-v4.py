"""Preserve original successful HTTP artifacts without recompression or role changes."""
from pathlib import Path
import hashlib,io,json,os,subprocess,urllib.request,zipfile
E=Path(__file__).parent;W=E.parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');P='integration/f-ci/nomacro-complete01/';REF='refs/heads/codex/nomacro-release06-data01';RUN=47785891088;CARRIER='bd70199cb1e8c294309e7d19f339e9d85d40c448';SOURCE='820f3192bf5712bc3cfd5863357d44f4910d2daf'
H=lambda raw:hashlib.sha256(raw).hexdigest()
def git(*args,input=None,env=None):return subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*args],cwd=R,input=input,env=env)
def api(path):return json.load(urllib.request.urlopen(urllib.request.Request('https://api.github.com/repos/abhedwig-cell/SWAP5/'+path,headers={'User-Agent':'SWAP5-release06-observer'}),timeout=30))
head=git('rev-parse','HEAD').decode().strip();prior=git('rev-parse',REF).decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all')
run=api('actions/runs/'+str(RUN));assert run['status']=='completed' and run['conclusion']=='success' and run['head_sha']==CARRIER
artifacts=api('actions/runs/'+str(RUN)+'/artifacts')['artifacts'];assert len(artifacts)==4
files={};rows=[]
for artifact in artifacts:
 assert artifact['workflow_run']['head_sha']==CARRIER
 name=artifact['name'];host='ubuntu' if 'ubuntu' in name else 'windows';opt='O0' if '-O0-' in name else 'O2';raw=(E/f'release06-portable-run{RUN}'/f'release06-{host}-{opt}-original.zip').read_bytes();assert artifact['digest']=='sha256:'+H(raw)
 report_name=f'RELEASE06_{host.upper()}_{opt}_INDEPENDENT_V1.json';report=json.loads((E/report_name).read_text());assert report['artifact_sha256']==H(raw) and report['source']==SOURCE and len(report['applications'])==3
 with zipfile.ZipFile(io.BytesIO(raw)) as archive:
  assert archive.testzip() is None
  for member,pin in report['artifact_member_inventory'].items():
   body=archive.read(member);assert len(body)==pin['bytes'] and H(body)==pin['sha256']
 archive_name=f'RELEASE06_PORTABLE_{host.upper()}_{opt}_ORIGINAL_HTTP_V1.zip';files[archive_name]=raw;files[report_name]=(E/report_name).read_bytes()
 rows.append(dict(host=host,optimization=opt,artifact_id=artifact['id'],original_name=name,original_HTTP_sha256=H(raw),bytes=len(raw),retained_archive=archive_name,independent_reader_report=report_name,independent_reader_sha256=H(files[report_name]),applications=report['applications']))
assert {(row['host'],row['optimization']) for row in rows}=={(host,opt) for host in ['windows','ubuntu'] for opt in ['O0','O2']}
q=dict(status='TWELVE_CLEAN_FULL_APPLICATIONS_WINDOWS_UBUNTU_O0_O2_INDEPENDENTLY_VERIFIED',run_id=RUN,actual_carrier=CARRIER,actual_source=SOURCE,actual_retention_source=head,original_HTTP_ZIPs_recompressed=False,original_source_or_failure_roles_rebound=False,original_run_status='completed',original_run_conclusion='success',contexts=rows,original_provider_optimization='O2',generated_donor_and_kernel_optimization='Per-context O0/O2',whole_scientific_equivalence='NOT_QUALIFIED',general_release_admission=False)
files['RELEASE06_PORTABLE_SCIENCE_V1.json']=json.dumps(q,indent=2).encode()+b'\n'
for path in E.glob('release06-*.py'):files['RELEASE06_METHOD_'+path.name]=path.read_bytes()
index=W/'release06-custody-index-v4/retain.index';assert not index.exists();env=dict(os.environ,GIT_INDEX_FILE=str(index));git('read-tree',prior,env=env)
for name,body in files.items():
 oid=git('hash-object','-w','--stdin',input=body).decode().strip();assert git('cat-file','blob',oid)==body;git('update-index','--add','--cacheinfo','100644,'+oid+','+P+name,env=env)
tree=git('write-tree',env=env).decode().strip();data=git('commit-tree',tree,'-p',prior,'-p',head,input=b'Preserve exact original portable release06 HTTP artifacts and independent full native ledger transaction reads\n').decode().strip()
for name,body in files.items():assert git('cat-file','blob',data+':'+P+name)==body
git('update-ref',REF,data,prior);(E/'RELEASE06_PORTABLE_SCIENCE_V1.json').write_bytes(files['RELEASE06_PORTABLE_SCIENCE_V1.json'])
receipt=dict(status='ORIGINAL_FOUR_HTTP_ZIPS_AND_ALL_INDEPENDENT_READS_RETAINED_AND_GIT_BYTES_READ_BACK',actual_data=data,previous_data=prior,run_id=RUN,actual_carrier=CARRIER,actual_source=SOURCE,retention_source=head,files={name:dict(bytes=len(body),sha256=H(body)) for name,body in files.items()},original_roles_unchanged=True)
(E/'RELEASE06_PORTABLE_GIT_CUSTODY_V4.json').write_text(json.dumps(receipt,indent=2)+'\n');print(data,len(files),sum(len(body) for body in files.values()))
