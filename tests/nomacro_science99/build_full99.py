"""One changed full-period callback; full, hot-day1 and actual native-cold day2."""
import argparse,json,os,re,shutil,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
CONTRACT='tests/nomacro_science99/PROSPECTIVE_FULL_WARM99_V1.json'
def build(original,water,e08,out,opt):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');assert out.is_dir() and not any(out.iterdir());c=json.loads((R/CONTRACT).read_bytes());a97=RetainedArchive(c['strict_water97']);c97=json.loads(git('show','HEAD:tests/nomacro_science97/PROSPECTIVE_STRICT_WATER_PREFIX97_V1.json'));a95=RetainedArchive(c97['original95_custody'])
 p96=dict(data='8adc9566a6df72667dde970b5bbfa309e551d2ca',path='integration/nomacro-science96/RAW/SCIENCE96_LOCAL_ACTUAL_WATER_CONSERVATIVE_CORRECTION_V1.zip',sha256='677b5e3e0ad4fc6374a7451063f143156cfea7e06664d4d53081b9abab47b46c');a96=RetainedArchive(p96)
 b95=json.loads((original/'BUILD95.json').read_bytes());b97=json.loads((water/'BUILD_EXECUTION97.json').read_bytes());b96=json.loads((e08/'BUILD96.json').read_bytes());assert (original/'BUILD95.json').read_bytes()==a95.read('builds/local-'+opt+'/BUILD95.json') and (water/'BUILD_EXECUTION97.json').read_bytes()==a97.read('local-'+opt+'/BUILD_EXECUTION97.json') and (e08/'BUILD96.json').read_bytes()==a96.read('local-'+opt+'/BUILD96.json')
 assert b95['effective_optimization']==b97['optimization']==b96['optimization']==opt and b97['actual_source']==c['water_policy_source']
 fc=Path(shutil.which('gfortran')).resolve();version=subprocess.check_output([str(fc),'--version'],text=True);assert all(b['compiler_sha256']==H(fc.read_bytes()) and b['compiler_version']==version for b in [b95,b97,b96])
 verified={}
 for name,sha in {**b95['compiled_objects'],**b95['modules']}.items():
  body=(original/name).read_bytes();assert H(body)==sha and body==a95.read('builds/local-'+opt+'/'+name);verified['original95/'+name]=sha
 lib=original/'build/ttutil-obj/libttutil.a';assert lib.read_bytes()==a95.read('builds/local-'+opt+'/build/ttutil-obj/libttutil.a');verified['original95/build/ttutil-obj/libttutil.a']=H(lib.read_bytes())
 head=water/'headcalc97.o';assert head.read_bytes()==a97.read('local-'+opt+'/headcalc97.o') and (water/'headcalc97.f90').read_bytes()==a97.read('local-'+opt+'/headcalc97.f90');verified['strict97/headcalc97.o']=H(head.read_bytes())
 physical=['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90'];energy_objects=[]
 for path in physical:
  raw=git('show','HEAD:'+path);assert raw==git('show','20ceb67b57c3a37603d55e86490bfce40c3b9fd2:'+path) and H(raw)==b96['source_sha256'][path]
  name=Path(path).with_suffix('.o').name;p=e08/name;assert H(p.read_bytes())==b96['compiled_objects'][name] and p.read_bytes()==a96.read('local-'+opt+'/'+name);verified['e08/'+name]=H(p.read_bytes());energy_objects.append(p)
 for name,sha in b96['module_sha256'].items():assert H((e08/name).read_bytes())==sha and (e08/name).read_bytes()==a96.read('local-'+opt+'/'+name);verified['e08/'+name]=sha
 source=out/'original_warm_callback99.f90';source.write_bytes(git('show',actor+':tests/nomacro_science99/original_warm_callback99.f90'));runtime={p.name:H(p.read_bytes()) for p in fc.parent.glob('*.dll')};assert 'libgfortran-5.dll' in runtime
 events=[];r=dict(status='BEFORE99_ONE_NEW_CALLBACK_COMPILE',actual_source=actor,optimization=opt,compiler=str(fc),compiler_sha256=H(fc.read_bytes()),compiler_version=version,current_runtime_DLL_sha256=runtime,old_providers=dict(original95_source=b95['actual_source'],strict97_source=b97['actual_source'],E08_source=b96['actual_source']),retained_provider_products_actually_verified=verified,all_provider_products_exact_actual_Git_bytes=True,current_compiler_hash_and_version_exact_to_all_three_local_providers=True,all_three_E08_physical_sources_literal_to_qualified92=True,cross_host_archival_ABI_reuse=False,new_callback_source_sha256=H(source.read_bytes()),actual_compiles=0,actual_links=0,actual_model_processes=0,events=events,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def persist():(out/'BUILD_EXECUTION99.json').write_text(json.dumps(r,indent=2)+'\n')
 def command(cmd,cwd,timeout=60,env=None):
  start=time.monotonic();q=subprocess.run(list(map(str,cmd)),cwd=cwd,capture_output=True,timeout=timeout,env=env);label='command'+str(len(events));(out/(label+'.stdout')).write_bytes(q.stdout);(out/(label+'.stderr')).write_bytes(q.stderr);events.append(dict(argv=list(map(str,cmd)),cwd=str(cwd),returncode=q.returncode,seconds=time.monotonic()-start,stdout=label+'.stdout',stderr=label+'.stderr'));persist();return q
 persist();obj=out/'original_warm_callback99.o';flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];r['actual_compiles']=1
 q=command([fc,*flags,'-I',original/'build/swap-obj','-I',original/'build/ttutil-obj','-I',e08,'-c',source,'-o',obj],out)
 if q.returncode:r['status']='CALLBACK99_COMPILE_REFUSAL_PRESERVED_NO_MODEL';persist();raise AssertionError(q.stderr.decode(errors='replace')[-3000:])
 objects=[p for p in sorted((original/'build/swap-obj').glob('*.o')) if p.name!='headcalc.o'];assert len(objects)==62;r.update(actual_links=1,actual_linked_reused_original_swap_objects={p.name:H(p.read_bytes()) for p in objects},actual_linked_reused_strict_headcalc_sha256=H(head.read_bytes()),actual_linked_reused_E08_objects={p.name:H(p.read_bytes()) for p in energy_objects},unused_original_and96_program_observer_objects_not_linked=True)
 exe=out/'original99-corrected-full.exe';q=command([fc,'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',exe,*objects,head,obj,*energy_objects,lib],out)
 if q.returncode:r['status']='CALLBACK99_LINK_REFUSAL_PRESERVED_NO_MODEL';persist();raise AssertionError(q.stderr.decode(errors='replace')[-3000:])
 results=out/'results';results.mkdir();inputs=[n for n in a95.manifest['files'] if n.startswith('prepared/cases-v5/case1/')];assert len(inputs)==10
 sys.path.insert(0,str(R/'app/hybrid_water'));from experimental_project import switches
 cases=[]
 def replace_setting(text,key,value):
  pattern=r'(?im)^(\s*'+re.escape(key)+r'\s*=\s*)[^!\r\n]+'
  text,count=re.subn(pattern,lambda m:m.group(1)+value+' ',text);assert count==1,(key,count);return text
 for label in ['full-two-day','hot-day1','cold-day2']:
  target=results/label;target.mkdir()
  for name in inputs:(target/Path(name).name).write_bytes(a95.read(name))
  swp=target/'swap.swp';text=swp.read_text(encoding='cp1252')
  text=replace_setting(text,'SWEND','1');text=replace_setting(text,'SWENDTYPE','2')
  if label=='hot-day1':text=replace_setting(text,'TEND','2002-05-10')
  if label=='cold-day2':
   text=replace_setting(text,'TSTART','2002-05-11');text=replace_setting(text,'SWINCO','3')
   text=replace_setting(text,'INIFIL',"'restart.end'");assert not re.search(r'(?im)^\s*SWINITYPE\s*=',text)
   text+='\n SWINITYPE = 2\n'
   restart=results/'hot-day1/result.end';assert restart.is_file();(target/'restart.end').write_bytes(restart.read_bytes())
  swp.write_text(text,encoding='cp1252');selectors=switches(text)
  assert all(selectors[k]==v for k,v in dict(SWTILL=0,SWMACRO=0,SWBOTB=6,SWDRA=0,SWFROST=0,SWSNOW=0,SWSOLU=0,SWHEA=1,SWCALT=2).items())
  case=dict(label=label,input_inventory={p.name:H(p.read_bytes()) for p in target.iterdir()},status='BEFORE_ORIGINAL99_PROCESS',actual_process_index=r['actual_model_processes']+1)
  cases.append(case);r.update(status='BEFORE99_FULL_ORIGINAL_WARM_PERIOD_OR_NATIVE_CONTINUATION',executable_sha256=H(exe.read_bytes()),cases=cases,actual_model_processes=r['actual_model_processes']+1);persist()
  try:q=command([exe,'./swap.swp'],target,timeout=c['runtime_timeout_seconds_per_process'])
  except subprocess.TimeoutExpired:case['status']='ORIGINAL99_TIMEOUT_CENSORED_NOT_QUALIFIED';persist();raise
  case.update(returncode=q.returncode,swap_ok=(target/'swap.ok').is_file(),swap_error_bytes=(target/'swap.err').stat().st_size if (target/'swap.err').exists() else 0)
  if q.returncode!=100 or not case['swap_ok'] or case['swap_error_bytes']:
   case['status']='ORIGINAL99_FULL_PERIOD_OR_COLD_REFUSAL_PRESERVED_NOT_QUALIFIED';r['status']=case['status'];persist();raise AssertionError((label,q.returncode,q.stderr.decode(errors='replace')[-2000:]))
  marker=(target/'COUNTS99.txt').read_text().splitlines();assert marker[0]=='FULL_PERIOD_COUNTS_NOT_A_COMPLETION_CLAIM'
  count,trials,positive,negative=map(int,marker[1].split());assert 10<count<=512 and (trials,positive,negative)==(count+2,count+1,1)
  assert len(list(target.glob('e08-request99-*.bin')))==len(list(target.glob('e08-result99-*.bin')))==count
  assert (target/'late99_BEFORE.bin').read_bytes()==(target/'late99_AFTER_BAD.bin').read_bytes()==(target/'late99_AFTER_RETRY.bin').read_bytes()
  assert (target/'late99_VALID_CANDIDATE.bin').read_bytes()==(target/'late99_RETRY_CANDIDATE.bin').read_bytes()==(target/'e08-result99-004.bin').read_bytes()
  assert (target/'result.end').is_file()
  case.update(status='NORMAL_ORIGINAL_CLI_COMPLETION_INDEPENDENT_BALANCE_READ_PENDING',accepted_corrected_callbacks=count,actual_original_thermal_calls=count,actual_E08_trial_calls=trials,actual_E08_positive_calls=positive,actual_real_E08_water_refusals=negative,completed_calendar_days=2 if label=='full-two-day' else 1,original_full_CLI_period_censored=False,result_files={p.name:dict(bytes=p.stat().st_size,sha256=H(p.read_bytes())) for p in target.iterdir()});persist()
 for name,sha in verified.items():
  prefix,path=name.split('/',1);provider={'original95':original,'strict97':water,'e08':e08}[prefix];assert H((provider/path).read_bytes())==sha
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 r.update(status='ORIGINAL99_FULL_TWO_DAY_AND_NATIVE_SPLIT_CONTINUATION_NORMAL_COMPLETION_INDEPENDENT_ENERGY_READ_PENDING',all_reused_provider_bytes_unchanged_after_use=True,accepted_corrected_callbacks=sum(x['accepted_corrected_callbacks'] for x in cases),original_full_CLI_period_censored=False,completed_calendar_days=4,original_unchanged95_periods_reexecuted=0);persist()
 print(json.dumps({k:r[k] for k in ['status','actual_source','optimization','actual_compiles','actual_links','actual_model_processes','accepted_corrected_callbacks','completed_calendar_days']}))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for name in ['original','water','e08','output']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.original,a.water,a.e08,a.output,a.opt)
