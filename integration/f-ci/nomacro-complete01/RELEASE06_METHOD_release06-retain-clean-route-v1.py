from pathlib import Path
import hashlib,io,json,os,subprocess,zipfile
E=Path(__file__).parent;W=E.parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');P='integration/f-ci/nomacro-complete01/';REF='refs/heads/codex/nomacro-release06-data01';H=lambda b:hashlib.sha256(b).hexdigest()
def g(*a,input=None,env=None):return subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*a],cwd=R,input=input,env=env)
head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
roots={}
for name in ['grass','hupsel','saltfarm']:
 roots['actual-build-'+name]=W/f'release06-clean-{name}-O2-v1'
 for mode in ['full','resume']:roots['actual-'+name+'-'+mode]=E/f'release06-{name}-{mode}-v1'
roots['actual-original-provider']=W/'release06-clean-provider-O2-v1';roots['actual-generic-build']=W/'release06-generic-hupsel-O2-v1';roots['actual-generic-prefix']=E/'release06-generic-hupsel-prefix-v1';roots['actual-generic-full']=E/'release06-generic-hupsel-full-v1'
files={}
for prefix,root in roots.items():
 assert root.is_dir()
 for path in root.rglob('*'):
  if path.is_file():files[prefix+'/'+path.relative_to(root).as_posix()]=path.read_bytes()
for name in ['RELEASE06_CLEAN_NAMED_ROUTE_V1.json','RELEASE06_GENERIC_INPUT_PROBE_V1.json','RELEASE06_INDEPENDENT_ROUTE_SCIENCE_V1.json','RELEASE06_MACRO_REFUSAL.stdout','RELEASE06_MACRO_REFUSAL.stderr','release06-named-clean-route-v1.py','release06-generic-input-probe-v1.py','release06-independent-route-science-v1.py','release06-retain-clean-route-v1.py']:files['actual-methods-and-reports/'+name]=(E/name).read_bytes()
files['actual-canonical-source-package.zip']=(W/'release06-canonical-package-v1/SWAP5-NOMACRO-RELEASE06-REVIEW.zip').read_bytes()
for actor in ['ade1ba7859','a49ca0941f',head]:
 for path in (['tools/solute/run_project.py'] if actor=='ade1ba7859' else ['tools/solute/run_original_project.py']):files['actual-original-tools/'+actor+'/'+path]=g('cat-file','blob',actor+':'+path)
stem='RELEASE06_CLEAN_CANONICAL_THREE_FULL_APPLICATIONS_COLD_SUFFIXES_GENERIC_HUPSEL_AND_ORIGINAL_ROLES_RAW_V1';out=E/(stem+'.zip')
with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for n,b in sorted(files.items()):z.writestr(n,b)
body=out.read_bytes();parts=[]
for i,at in enumerate(range(0,len(body),48*1024*1024),1):
 b=body[at:at+48*1024*1024];name=out.name if len(body)<=48*1024*1024 else out.name+'.part'+str(i).zfill(3);parts.append((name,b))
manifest=dict(archive=out.name,bytes=len(body),sha256=H(body),parts=[dict(file=n,bytes=len(b),sha256=H(b)) for n,b in parts],members={n:dict(bytes=len(b),sha256=H(b)) for n,b in files.items()},canonical_named_subject='5b28544af10acfa9f23a49ccc7fb0140bef78821',actual_retention_source=head,generic_application_compile_source='ade1ba7859',generic_application_execution_source='a49ca0941f',general_release_qualified=False,whole_scientific_equivalence='NOT_QUALIFIED',source_roles_rebound=False)
meta=json.dumps(manifest,indent=2).encode()+b'\n';ix=W/'release06-custody-index-v1/retain.index';assert not ix.exists();env=dict(os.environ,GIT_INDEX_FILE=str(ix));g('read-tree',head,env=env)
for n,b in [(stem+'.json',meta),*parts]:
 oid=g('hash-object','-w','--stdin',input=b).decode().strip();assert g('cat-file','blob',oid)==b;g('update-index','--add','--cacheinfo','100644,'+oid+','+P+n,env=env)
tree=g('write-tree',env=env).decode().strip();data=g('commit-tree',tree,'-p',head,input=b'Preserve exact clean canonical release06 application and interface evidence; not release promotion\n').decode().strip()
back=b''.join(g('cat-file','blob',data+':'+P+n) for n,b in parts);assert back==body
with zipfile.ZipFile(io.BytesIO(back)) as z:
 assert z.testzip() is None
 for n,pin in manifest['members'].items():b=z.read(n);assert len(b)==pin['bytes'] and H(b)==pin['sha256']
g('update-ref',REF,data,'0'*40)
q=dict(actual_data=data,archive=out.name,sha256=H(body),bytes=len(body),members=len(files),actual_Git_CRC_every_member_readback=True,general_release_qualified=False)
(E/'RELEASE06_CLEAN_ROUTE_GIT_CUSTODY_V1.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(json.dumps(q))
