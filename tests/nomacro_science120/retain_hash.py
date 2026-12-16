"""Keep actual hash/compile bytes; do not promote untested joint physics."""
import argparse,io,json,subprocess,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
R=Path(__file__).resolve().parents[2]
def retain(work,output):
 assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip();files={};bodies={};physical={};reports={}
 def add(n,b,p=None):
  assert n not in files;sha=H(b);files[n]=dict(member='bodies/'+sha,bytes=len(b),sha256=sha);bodies.setdefault(sha,b)
  if p:physical[n]=p
 for opt in ['O0','O2']:
  root=work/('science120-hash-'+opt+'-v2');q=json.loads((root/'EXECUTION_HASH120.json').read_bytes());assert q['matched_vectors']==37 and q['hash_caller_processes']==q['new_owner_compiles']==q['neutral_caller_compiles']==q['links']==1 and q['old_physics_compiles']==q['old_periods_reexecuted']==0
  assert len(q['events'])==4 and all(e['returncode']==0 and e['status']=='TERMINAL' for e in q['events']);manifest=json.loads(git('show',q['actual_source']+':integration/nomacro-science120/INPUTS/HASH_VECTORS120_V1.json'));lines=(root/'actual-hash-vectors.stdout').read_text().splitlines();assert len(lines)==37
  for i,(line,row) in enumerate(zip(lines,manifest['vectors']),1):assert line.split()==['HASH120',str(i),str(row['bytes']),row['sha256']]
  assert H((root/'mod_joint_soil_tissue_state120.o').read_bytes())==q['actual_owner_object_sha256'] and H((root/'mod_joint_soil_tissue_state120.mod').read_bytes())==q['actual_owner_module_sha256'];reports[opt]=q
  for p in sorted(root.rglob('*')):
   if p.is_file():add('products/'+opt+'/'+p.relative_to(root).as_posix(),p.read_bytes(),p)
 p=work/'science120-retained-coupled-inputs-v2/PREPARED120.json';prepared=json.loads(p.read_bytes());add('input-binding/PREPARED120.json',p.read_bytes(),p)
 sources={}
 for q in reports.values():
  for path,sha in q['source_sha256'].items():
   body=git('show',q['actual_source']+':'+path);assert H(body)==sha;sources[path]=dict(data=q['actual_source'],path=path,blob=git('rev-parse',q['actual_source']+':'+path).decode().strip(),bytes=len(body),sha256=sha)
 original=json.loads((R/'integration/nomacro-science120/SOURCE_FINDING120_V1.json').read_bytes())['original_custody'];mf=dict(schema='SCIENCE120_LOCAL_DEFINED_WIDTH_HASH_AND_REAL_NEW_OWNER_BUILD_V1',actual_retention_source=actor,files=files,reports=reports,actual_source_bindings=sources,original_compile_only_failure=original,matched_digest_vectors=74,actual_new_owner_compiles=2,actual_neutral_hash_caller_compiles=2,actual_links=2,actual_hash_caller_processes=2,old_physics_compiles=0,old_periods_reexecuted=0,new120_whole_state_physical_or_cold_qualified=False,whole_SWAP_energy_qualified=False,canonical_admitted=False,root_task_active=True)
 buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  z.writestr('MANIFEST.json',json.dumps(mf,indent=2)+'\n')
  for sha,b in sorted(bodies.items()):z.writestr('bodies/'+sha,b)
 raw=buf.getvalue();name='SCIENCE120_LOCAL_DEFINED_WIDTH_HASH_AND_REAL_NEW_OWNER_BUILD_V1.zip';path='integration/nomacro-science120/RAW/'+name;ref='refs/heads/codex/nomacro-science120-local-hash-data-v1';assert not git('for-each-ref','--format=%(refname)',ref)
 def g(*a,body=None):return subprocess.check_output(['git',*a],cwd=R,input=body)
 oid=g('hash-object','-w','--stdin',body=raw).decode().strip();tree=g('mktree',body=f'100644 blob {oid}\t{name}\n'.encode()).decode().strip()
 for n in ['RAW','nomacro-science120','integration']:tree=g('mktree',body=f'040000 tree {tree}\t{n}\n'.encode()).decode().strip()
 args=['commit-tree',tree,'-p',actor,'-p',original['data']]
 for p in sorted({r['pin']['data'] for r in prepared['materialized'].values()}):args+=['-p',p]
 data=g(*args,body=b'Retain actual120 local real-owner compilation and independent37-vector digests per O0/O2; joint physical/cold qualification still pending\n').decode().strip();g('update-ref',ref,data,'0'*40);pin=dict(data=data,ref=ref,path=path,blob=oid,bytes=len(raw),sha256=H(raw),logical_files=len(files),new120_whole_state_physical_or_cold_qualified=False)
 a=RetainedArchive(pin)
 for n,row in files.items():
  b=a.read(n);assert len(b)==row['bytes'] and H(b)==row['sha256'];assert n not in physical or physical[n].read_bytes()==b
 for row in sources.values():b=git('show',row['data']+':'+row['path']);assert len(b)==row['bytes'] and H(b)==row['sha256']
 pin['all_original_and_actual_Git_and_source_bytes_read_back']=True;output.write_text(json.dumps(pin,indent=2)+'\n');g('push','origin',ref+':'+ref);print(json.dumps(pin));return pin
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();retain(a.work,a.output)
