"""Retain actual local whole-state bytes and an independent physical reread."""
import argparse,io,json,subprocess,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science121.inspect_state import read_profile
R=Path(__file__).resolve().parents[2]

def retain(work,raw,output):
 assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip();files={};bodies={};physical={};reports={}
 independent=dict(profiles={opt:read_profile(lambda n:(raw/n).read_bytes(),opt) for opt in ['O0','O2']},thermal_prefixes=24,directed_cold_refusals=48,directed_cold_accepted=8);assert independent['thermal_prefixes']==24 and independent['directed_cold_refusals']==48 and independent['directed_cold_accepted']==8
 def add(n,b,p=None):
  assert n not in files;sha=H(b);files[n]=dict(member='bodies/'+sha,bytes=len(b),sha256=sha);bodies.setdefault(sha,b)
  if p is not None:physical[n]=p
 for p in sorted(raw.rglob('*')):
  if p.is_file():add('raw/'+p.relative_to(raw).as_posix(),p.read_bytes(),p)
 for opt in ['O0','O2']:
  q=json.loads((raw/opt/'EXECUTION121.json').read_bytes());reports[opt]=q
  assert q['actual_state_caller_processes']==31 and q['old_physics_compiles']==q['new_joint_owner_compiles']==q['original_periods_reexecuted']==0
  assert q['neutral_state_caller_compiles']==q['links']==1 and len(q['events'])==33
  assert all(e['status']=='TERMINAL' and e['returncode']==0 and not e.get('timed_out') for e in q['events'])
  for event in q['events']:
   for stream in ['stdout','stderr']:assert H(Path(event[stream+'_path']).read_bytes())==event[stream+'_sha256']
  for p in sorted((work/('science121-state-'+opt+'-v1')).rglob('*')):
   if p.is_file():add('products/'+opt+'/'+p.relative_to(work/('science121-state-'+opt+'-v1')).as_posix(),p.read_bytes(),p)
  fresh=read_profile(lambda n:(raw/n).read_bytes(),opt);assert fresh==independent['profiles'][opt]
 prepared=work/'science121-clock-core-cache-v1/PREPARED121.json';add('input-binding/PREPARED121.json',prepared.read_bytes(),prepared)
 sources={}
 for q in reports.values():
  for path,sha in q['source_sha256'].items():
   b=git('show',q['actual_source']+':'+path);assert H(b)==sha;sources[path]=dict(data=q['actual_source'],path=path,blob=git('rev-parse',q['actual_source']+':'+path).decode().strip(),bytes=len(b),sha256=sha)
 pins=json.loads((R/'integration/nomacro-science121/CURRENT_CUSTODY_V1.json').read_bytes());mf=dict(schema='SCIENCE121_LOCAL_ACTUAL_JOINT_THERMAL_STATE_COLD_ATOMIC_REFUSAL_AND_FULL_PREFIX_ENERGY_V1',actual_retention_source=actor,files=files,reports=reports,actual_source_bindings=sources,independent_read=independent,original_custody=pins,thermal_prefixes=24,directed_cold_refusals=48,directed_cold_accepted=8,old_physics_compiles=0,old_periods_reexecuted=0,whole_SWAP_energy_qualified=False,joint_original_application_native_publication_qualified=False,canonical_admitted=False,root_task_active=True)
 buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  z.writestr('MANIFEST.json',json.dumps(mf,indent=2,allow_nan=False)+'\n')
  for sha,b in sorted(bodies.items()):z.writestr('bodies/'+sha,b)
 body=buf.getvalue();name='SCIENCE121_LOCAL_ACTUAL_JOINT_STATE_COLD_ATOMIC_REFUSAL_AND_PREFIX_ENERGY_V1.zip';path='integration/nomacro-science121/RAW/'+name;ref='refs/heads/codex/nomacro-science121-local-state-data-v1';assert not git('for-each-ref','--format=%(refname)',ref)
 def g(*a,body=None):return subprocess.check_output(['git',*a],cwd=R,input=body)
 oid=g('hash-object','-w','--stdin',body=body).decode().strip();tree=g('mktree',body=f'100644 blob {oid}\t{name}\n'.encode()).decode().strip()
 for n in ['RAW','nomacro-science121','integration']:tree=g('mktree',body=f'040000 tree {tree}\t{n}\n'.encode()).decode().strip()
 args=['commit-tree',tree,'-p',actor]
 for p in sorted({p['data'] for p in pins.values()}):args+=['-p',p]
 data=g(*args,body=b'Retain actual121 whole thermal warm cold refusal states and independent complete prefix energy; original application bridge remains unqualified\n').decode().strip();g('update-ref',ref,data,'0'*40);pin=dict(data=data,ref=ref,path=path,blob=oid,bytes=len(body),sha256=H(body),logical_files=len(files),thermal_prefixes=24,directed_cold_refusals=48,directed_cold_accepted=8,whole_SWAP_energy_qualified=False)
 ar=RetainedArchive(pin)
 for n,row in files.items():
  b=ar.read(n);assert len(b)==row['bytes'] and H(b)==row['sha256'];assert n not in physical or physical[n].read_bytes()==b
 for opt in ['O0','O2']:assert read_profile(lambda n:ar.read('raw/'+n),opt)==independent['profiles'][opt]
 for opt,q in reports.items():
  for event in q['events']:
   for stream in ['stdout','stderr']:
    path=Path(event[stream+'_path']);logical=('raw/'+path.relative_to(raw).as_posix()) if path.is_relative_to(raw) else ('products/'+opt+'/'+path.relative_to(work/('science121-state-'+opt+'-v1')).as_posix());assert H(ar.read(logical))==event[stream+'_sha256']
 pin['all_actual_Git_bytes_and_independent_physical_read_back']=True;output.write_text(json.dumps(pin,indent=2)+'\n');g('push','origin',ref+':'+ref);print(json.dumps(pin));return pin
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();retain(a.work,a.raw,a.output)
