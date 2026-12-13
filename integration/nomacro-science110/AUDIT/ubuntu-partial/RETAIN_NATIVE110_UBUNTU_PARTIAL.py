import hashlib,io,json,os,pathlib,subprocess,zipfile
W=pathlib.Path(__file__).parent;R=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');D=W.parent/'science110-native-original-http-v1/49167699819-ubuntu-terminal-cut';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*args,body=None,env=None):return subprocess.check_output(['git',*args],cwd=R,input=body,env=env)
ref='refs/heads/codex/nomacro-science110-ubuntu-original-partial-data';assert subprocess.run(['git','show-ref','--verify','--quiet',ref],cwd=R).returncode==1
cut=json.loads((D/'ORIGINAL_HTTP_CUSTODY110.json').read_bytes());entry=next(r for r in cut['original_HTTPs'] if r['artifact']==16698586742);raw=(D/'16698586742.zip').read_bytes();assert H(raw)==entry['sha256'] and len(raw)==entry['bytes'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;index=json.loads((D/'16698586742-MEMBERS.json').read_bytes())
for n,row in index.items():b=z.read(n);assert len(b)==row['bytes'] and H(b)==row['sha256']
old=json.loads(z.read('NATIVE110.json'));assert old['actual_source']==cut['actual_source']=='a501a6b4058ee86a3e93c0fef745bdf70bba7505' and old['status']=='NATIVE110_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED'
env=dict(os.environ,GIT_INDEX_FILE=str(W/'ubuntu-partial110.index'));git('read-tree','--empty',env=env);paths={}
def add(path,body):
 blob=git('hash-object','-w','--stdin',body=body).decode().strip();git('update-index','--add','--cacheinfo','100644,'+blob+','+path,env=env);paths[path]=dict(bytes=len(body),sha256=H(body),blob=blob)
prefix='integration/nomacro-science110/RAW/SCIENCE110_UBUNTU_ORIGINAL_PARTIAL_HTTP_V1.zip';parts=[]
for i,offset in enumerate(range(0,len(raw),32*1024**2)):
 path=prefix+'.part'+str(i).zfill(3);body=raw[offset:offset+32*1024**2];add(path,body);parts.append(dict(path=path,**paths[path]))
for p in sorted(D.glob('*.json')):add('integration/nomacro-science110/AUDIT/ubuntu-partial/'+p.name,p.read_bytes())
for name in ['151250972515-ORIGINAL_NATIVE110_FULL_JOB.log','RETAIN_NATIVE110_UBUNTU_PARTIAL.py','FETCH_NATIVE110_UBUNTU_TERMINAL_CUT.py']:add('integration/nomacro-science110/AUDIT/ubuntu-partial/'+name,(W/name).read_bytes())
manifest=dict(format='EXACT_ORIGINAL_NATIVE110_HTTP_BYTE_PARTS_V1',actual_source=cut['actual_source'],original_artifact=16698586742,original_run=49167699819,original_role='UBUNTU_ORIGINAL_PERMISSION_LAUNCH_FAILURE_AFTER_O0_BRADEN_GASH_PASS; NOT_A_FULL_NATIVE_PASS',sha256=H(raw),bytes=len(raw),parts=parts,join_recipe='Concatenate numbered parts in listed order without decoding; verify whole SHA256 then original ZIP CRC and each regular member',member_index_path='integration/nomacro-science110/AUDIT/ubuntu-partial/16698586742-MEMBERS.json',all_original_regular_members_read=True,passed_closed_blocks=['O0/Braden','O0/Gash','O0/bare/rollback'],pending=['O0/bare/public','O2'],physical_model_or_native_bytes_rewritten=False)
mp='integration/nomacro-science110/AUDIT/SCIENCE110_UBUNTU_ORIGINAL_PARTIAL_CUSTODY_V1.json';add(mp,(json.dumps(manifest,indent=2)+'\n').encode());tree=git('write-tree',env=env).decode().strip();commit=git('commit-tree',tree,'-p',cut['actual_source'],body=b'Preserve exact original Ubuntu110 partial native HTTP, negative launch role and completed O0 proof bytes\n').decode().strip();git('update-ref',ref,commit,'0'*40)
actual=b''.join(git('cat-file','blob',commit+':'+p['path']) for p in parts);assert actual==raw and H(actual)==H(raw)
check=zipfile.ZipFile(io.BytesIO(actual));assert check.testzip() is None
for n,row in index.items():b=check.read(n);assert H(b)==row['sha256'] and len(b)==row['bytes']
pin=dict(data=commit,ref=ref,manifest_path=mp,sha256=H(raw),bytes=len(raw),parts=parts,all_actual_git_parts_and_ZIP_members_readback=True,original_source=cut['actual_source'],original_HTTP_artifact=16698586742,regular_members=len(index));(W/'ACTUAL_UBUNTU_PARTIAL110_CUSTODY_V1.json').write_text(json.dumps(pin,indent=2)+'\n');print(json.dumps(pin))
