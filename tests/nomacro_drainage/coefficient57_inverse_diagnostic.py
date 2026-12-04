"""Observe an unchanged exhausted inverse at the exact failed next day.

Only a WRITE before the retained fatal stop is added to a separately identified
diagnostic donor. No production source, original BUILD, checkpoint or threshold
changes. Direct native diagnostic, not a public accepted-state transaction.
"""
from pathlib import Path
import argparse,hashlib,json,shutil,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from explicit_bottom9_runtime import m
from coefficient57_policies import policies
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for key in ('inputs','original-build','reference-work','failed-profile','build','output'):p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--checkpoint-day',type=int,default=110);p.add_argument('--failed-day',type=int,default=111);p.add_argument('--soil-table-policy')
 a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert a.build.is_dir() and not list(a.build.iterdir());a.output.mkdir()
 soil,water=policies(a.inputs);project=m.e.load(a.inputs,original_output=True,soil_table_policy=a.soil_table_policy or soil,water_polish_policy=water)
 meta,case=m.validate_bundle(a.original_build,a.reference_work,project);original_build=(a.original_build/'BUILD.json').read_bytes()
 prior=json.loads((a.failed_profile/'RESULT.json').read_bytes());assert prior['status'] in ('FAILED_TARGETED_PROCESS57_GROWTH_NOT_QUALIFIED','FAILED_BOUNDED_EXTERNAL_PROCESS57_MODEL_FEEDBACK_NOT_QUALIFIED')
 rows=m.rows(a.failed_profile/'trajectory');assert rows[-1]['day']==a.failed_day-1 and a.checkpoint_day<a.failed_day
 source=a.failed_profile/'trajectory'/f'accepted-column-1-day-{a.checkpoint_day}.zip';checkpoint=source.read_bytes()
 original=(a.original_build/'solute.f90').read_bytes();text=original.decode('cp1252')
 old="                        if(coefficient56_iterations>256)error stop 'Coefficient56 CDE stock inverse exhausted'"
 new="""                        if(coefficient56_iterations>256)then
                           write(*,'(a,1x,i0,10(1x,es26.18e3))')'PROCESS57_EXHAUSTED_CDE_VALUES',i,theta(i),cmsy(i),bdenskf(i),bdenskfcref(i),cref,frexp,cml(i),old,dz(i), &
                           abs(theta(i)*cml(i)+bdenskfcref(i)*(cml(i)/cref)**frexp-cmsy(i))*dz(i)
                           error stop 'Coefficient56 CDE stock inverse exhausted'
                        end if"""
 assert text.count(old)==1 and new not in text;text=text.replace(old,new,1);assert text.replace(new,old)==original.decode('cp1252')
 (a.build/'solute.f90').write_bytes(text.encode('cp1252'));compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())==meta['identity']['compiler_sha256']
 q=dict(status='RUNNING_READONLY_ABORT_DIAGNOSTIC_NOT_QUALIFIED',actual_controller=head,actual_original_BUILD_sha256=H(original_build),actual_original_checkpoint_sha256=H(checkpoint),actual_original_solute_sha256=H(original),actual_diagnostic_solute_sha256=H((a.build/'solute.f90').read_bytes()),only_ABORT_WRITE_added=True,numeric_or_physical_equation_changed=False,original_checkpoint_or_BUILD_rebound=False,original_accepted_days_reexecuted=a.failed_day-a.checkpoint_day-1,repeated_original_failed_next_day=a.failed_day,public_transaction_claimed=False,commands=[],actual_link_objects={},canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 def run(cmd,label,cwd,stdin=None):
  started=time.perf_counter();v=subprocess.run(list(map(str,cmd)),cwd=cwd,input=stdin,capture_output=True,timeout=120)
  (a.output/(label+'.stdout')).write_bytes(v.stdout);(a.output/(label+'.stderr')).write_bytes(v.stderr);q['commands'].append(dict(command=list(map(str,cmd)),role=label,returncode=v.returncode,seconds=time.perf_counter()-started,stdout_sha256=H(v.stdout),stderr_sha256=H(v.stderr)));save();return v
 try:
  objects=a.reference_work/'build/swap-obj';tt=a.reference_work/'build/ttutil-obj'
  flags=meta['identity']['donor_flags'];run([compiler,*flags,'-I',a.original_build,'-I',objects,'-I',tt,'-c','solute.f90'],'compile',a.build).check_returncode()
  originals=sorted(objects.glob('*.o'));original_names={p.name for p in originals};local={p.name:p for p in a.original_build.glob('*.o')}
  linked=[a.build/'solute.o' if p.name=='solute.o' else local.get(p.name,p) for p in originals]
  linked += [p for name,p in sorted(local.items()) if name not in original_names]
  for path in linked:q['actual_link_objects'][str(path)]=H(path.read_bytes())
  assert sum(path.name=='solute.o' for path in linked)==1
  for name,digest in meta['identity']['donor_objects'].items():assert H((objects/name).read_bytes())==digest
  library=tt/'libttutil.a';assert H(library.read_bytes())==meta['identity']['ttutil_library']
  exe=a.build/'diagnostic-donor.exe';run([compiler,'-o',exe,*linked,library],'link',a.build).check_returncode();q['actual_diagnostic_executable_sha256']=H(exe.read_bytes());save()
  origin=a.output/'origin';receipt=m.h.verify_checkpoint(source,a.checkpoint_day,meta['binding'],origin);worker=a.output/'original';m.h.prepare_column(case,worker,m.h.ColumnStart('original',a.checkpoint_day,origin,receipt),True,True,project)
  stdin=''.join(str(day)+' -1\n' for day in range(a.checkpoint_day+1,a.failed_day+1))+'0 0\n'
  v=run([exe,'./swap.swp'],'failed'+str(a.failed_day),worker,stdin.encode())
  lines=[line for line in v.stdout.decode().splitlines() if line.startswith('PROCESS57_EXHAUSTED_CDE_VALUES ')];assert len(lines)==1 and v.returncode!=0 and b'Coefficient56 CDE stock inverse exhausted' in v.stderr and b'HYBRID_READY' in v.stdout and ('HYBRID_DAY_RETURN '+str(a.failed_day)+' ').encode() not in v.stdout
  fields=lines[0].split();q['actual_exhausted_node']=int(fields[1]);q['actual_exhausted_values']=dict(zip(['theta','cmsy','bdenskf','bdenskfcref','cref','frexp','cml','old_cml','dz','cell_mass_residual_mg_cm2'],map(float,fields[2:])))
  assert source.read_bytes()==checkpoint and (a.original_build/'BUILD.json').read_bytes()==original_build and (a.original_build/'solute.f90').read_bytes()==original
  q['status']='EXACT_ORIGINAL_FAILED_DAY_ABORT_VALUES_OBSERVED_WITHOUT_NUMERICAL_CHANGE_NOT_QUALIFIED'
 except Exception as error:q.update(status='FAILED_ABORT_DIAGNOSTIC_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(json.dumps(dict(status=q['status'],node=q.get('actual_exhausted_node'),values=q.get('actual_exhausted_values'))),flush=True)


if __name__=='__main__':main()
