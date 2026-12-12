"""Capture actual official55 artifact ZIP bytes, digest, CRC and member hashes."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,os,subprocess,urllib.request,urllib.error,zipfile
E=Path(__file__).parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--index',type=Path,required=True);p.add_argument('--censored',action='store_true');p.add_argument('--source',required=True);p.add_argument('--run',type=int,required=True);a=p.parse_args();assert len(a.source)==40 and all(c in '0123456789abcdef' for c in a.source)
doc=json.loads(a.index.read_bytes());record=next(v for v in doc['artifacts'] if v['name']=='original-external-coefficient55-'+a.optimization)
assert record['workflow_run']['head_sha']==a.source and record['workflow_run']['id']==a.run and not record['expired']
credential=subprocess.run(['git','credential','fill'],input=b'protocol=https\nhost=github.com\n\n',cwd=R,capture_output=True,check=True,env=dict(os.environ,GIT_TERMINAL_PROMPT='0'));token=dict(v.split('=',1) for v in credential.stdout.decode().splitlines() if '=' in v)['password']
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):return None
url=record['archive_download_url'];assert url.startswith('https://api.github.com/repos/abhedwig-cell/SWAP5/actions/artifacts/')
req=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','Accept-Encoding':'identity','User-Agent':'SWAP5-custody'})
try:response=urllib.request.build_opener(NoRedirect()).open(req,timeout=60)
except urllib.error.HTTPError as error:
 assert error.code in (301,302,303,307,308);location=error.headers['Location'];assert location.startswith('https://')
 response=urllib.request.urlopen(urllib.request.Request(location,headers={'Accept-Encoding':'identity','User-Agent':'SWAP5-custody'}),timeout=120)
with response:raw=response.read();assert response.status==200
assert len(raw)==record['size_in_bytes'] and 'sha256:'+H(raw)==record['digest']
stem='COEFFICIENT55_UBUNTU_'+a.optimization+('_ORIGINAL_CENSORED_ARTIFACT_V1' if a.censored else '_ORIGINAL_ARTIFACT_V1');out=E/(stem+'.zip')
with out.open('xb') as f:f.write(raw)
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 members={}
 for name in z.namelist():
  assert not PurePosixPath(name).is_absolute() and '..' not in PurePosixPath(name).parts
  data=z.read(name);members[name]=dict(bytes=len(data),sha256=H(data))
 observed_source=z.read('actual-source.txt').decode().strip() if 'actual-source.txt' in z.namelist() else None
 assert (observed_source in (None,a.source)) if a.censored else observed_source==a.source
 parts=[]
 if len(raw)>48*1024*1024:
  for i,at in enumerate(range(0,len(raw),48*1024*1024),1):
   data=raw[at:at+48*1024*1024];part=E/(out.name+'.part'+format(i,'03d'))
   with part.open('xb') as f:f.write(data)
   parts.append(dict(file=part.name,bytes=len(data),sha256=H(data)))
 else:parts=[dict(file=out.name,bytes=len(raw),sha256=H(raw))]
meta=dict(archive=out.name,bytes=len(raw),sha256=H(raw),parts=parts,members=members,artifact_id=record['id'],original_run_id=a.run,actual_workflow_source=a.source,actual_observed_producer_source=observed_source,censored_job=a.censored,optimization=a.optimization,original_artifact_name=record['name'],original_API_index=a.index.name,original_API_index_sha256=H(a.index.read_bytes()),role=('ORIGINAL_CENSORED_UBUNTU55_PARTIAL_ARTIFACT_NO_SUCCESS_OR_MODEL_EXECUTION_CLAIM' if a.censored else 'ORIGINAL_ACTUAL_UBUNTU_CURRENT55_SEVEN_FULL35_AND_SEPARATE_FEEDBACK_NATIVE_PUBLIC_CONTROLS_ARTIFACT_ALL_SUCCESS_OR_FAILURE_ROLES_RETAINED'),original_HTTP_archive_bytes_claimed=True,authorization_not_forwarded_to_signed_blob=True,archive_or_original_SOURCE_BUILD_native_metadata_rewritten=False)
(E/(stem+'.json')).write_text(json.dumps(meta,indent=2)+'\n')
mapping={'integration/f-ci/nomacro-complete01/'+stem+'.json':str(E/(stem+'.json'))}
for part in parts:mapping['integration/f-ci/nomacro-complete01/'+part['file']]=str(E/part['file'])
(E/('COEFFICIENT55_UBUNTU_'+a.optimization+('_ORIGINAL_CENSORED_ARTIFACT_DATA_MANIFEST_V1.json' if a.censored else '_ORIGINAL_ARTIFACT_DATA_MANIFEST_V1.json'))).write_text(json.dumps(mapping,indent=2)+'\n');print('ORIGINAL_ACTUAL_UBUNTU55_ARTIFACT_API_DIGEST_CRC_MEMBER_CUSTODY_PASS',a.optimization,record['id'],len(members),len(raw),H(raw),flush=True)
