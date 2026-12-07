"""Bounded real Richards observer and internal-refusal test on retained objects."""
from pathlib import Path
import argparse,contextlib,hashlib,io,json,os,shutil,subprocess,sys,zipfile,time
from head_observer import instrument
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host as host
import experimental_project as project_reader
H=lambda body:hashlib.sha256(body).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],default='O0');p.add_argument('--days',type=int,default=2);p.add_argument('--attempt',default='v1');a=p.parse_args();work=a.work.resolve();original=work/'hupsel-build';provider=work/'provider/build';observed=work/('observed-'+a.opt+'-'+a.attempt);observed.mkdir(exist_ok=False)
 meta=json.loads((original/'BUILD.json').read_text());compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())==meta['identity']['compiler_sha256'],'Different compiler: frozen modules must not be mixed'
 assert meta['identity']['host']==H((ROOT/'app/hybrid_water/daily_host.py').read_bytes())
 for name,pin in meta['identity']['donor_objects'].items():assert H((provider/'swap-obj'/name).read_bytes())==pin
 for name,pin in meta['identity']['donor_generated'].items():assert H((original/name).read_bytes())==pin
 raw=(original/'headcalc.f90').read_text(encoding='cp1252');source=instrument(raw);(observed/'headcalc.f90').write_text(source,encoding='cp1252',newline='\n')
 flags=['-'+a.opt,*meta['identity']['donor_flags'][1:]];commands=[]
 def execute(cmd):
  commands.append(list(map(str,cmd)));r=subprocess.run(commands[-1],cwd=observed,capture_output=True,timeout=45);(observed/('compile-'+str(len(commands))+'.stdout')).write_bytes(r.stdout);(observed/('compile-'+str(len(commands))+'.stderr')).write_bytes(r.stderr);assert r.returncode==0,r.stderr.decode(errors='replace')
 for path in [observed/'headcalc.f90',ROOT/'tests/nomacro_science07/inner_wrapper.f90']:
  execute([compiler,*flags,'-I',original,'-I',provider/'swap-obj','-I',provider/'ttutil-obj','-J',observed,'-c',path])
 objects=[original/v.name if (original/v.name).exists() else v for v in sorted((provider/'swap-obj').glob('*.o'))]
 objects=[observed/'headcalc.o' if v.name=='headcalc.o' else v for v in objects]
 extras=[v for v in original.glob('*.o') if not (provider/'swap-obj'/v.name).exists()]
 donor=observed/'science07-donor.exe';execute([compiler,'-Wl,--wrap=headcalc_','-o',donor,*objects,*extras,observed/'inner_wrapper.o',provider/'ttutil-obj/libttutil.a'])
 publisher=original/'restart_publish.dll';assert H(publisher.read_bytes())==meta['identity']['restart_publisher']['library_sha256'];shutil.copyfile(publisher,observed/publisher.name)
 case=ROOT/'reference/swap-4.3.1/projects/1.hupselbrook';project=project_reader.load(case,time_step_policy=meta['identity']['time_step_policy'],original_output=True)
 assert project_reader.switches((case/'swap.swp').read_text(encoding='cp1252')).get('SWTILL',0)==0
 identity=dict(actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),original_BUILD_sha256=H((original/'BUILD.json').read_bytes()),compiler_sha256=H(compiler.read_bytes()),flags=flags,observed_source_sha256=H((observed/'headcalc.f90').read_bytes()),wrapper_sha256=H((ROOT/'tests/nomacro_science07/inner_wrapper.f90').read_bytes()),donor_sha256=H(donor.read_bytes()),commands=commands,unmodified_original_objects_inherited=True,source_physical_operations_exact_after_removing_observer=True,physical_tolerances_changed=False,original_provider_optimization='O2',generated_head_observer_optimization=a.opt)
 (observed/'OBSERVATION_BUILD.json').write_text(json.dumps(identity,indent=2)+'\n',encoding='utf8')
 results={}
 for mode in ['control','forced']:
  os.environ['SWAP5_SCIENCE07_FORCE']='1' if mode=='forced' else '0';out=work/(a.opt+'-'+mode+'-'+a.attempt);out.mkdir(exist_ok=False);rows=[];start=time.monotonic()
  with contextlib.ExitStack() as stack:
   runner=host.DailyHost(stack,donor,original/'day_kernel.exe',case,out,[host.ColumnStart('original',0,None,None)],runtime=True,checkpoint_enabled=True,binding={**meta['binding'],'science07_observer':identity},model=project.model,project=project)
   for day in range(1,a.days+1):
    row=runner.step(1,checkpoint=True);rows.append(row);assert row['committed'];assert time.monotonic()-start<60
   runner.close()
  (out/'daily.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows),encoding='utf8')
  results[mode]=dict(accepted_days=len(rows),wall_seconds=time.monotonic()-start,richards_observation_sha256=H((out/'original/science07-richards.txt').read_bytes()))
  if mode=='forced':
   rollback=out/'original/science07-inner-rollback.txt';assert rollback.is_file(),'No genuine one-Newton refusal observed';results[mode]['actual_inner_rollback']=rollback.read_text()
 # Match the observer control to its original complete raw trajectory, never
 # silently call a changed observer a preservation PASS.
 archive_ref='a6484671c8bdfc35c4c4cc16b99b291141bd2f2c:integration/f-ci/nomacro-complete01/RELEASE06_WINDOWS_O0_THREE_FULL_APPLICATIONS_COMPLETE_NATIVE_COLD_OUTPUT_TRANSACTIONS_AND_ORIGINAL_OBSERVER_FAILURE_RAW_V3.zip'
 z=zipfile.ZipFile(io.BytesIO(subprocess.check_output(['git','cat-file','blob',archive_ref],cwd=ROOT)));baseline=[json.loads(line) for line in z.read('actual-roles/release06-clean-matrix-Windows-O0-v1/proof/hupsel-full/daily.jsonl').splitlines()][:a.days]
 actual=[json.loads(line) for line in (work/(a.opt+'-control-'+a.attempt+'/daily.jsonl')).read_text().splitlines()]
 physical=lambda rows:[{k:v for k,v in row.items() if k not in ('column','revision')} for row in rows]
 results['control']['original_physical_rows_exact']=physical(actual)==physical(baseline)
 assert results['control']['original_physical_rows_exact'],'Observer or link changes physical trajectory: qualification refused'
 q=dict(status='BOUNDED_REAL_RICHARDS_AND_INTERNAL_NEWTON_REFUSAL_EXECUTED',build=identity,results=results,full_energy_balance_complete=False,universal_inner_rollback_qualified=False,excluded_tillage_bottom9_model_and_negative_selections=0)
 (work/('EXECUTION-'+a.opt+'-'+a.attempt+'.json')).write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(json.dumps(q['results']))
if __name__=='__main__':main()
