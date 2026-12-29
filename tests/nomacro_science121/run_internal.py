"""One changed warm+CDE suffix: actual same-worker internal B1 rollback/retry."""
import argparse,contextlib,copy,json,os,shutil,traceback,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H
from tests.nomacro_science112.custody import Archive
from app.soil_energy112.original_project import identity,host
R=Path(__file__).resolve().parents[2]

def run(work,raw,opt,omitted=False,original_read=None):
 assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip()
 cache=work/'science121-retained-energy112-cache-v1';bundle=cache/opt/'selected';case=cache/'application/case';forcing=cache/'application/energy26.dat'
 material=json.loads((cache/'MATERIALIZATION116.json').read_bytes())
 for name,row in material['materialized'].items():assert H((cache/name).read_bytes())==row['sha256']
 original_binding,project=identity(bundle,case,forcing);assert project.solute and not project.age and not project.macro
 mode='omitted' if omitted else 'retry';build=work/('science121-internal-'+mode+'-'+opt+'-v1');meta=json.loads((build/'OBSERVER_BUILD121.json').read_bytes());exe=build/'internal-thermal121.exe'
 assert meta['status']=='INTERNAL_ROLLBACK_OBSERVER_BRIDGE_COMPILE_AND_LITERAL_LINK_PASS' and meta['omitted_private_restore']==omitted and H(exe.read_bytes())==meta['executable_sha256']
 publisher=bundle/('restart_publish.dll' if os.name=='nt' else 'restart_publish.so')
 assert H(publisher.read_bytes())==original_binding['build']['restart_publisher']['library_sha256']
 target=build/publisher.name
 if target.exists():assert target.read_bytes()==publisher.read_bytes()
 else:shutil.copyfile(publisher,target)
 root=raw/(mode+'-'+opt);root.mkdir(parents=True,exist_ok=False)
 # Actual retained day1 is reused; its binding and original scientific role stay intact.
 origin=root/'original-day1';receipt=host.verify_checkpoint(cache/opt/'accepted-day1.zip',1,original_binding,origin)
 pin=material['retained'];archive=None if original_read else Archive(pin);logical='local/'+opt+'/public/application/selected/full/accepted-column-1-day-2.zip';teacher=(original_read or archive.read)(logical)
 teacher_path=cache/opt/'accepted-day2-teacher.zip'
 if teacher_path.exists():assert teacher_path.read_bytes()==teacher
 else:teacher_path.write_bytes(teacher)
 teacher_origin=cache/opt/'day2-teacher-origin'
 if not teacher_origin.exists():host.verify_checkpoint(teacher_path,2,original_binding,teacher_origin)
 else:
  with zipfile.ZipFile(teacher_path) as z:
   for name in ['result.end','macro.bin']:assert (teacher_origin/name).read_bytes()==z.read(name)
 binding=copy.deepcopy(original_binding);binding['build']['actual_energy_donor_sha256']=H(exe.read_bytes());binding['build']['internal_rollback_qualification121']=dict(actual_source=actor,observer_sha256=meta['executable_sha256'],original_binding=original_binding,omitted_private_restore=omitted,role='Qualification observer with actual original heat owner and a single late root fault; no default release change')
 q=dict(status='BEFORE_ACTUAL_SAME_WORKER_INTERNAL_ROLLBACK_CONTROL',actual_source=actor,opt=opt,mode=mode,build=meta,retained=pin,teacher=dict(logical=logical,bytes=len(teacher),sha256=H(teacher)),original_binding=original_binding,control_binding=binding,original_day1_replayed=False,old_full_period_replayed=False,excluded_pair_actual_selections=0,whole_SWAP_energy_qualified=False,all_legacy_private_heap_qualified=False,root_task_active=True)
 def save():(root/'INTERNAL_APPLICATION121.json').write_text(json.dumps(q,indent=2)+'\n')
 environment={'SWAP5_ENERGY08':'1','SWAP5_ENERGY24':'1','SWAP5_ENERGY26':'1','SWAP5_ENERGY17':'0','SWAP5_ENERGY16':'0','SWAP5_ENERGY08_CONFIG':str(forcing.resolve()),'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'};saved={k:os.environ.get(k) for k in environment};os.environ.update(environment);save()
 try:
  output=root/'application';output.mkdir()
  with contextlib.ExitStack() as stack:
   runner=host.DailyHost(stack,exe,host.executable(bundle,'day_kernel'),case,output,[host.ColumnStart('original',1,origin,receipt)],runtime=True,checkpoint_enabled=True,binding=binding,model=project.model,project=project)
   worker=runner.columns[0].worker;pid=worker.pid;q.update(worker_pid=pid,kernel_pid=runner.host.pid,real_worker_children=1);save()
   try:row=runner.step(1,checkpoint=True)
   except Exception:
    q['step_exception']=traceback.format_exc();save()
    if not omitted:raise
    witness=runner.columns[0].directory/'INTERNAL_RETRY121.txt';assert witness.exists() and 'OMITTED_PRIVATE_RESTORE121_DETECTED' in witness.read_text()
    assert not (output/'accepted-column-1-day-2.zip').exists()
    q.update(status='ACTUAL_OMITTED_PRIVATE_RESTORE_DISCRIMINATED_BEFORE_DIRECT_RETRY_NO_ACCEPTED_NATIVE',accepted_suffix_days=0,original_legacy_worker_replaced=False)
   else:
    assert not omitted and row['committed'] and row['day']==2 and runner.columns[0].worker.pid==pid
    checkpoint=runner.columns[0].last_checkpoint;members={}
    with zipfile.ZipFile(checkpoint) as a,zipfile.ZipFile(teacher_path) as b:
     for name in ['result.end','macro.bin']:
      x=a.read(name);y=b.read(name);assert x==y,(name,H(x),H(y));members[name]=dict(bytes=len(x),sha256=H(x),byte_equal_retained_original=True)
    q.update(status='ACTUAL_SAME_WORKER_B1_INTERNAL_ROLLBACK_DIRECT_RETRY_AND_FULL_NATIVE_EQUAL_RETAINED_ORIGINAL',receipt=row,accepted_suffix_days=1,accepted_checkpoint=str(checkpoint),accepted_native_members=members,original_legacy_worker_replaced=False,worker_pid_unchanged=True)
   directory=runner.columns[0].directory;lines=(directory/'INTERNAL_RETRY121.txt').read_text().splitlines();fields=lines[0].split();assert fields[0:2]==['REFUSAL121','2006'] and len(fields)==12
   assert float(fields[4])!=0 and float(fields[5])==2*float(fields[4]);assert fields[7:10]==['T','T','T']
   images={}
   for kind in ['B1','THERMAL','WATER','CANOPY']:
    a=(directory/(kind+'_BEFORE.bin')).read_bytes();b=(directory/(kind+'_REFUSED.bin')).read_bytes();equal=a==b;assert equal==(not omitted or kind!='B1');images[kind]=dict(before_bytes=len(a),after_bytes=len(b),before_sha256=H(a),after_sha256=H(b),byte_equal=equal)
   if not omitted:assert fields[6]=='T' and lines[1].split()[:2]==['DIRECT_RETRY121','0']
   else:assert fields[6]=='F'
   q['actual_owned_images']=images;q['witness']=lines;save()
   # An expected failed negative worker has no successful DAILY_CLOSE path.
   # ExitStack reaps it; calling the accepted-host close protocol would fail.
   if not omitted:runner.close()
 except Exception:
  q['status']='INTERNAL_ROLLBACK_APPLICATION_QUALIFICATION_FAILED';q['exception']=traceback.format_exc();save();raise
 finally:
  for k,v in saved.items():
   if v is None:os.environ.pop(k,None)
   else:os.environ[k]=v
 print(json.dumps({k:q[k] for k in ['status','opt','mode','real_worker_children','accepted_suffix_days','original_legacy_worker_replaced']}));return q

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--omitted',action='store_true');a=p.parse_args();run(a.work,a.raw,a.opt,a.omitted)
