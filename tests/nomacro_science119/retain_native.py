"""Retain original119 HTTPs, independent read and full original job logs."""
import argparse,io,json,subprocess,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
R=Path(__file__).resolve().parents[2]
def retain(http,audit,output):
 assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip();independent=json.loads((http/'INDEPENDENT_NATIVE119.json').read_bytes())
 assert independent['status']=='INDEPENDENT_ORIGINAL_NATIVE119_FOUR_COUPLED_PROFILES_FULL_EXTERNAL_ENERGY_PASS' and independent['positive_controls']==40 and independent['refusal_controls']==56 and independent['late_refusals_after_actual_soil']==36
 files={};bodies={};physical={}
 def add(n,b,p=None):
  assert n not in files;sha=H(b);files[n]=dict(member='bodies/'+sha,bytes=len(b),sha256=sha);bodies.setdefault(sha,b)
  if p:physical[n]=p
 for p in sorted(http.rglob('*')):
  if p.is_file():add('original-http/'+p.relative_to(http).as_posix(),p.read_bytes(),p)
 jobs=json.loads((http/'actions_runs_49266054386_jobs_per_page=100.json').read_bytes())
 assert jobs['total_count']==len(jobs['jobs'])==2
 for row in jobs['jobs']:
  assert row['conclusion']=='success' and row['head_sha']==independent['original_custody']['actual_source'];p=audit/('NATIVE_JOB'+str(row['id'])+'_FULL_DECODED119.json');log=json.loads(p.read_bytes())['content'];assert independent['original_custody']['actual_source'] in log and 'NATIVE119_ACTUAL_COUPLED_SOIL_SKIN_TISSUE_AND_FULL_EXTERNAL_ENERGY_PASS' in log;add('original-full-job/'+p.name,p.read_bytes(),p)
 for prefix in ['src/process/mod_soil_tissue_energy119.f90','tests/nomacro_science119','integration/nomacro-science119']:
  for p in git('ls-tree','-r','--name-only',actor,prefix).decode().splitlines():
   if '/RAW/' not in p:add('actual-source/'+p,git('show',actor+':'+p))
 pins=json.loads((R/'integration/nomacro-science119/CURRENT_CUSTODY_V1.json').read_bytes());mf=dict(schema='SCIENCE119_NATIVE_ORIGINAL_HTTP_ACTUAL_COUPLED_SOIL_SKIN_TISSUE_AND_FULL_EXTERNAL_ENERGY_V1',actual_retention_source=actor,files=files,independent_native_read=independent,original_full_job_logs_retained=True,local119=pins['local119'],previous_actual118_recovery=pins['previous_actual118_recovery'],whole_SWAP_energy_qualified=False,joint_native_publication_qualified=False,canonical_admitted=False,root_task_active=True)
 buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  z.writestr('MANIFEST.json',json.dumps(mf,indent=2)+'\n')
  for sha,b in sorted(bodies.items()):z.writestr('bodies/'+sha,b)
 raw=buf.getvalue();name='SCIENCE119_NATIVE_ORIGINAL_HTTP_COUPLED_SOIL_SKIN_TISSUE_FULL_EXTERNAL_ENERGY_RAW_V1.zip';path='integration/nomacro-science119/RAW/'+name;ref='refs/heads/codex/nomacro-science119-native-data-v1';assert not git('for-each-ref','--format=%(refname)',ref)
 def g(*a,body=None):return subprocess.check_output(['git',*a],cwd=R,input=body)
 oid=g('hash-object','-w','--stdin',body=raw).decode().strip();tree=g('mktree',body=f'100644 blob {oid}\t{name}\n'.encode()).decode().strip()
 for n in ['RAW','nomacro-science119','integration']:tree=g('mktree',body=f'040000 tree {tree}\t{n}\n'.encode()).decode().strip()
 args=['commit-tree',tree,'-p',actor,'-p',independent['original_custody']['actual_source']]
 for p in sorted({p['data'] for p in pins.values()}):args+=['-p',p]
 data=g(*args,body=b'Retain actual original native119 coupled balance and late refusal HTTPs plus full logs and independent reconstruction\n').decode().strip();g('update-ref',ref,data,'0'*40);pin=dict(data=data,ref=ref,path=path,blob=oid,bytes=len(raw),sha256=H(raw),logical_files=len(files),maximum_absolute_local_or_full_residual_J_cm2=independent['maximum_absolute_local_or_full_residual_J_cm2'],whole_SWAP_energy_qualified=False)
 ar=RetainedArchive(pin)
 for n,row in files.items():
  b=ar.read(n);assert len(b)==row['bytes'] and H(b)==row['sha256'];assert n not in physical or physical[n].read_bytes()==b
 pin['all_actual_Git_and_original_member_bytes_read_back']=True;output.write_text(json.dumps(pin,indent=2)+'\n');g('push','origin',ref+':'+ref);print(json.dumps(pin));return pin
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--http-directory',type=Path,required=True);p.add_argument('--audit',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();retain(a.http_directory,a.audit,a.output)
