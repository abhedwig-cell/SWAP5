"""Preserve actual internal retry evidence including original negative/harness roles."""
import argparse,io,json,subprocess,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science121.inspect_internal import inspect
R=Path(__file__).resolve().parents[2]

def retain(work,output):
 assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip();audit=work/'science121-original-thermal-transaction-audit-v1';raw=work/'science121-internal-application-raw-v1';negative=work/'science121-internal-negative-raw-v1'
 fresh=inspect(work,raw,negative,audit/'INDEPENDENT_INTERNAL_APPLICATION121_RETENTION_READ_V1.json');old=json.loads((audit/'INDEPENDENT_INTERNAL_APPLICATION121_V1.json').read_bytes())
 def stable(q):return {k:v for k,v in q.items() if k!='actual_reader_source'}
 assert stable(fresh)==stable(old);files={};bodies={};physical={}
 def add(name,body,path=None):
  assert name not in files;sha=H(body);files[name]=dict(member='bodies/'+sha,bytes=len(body),sha256=sha);bodies.setdefault(sha,body)
  if path is not None:physical[name]=path
 for label,root in [('positive-raw',raw),('negative-raw',negative)]:
  for path in sorted(root.rglob('*')):
   if path.is_file():add(label+'/'+path.relative_to(root).as_posix(),path.read_bytes(),path)
 for opt in ['O0','O2']:
  for mode in ['retry','omitted']:
   root=work/('science121-internal-'+mode+'-'+opt+'-v1');q=json.loads((root/'OBSERVER_BUILD121.json').read_bytes());assert q['actual_compiles']==q['actual_links']==1 and q['numerical_units_compiled']==q['legacy_units_compiled']==q['model_executions']==0
   assert q['last_returncode']==0 and q['omitted_private_restore']==(mode=='omitted')
   for path,sha in q['dependencies'].items():assert H(Path(path).read_bytes())==sha
   for path in sorted(root.rglob('*')):
    if path.is_file():add('products/'+mode+'/'+opt+'/'+path.relative_to(root).as_posix(),path.read_bytes(),path)
 for name in ['INDEPENDENT_INTERNAL_APPLICATION121_V1.json','INDEPENDENT_INTERNAL_APPLICATION121_RETENTION_READ_V1.json','ORIGINAL_ENERGY_READER_INTERNAL121_FIRST_READ_V1.json','RETAINED_APPLICATION112_MATERIALIZATION121_V1.json']:
  path=audit/name;add('independent/'+name,path.read_bytes(),path)
 cache=work/'science121-retained-energy112-cache-v1';path=cache/'MATERIALIZATION116.json';add('input-binding/MATERIALIZATION116.json',path.read_bytes(),path)
 for path in sorted((R/'tests/nomacro_science121').glob('*')):
  if path.is_file():add('actual-retention-source/'+path.relative_to(R).as_posix(),git('show',actor+':'+path.relative_to(R).as_posix()))
 pins=json.loads((R/'integration/nomacro-science121/CURRENT_CUSTODY_V1.json').read_bytes());mf=dict(schema='SCIENCE121_LOCAL_ACTUAL_SAME_WORKER_B1_INTERNAL_ROLLBACK_RETRY_NATIVE_AND_PREFIX_ENERGY_V1',actual_retention_source=actor,files=files,independent_read=fresh,original_custody=pins,thermal_prefixes=926,actual_internal_thermal_refusals=2,actual_omitted_private_restore_controls=2,actual_bridge_observer_compiles=4,actual_links=4,actual_original_workers=4,accepted_changed_suffix_days=2,original_full_periods_reexecuted=0,all_legacy_private_heap_qualified=False,whole_SWAP_energy_qualified=False,joint121_original_application_owner_selected=False,original_O0_negative_harness_cleanup_failure_preserved=True,root_task_active=True)
 buffer=io.BytesIO()
 with zipfile.ZipFile(buffer,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  z.writestr('MANIFEST.json',json.dumps(mf,indent=2)+'\n')
  for sha,body in sorted(bodies.items()):z.writestr('bodies/'+sha,body)
 body=buffer.getvalue();assert len(body)<32*1024**2
 name='SCIENCE121_LOCAL_ACTUAL_SAME_WORKER_B1_INTERNAL_ROLLBACK_RETRY_NATIVE_AND_PREFIX_ENERGY_V1.zip';path='integration/nomacro-science121/RAW/'+name;ref='refs/heads/codex/nomacro-science121-internal-application-data-v1';assert not git('for-each-ref','--format=%(refname)',ref)
 def g(*args,body=None):return subprocess.check_output(['git',*args],cwd=R,input=body)
 oid=g('hash-object','-w','--stdin',body=body).decode().strip();tree=g('mktree',body=f'100644 blob {oid}\t{name}\n'.encode()).decode().strip()
 for n in ['RAW','nomacro-science121','integration']:tree=g('mktree',body=f'040000 tree {tree}\t{n}\n'.encode()).decode().strip()
 args=['commit-tree',tree,'-p',actor]
 for data in sorted({p['data'] for p in pins.values()}):args+=['-p',data]
 data=g(*args,body=b'Retain genuine same-worker B1 refusal and direct retry proof, complete warm CDE native bytes and independently read full declared energy; preserve omitted-restore and original O0 harness failure roles\n').decode().strip();g('update-ref',ref,data,'0'*40)
 pin=dict(data=data,ref=ref,path=path,blob=oid,bytes=len(body),sha256=H(body),logical_files=len(files),thermal_prefixes=926,actual_internal_thermal_refusals=2,actual_omitted_private_restore_controls=2,whole_SWAP_energy_qualified=False)
 retained=RetainedArchive(pin)
 for name,row in files.items():
  b=retained.read(name);assert H(b)==row['sha256'] and len(b)==row['bytes'];assert name not in physical or physical[name].read_bytes()==b
 again=inspect(work,raw,negative,audit/'INDEPENDENT_INTERNAL_APPLICATION121_POST_GIT_READ_V1.json');assert stable(again)==stable(fresh)
 pin.update(all_actual_Git_bytes_read_back=True,all_scientific_input_images_identical_to_independent_physical_reread=True);output.write_text(json.dumps(pin,indent=2)+'\n');g('push','origin',ref+':'+ref);print(json.dumps(pin));return pin

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();retain(a.work,a.output)
