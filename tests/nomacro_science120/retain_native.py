"""Preserve original native120 HTTP ZIPs, full logs and independent reread."""
import argparse,io,json,subprocess,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
R=Path(__file__).resolve().parents[2]

def retain(http,audit,output):
 assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip();independent=json.loads((http/'INDEPENDENT_NATIVE120.json').read_bytes());assert independent['thermal_prefixes']==48 and independent['directed_cold_refusals']==96 and independent['directed_cold_accepted']==16 and independent['digest_vectors']==148
 files={};bodies={};physical={}
 def add(n,b,p=None):
  assert n not in files;sha=H(b);files[n]=dict(member='bodies/'+sha,bytes=len(b),sha256=sha);bodies.setdefault(sha,b)
  if p is not None:physical[n]=p
 for p in sorted(http.rglob('*')):
  if p.is_file():add('original-http/'+p.relative_to(http).as_posix(),p.read_bytes(),p)
 jobs=json.loads((http/'actions_runs_49282996921_jobs_per_page=100.json').read_bytes());assert jobs['total_count']==len(jobs['jobs'])==2
 for row in jobs['jobs']:
  assert row['conclusion']=='success' and row['head_sha']==independent['original_custody']['actual_source'];p=audit/('NATIVE_JOB'+str(row['id'])+'_FULL_DECODED120.json');log=json.loads(p.read_bytes())['content'];assert independent['original_custody']['actual_source'] in log and 'NATIVE120_ACTUAL_HASH_JOINT_STATE_EXACT_COLD_ATOMIC_REFUSAL_AND_FULL_PREFIX_ENERGY_PASS' in log;add('original-full-job/'+p.name,p.read_bytes(),p)
 for prefix in ['src/process/mod_joint_soil_tissue_state120.f90','tests/nomacro_science120','integration/nomacro-science120']:
  for p in git('ls-tree','-r','--name-only',actor,prefix).decode().splitlines():
   if '/RAW/' not in p:add('actual-source/'+p,git('show',actor+':'+p))
 pins=json.loads((R/'integration/nomacro-science120/CURRENT_CUSTODY_V1.json').read_bytes());mf=dict(schema='SCIENCE120_NATIVE_ORIGINAL_HTTP_JOINT_STATE_COLD_ATOMIC_REFUSAL_AND_FULL_PREFIX_ENERGY_V1',actual_retention_source=actor,files=files,independent_native_read=independent,original_full_job_logs_retained=True,previous_custody=pins,whole_SWAP_energy_qualified=False,joint_original_application_native_publication_qualified=False,canonical_admitted=False,root_task_active=True)
 buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  z.writestr('MANIFEST.json',json.dumps(mf,indent=2,allow_nan=False)+'\n')
  for sha,b in sorted(bodies.items()):z.writestr('bodies/'+sha,b)
 raw=buf.getvalue();name='SCIENCE120_NATIVE_ORIGINAL_HTTP_JOINT_STATE_COLD_ATOMIC_REFUSAL_AND_FULL_PREFIX_ENERGY_V1.zip';path='integration/nomacro-science120/RAW/'+name;ref='refs/heads/codex/nomacro-science120-native-data-v1';assert not git('for-each-ref','--format=%(refname)',ref)
 def g(*a,body=None):return subprocess.check_output(['git',*a],cwd=R,input=body)
 oid=g('hash-object','-w','--stdin',body=raw).decode().strip();tree=g('mktree',body=f'100644 blob {oid}\t{name}\n'.encode()).decode().strip()
 for n in ['RAW','nomacro-science120','integration']:tree=g('mktree',body=f'040000 tree {tree}\t{n}\n'.encode()).decode().strip()
 args=['commit-tree',tree,'-p',actor,'-p',independent['original_custody']['actual_source']]
 for p in sorted({p['data'] for p in pins.values() if 'data' in p}):args+=['-p',p]
 data=g(*args,body=b'Retain genuine native120 joint thermal cold and refusal HTTP bytes full original logs and independent complete prefix energy\n').decode().strip();g('update-ref',ref,data,'0'*40);pin=dict(data=data,ref=ref,path=path,blob=oid,bytes=len(raw),sha256=H(raw),logical_files=len(files),thermal_prefixes=48,directed_cold_refusals=96,directed_cold_accepted=16,digest_vectors=148,whole_SWAP_energy_qualified=False)
 ar=RetainedArchive(pin)
 for n,row in files.items():
  b=ar.read(n);assert len(b)==row['bytes'] and H(b)==row['sha256'];assert n not in physical or physical[n].read_bytes()==b
 pin['all_actual_Git_and_original_member_bytes_read_back']=True;output.write_text(json.dumps(pin,indent=2)+'\n');g('push','origin',ref+':'+ref);print(json.dumps(pin));return pin
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--http-directory',type=Path,required=True);p.add_argument('--audit',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();retain(a.http_directory,a.audit,a.output)
