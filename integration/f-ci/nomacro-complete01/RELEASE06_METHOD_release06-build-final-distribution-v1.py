"""Build a fixed source distribution from actual admitted Git bytes; no model run."""
import argparse,hashlib,io,json,subprocess,zipfile
from pathlib import Path
R=None
P='integration/f-ci/nomacro-complete01/'
H=lambda body:hashlib.sha256(body).hexdigest()
def git(*args,input=None):return subprocess.check_output(['git',*args],cwd=R,input=input)

def main():
 global R
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--repository',type=Path,default=Path.cwd());parser.add_argument('--ref',required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();R=args.repository.resolve()
 source=git('rev-parse',args.ref+'^{commit}').decode().strip();receipt_path=P+'RELEASE06_CANONICAL_ADMISSION_RECEIPT_V1.json';receipt=json.loads(git('cat-file','blob',source+':'+receipt_path))
 assert receipt['release_judgements']['TECHNICAL_RELEASE_READY'] is True and receipt['release_judgements']['PRACTICAL_FUNCTIONAL_COMPLETE'] is True
 assert receipt['release_judgements']['HISTORICAL_COMPATIBILITY_COMPLETE'] is False and receipt['release_judgements']['SCIENTIFIC_EQUIVALENCE']=='NOT_QUALIFIED'
 admitted=receipt['actual_canonical_merge'];git('merge-base','--is-ancestor',admitted,source)
 assert not git('diff','--name-only','820f3192bf5712bc3cfd5863357d44f4910d2daf',source,'--','app','src','reference','tools/solute/run_water.py','tools/solute/run_original_project.py','tools/solute/qualify_practical_release06.py')
 paths=['app','src','tools/solute','tools/vq','reference/swap-4.3.1/projects','reference/swap-4.3.1/source-archives','reference/swap-4.3.1/patches','docs/getting-started.md','docs/science/RELEASE06_PRACTICAL_USER_ROUTE.md','README.md',receipt_path,P+'RELEASE06_RECOVERY.md',P+'RELEASE06_SCOPE_CATALOG_V1.json',P+'RELEASE06_PORTABLE_SCIENCE_V1.json','tests/nomacro_drainage/frost_boundary_convergence.py','tests/nomacro_drainage/original_output_inactive_selector06.py','tests/nomacro_drainage/practical_release06_archive.py','tests/nomacro_scheduled_subsurface/original_output_files.py']
 raw=git('archive','--format=zip',source,*paths)
 # git archive can apply Windows export EOL conversion. Use its selected path
 # inventory, then read the exact committed blobs in one batch instead.
 with zipfile.ZipFile(io.BytesIO(raw)) as archive:names=[name for name in archive.namelist() if not name.endswith('/')]
 assert all('\n' not in name for name in names)
 batch=git('cat-file','--batch',input=b''.join((source+':'+name+'\n').encode() for name in names));offset=0;files={}
 for name in names:
  end=batch.index(b'\n',offset);oid,kind,size=batch[offset:end].split();assert kind==b'blob';size=int(size);offset=end+1;body=batch[offset:offset+size];offset+=size;assert batch[offset:offset+1]==b'\n';offset+=1
  assert hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()==oid.decode();files[name]=body
 assert offset==len(batch)
 assert json.loads(files[receipt_path])==receipt
 manifest=dict(release_candidate='SWAP5-NOMACRO-RELEASE06',distribution_kind='Qualified practical nonmacro source distribution',source_commit=source,qualified_runtime_canonical_merge=admitted,qualified_original_application_package_source='820f3192bf5712bc3cfd5863357d44f4910d2daf',runtime_relevant_source_bytes_unchanged=True,release_judgements=receipt['release_judgements'],scope=['General original-project input/build/run/restart command within the accepted reader domain','Grassgrowth1827','Hupsel1096','Prepared SaltFarm04dS1461'],exclusions=['Active macropores','SWTILL1 with SWBOTB9'],science='NOT_QUALIFIED whole scientific equivalence; original limitations preserved',files={name:H(body) for name,body in sorted(files.items())})
 files['RELEASE_MANIFEST.json']=json.dumps(manifest,indent=2).encode()+b'\n'
 target=args.output.resolve();assert not target.exists();target.parent.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
  for name,body in sorted(files.items()):
   info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;archive.writestr(info,body)
 with zipfile.ZipFile(target) as archive:
  assert archive.testzip() is None
  for name,body in files.items():assert archive.read(name)==body,name
 q=dict(status='EXACT_ADMITTED_PRACTICAL_SOURCE_DISTRIBUTION_ALL_MEMBERS_VERIFIED',release_id='SWAP5-NOMACRO-RELEASE06',archive=target.name,source_commit=source,qualified_runtime_canonical_merge=admitted,sha256=H(target.read_bytes()),bytes=target.stat().st_size,members=len(files),manifest_sha256=H(files['RELEASE_MANIFEST.json']),admission_receipt_sha256=H(files[receipt_path]),compiler_executions=0,model_executions=0,whole_scientific_equivalence='NOT_QUALIFIED')
 target.with_suffix('.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q))
if __name__=='__main__':main()
