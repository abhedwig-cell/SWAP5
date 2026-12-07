"""Read the final package manifest and run its public help outside Git."""
from pathlib import Path,PurePosixPath
import hashlib,json,subprocess,sys,zipfile,os
E=Path(__file__).parent;W=E.parent;D=W/'release06-final-source-distribution-v1';R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
H=lambda b:hashlib.sha256(b).hexdigest()
archive=D/'SWAP5-NOMACRO-RELEASE06-SOURCE.zip';pin=json.loads(archive.with_suffix('.json').read_text());assert H(archive.read_bytes())==pin['sha256']
out=D/'independent-package-read';out.mkdir(exist_ok=False)
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None;manifest=json.loads(z.read('RELEASE_MANIFEST.json'));assert H(z.read('RELEASE_MANIFEST.json'))==pin['manifest_sha256']
 assert set(z.namelist())==set(manifest['files'])|{'RELEASE_MANIFEST.json'}
 for name,digest in manifest['files'].items():
  body=z.read(name);assert H(body)==digest
  path=PurePosixPath(name);assert not path.is_absolute() and '..' not in path.parts
  target=out/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body)
 source=manifest['source_commit'];names=list(manifest['files']);batch=subprocess.check_output(['git','cat-file','--batch'],cwd=R,input=b''.join((source+':'+n+'\n').encode() for n in names));offset=0
 for name in names:
  end=batch.index(b'\n',offset);oid,kind,size=batch[offset:end].split();assert kind==b'blob';size=int(size);offset=end+1;body=batch[offset:offset+size];offset+=size+1;assert body==z.read(name)
 assert offset==len(batch)
commands=[]
for path in ['tools/solute/run_original_project.py','tools/solute/run_water.py']:
 command=[sys.executable,'-B',path,'--help'];process=subprocess.run(command,cwd=out,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1'),capture_output=True,timeout=30);assert process.returncode==0,process.stderr
 assert b'usage:' in process.stdout;commands.append(dict(script=path,returncode=0,stdout_sha256=H(process.stdout),stderr_sha256=H(process.stderr)))
report=dict(status='FINAL_SOURCE_PACKAGE_ALL_MEMBERS_EQUAL_ACTUAL_GIT_BLOBS_PUBLIC_HELP_OUTSIDE_GIT_PASS',archive_sha256=pin['sha256'],source_commit=source,qualified_runtime_canonical_merge=pin['qualified_runtime_canonical_merge'],members=pin['members'],public_commands=commands,model_executions=0,compiler_executions=0)
(E/'RELEASE06_FINAL_SOURCE_PACKAGE_READ_V1.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8',newline='\n')
for source_path,name in [(archive,'RELEASE06_FINAL_SOURCE_DISTRIBUTION.zip'),(archive.with_suffix('.json'),'RELEASE06_FINAL_SOURCE_DISTRIBUTION.json'),(D/'SWAP5-NOMACRO-RELEASE06.zip','RELEASE06_DISTRIBUTION_EXPORT_EOL_OBSERVATION_V1.zip')]:
 raw=source_path.read_bytes();target=E/name;assert not target.exists();target.write_bytes(raw);assert target.read_bytes()==raw
(E/'RELEASE06_DISTRIBUTION_EXPORT_EOL_OBSERVATION_V1.json').write_text(json.dumps(dict(role='Packaging observation, not a physical model failure',original_archive_sha256=H((D/'SWAP5-NOMACRO-RELEASE06.zip').read_bytes()),issue='git archive used Windows CRLF export conversion for unspecified text attributes',resolution='Final SOURCE archive reads every actual Git blob via cat-file batch and verifies its object identity; no source or physics changed',final_archive_sha256=pin['sha256']),indent=2)+'\n',encoding='utf8')
print(json.dumps(report))
