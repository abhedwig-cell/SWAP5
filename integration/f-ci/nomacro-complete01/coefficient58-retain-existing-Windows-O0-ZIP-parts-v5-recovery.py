from pathlib import Path
import hashlib,io,json,os,subprocess,zipfile
E=Path(__file__).parent;W=E.parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');P='integration/f-ci/nomacro-complete01/';REF='refs/heads/codex/nomacro-calendar58-data01';OLD='6c1f915353eef476897fd1abfba6688ff2eb9713'
H=lambda b:hashlib.sha256(b).hexdigest();g=lambda *a,**kw:subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*a],cwd=R,**kw)
head=g('rev-parse','HEAD').decode().strip();assert head=='42ccc8ca703f001e588fa4b2574b988f3404bf5e' and g('rev-parse',REF).decode().strip()==OLD
stem='COEFFICIENT58_WINDOWS_O0_NATIVE_PUBLIC_AND_ENABLED_MONTHLY_OUTPUT_RAW_V5';out=E/(stem+'.zip');body=out.read_bytes();assert len(body)==224223684;original=E/'coefficient58-retain-Windows-O0-controls-and-enabled-monthly-v5.py'
failure=E/'COEFFICIENT58_WINDOWS_O0_RETENTION_SINGLE_FILE_LIMIT_FAILURE_V1.json';assert not failure.exists();failure.write_text(json.dumps(dict(role='STORAGE_PACKER_SINGLE_FILE_LIMIT_REFUSAL_NOT_MODEL_FAILURE',original_executed_packer_sha256=H(original.read_bytes()),original_archive_bytes=len(body),original_archive_sha256=H(body),error='assert len(body)<48MiB after successful ZIP creation; no Git update occurred',recovery='Preserve existing exact ZIP, split losslessly into48MiB byte parts; no repack or model execution',compiler_executions=0,model_executions=0),indent=2)+'\n')
members={}
with zipfile.ZipFile(io.BytesIO(body)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 for name in z.namelist():
  raw=z.read(name)
  if name.startswith('work/'):path=W/name[5:]
  elif name.startswith(('original-records-and-controllers/','actual-retention-controller/')):path=E/name.split('/',1)[1]
  else:raise AssertionError(('Unknown actual packer member',name))
  assert path.read_bytes()==raw,('Changed original retained bytes',name);members[name]=dict(bytes=len(raw),sha256=H(raw))
parts=[]
for i,at in enumerate(range(0,len(body),48*2**20),1):
 raw=body[at:at+48*2**20];path=E/(out.name+'.part'+str(i).zfill(3));assert not path.exists();path.write_bytes(raw);parts.append(dict(file=path.name,bytes=len(raw),sha256=H(raw)))
q=dict(archive=out.name,bytes=len(body),sha256=H(body),parts=parts,members=members,actual_original_packer_source=head,actual_original_packer_executed_bytes_sha256=H(original.read_bytes()),actual_recovery_controller_sha256=H(Path(__file__).read_bytes()),roles='Original completed six WindowsO0 native/public controls plus separate4day enabled monthly output; original disabled-output and observer failures unchanged; existing original ZIP byte parts only, no repack; no global or canonical admission',SOURCE_actual_repository_for_supplemental_stdin_fixture_identifies_checkout_not_unrecorded_controller_bytes=True,canonical_admission=False)
manifest=E/(stem+'.json');assert not manifest.exists();manifest.write_text(json.dumps(q,indent=2)+'\n');files=[manifest,*[E/v['file'] for v in parts],failure,Path(__file__)]
index=W/'t54final-index-v1/coefficient58-data5-recovery.index';assert not index.exists();env=dict(os.environ,GIT_INDEX_FILE=str(index));g('read-tree',OLD,env=env)
for p in files:oid=g('hash-object','-w','--stdin',input=p.read_bytes()).decode().strip();g('update-index','--add','--cacheinfo','100644',oid,P+p.name,env=env)
tree=g('write-tree',env=env).decode().strip();commit=g('commit-tree',tree,'-p',OLD,'-p',head,input=b'Retain exact original58 Windows O0 native public and enabled monthly output via original ZIP byte parts\n').decode().strip();g('update-ref',REF,commit,OLD)
read=b''.join(g('cat-file','blob',commit+':'+P+v['file']) for v in parts);assert read==body
with zipfile.ZipFile(io.BytesIO(read)) as z:
 assert z.testzip() is None
 for name,v in members.items():assert H(z.read(name))==v['sha256']
assert g('rev-parse','HEAD').decode().strip()==head and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
print('ORIGINAL58_WINDOWS_O0_NATIVE_PUBLIC_MONTHLY_PARTS_RETAINED',commit,len(members),len(body),H(body),flush=True)
subprocess.run(['git','-c','pack.threads=2','-c','pack.window=0','push','origin',REF+':'+REF],cwd=R,check=True,timeout=420)
