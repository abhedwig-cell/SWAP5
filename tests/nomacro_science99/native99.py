"""Fresh original63/TTUTIL/E08: complete original period and original native cold continuation."""
import argparse,io,json,os,platform,re,shutil,subprocess,sys,time,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tools.vq import b0_source_runner as b0
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science97.prefix97 import strict_source
from tests.nomacro_science99.read_full99 import read
from tests.nomacro_science99.native_scope99 import scope
def main(output,opt,preflight=False):
 actor,selection=scope()
 original=RetainedArchive(selection['original95_custody']);source={Path(n).name:original.read(n) for n in original.manifest['files'] if n.startswith('source-cache/source/')};assert len(source)==63 and set(source)==set(b0.SWAP_ORDER)
 manifest=''.join(f'{H(v)}  {len(v):8d}  SWAP/{k}\n' for k,v in sorted(source.items())).encode();assert H(manifest)=='5bab54598c3519c1b1f2f313431ba0947f39c9673eb1fbc7eec719477f9f2d0e'
 if preflight:print(json.dumps(dict(status='NATIVE99_FRESH_ORIGINAL_FULL_SOURCE_INVENTORY_PREFLIGHT_PASS',actual_source=actor,compiler_executions=0,model_executions=0)));return
 assert not output.exists();output.mkdir(parents=True);model=output/'model';model.mkdir()
 tt_names=[n for n in original.manifest['files'] if n.startswith('source-cache/input/') and n.endswith('/TTUTIL.ZIP')];assert len(tt_names)==1;tt=original.read(tt_names[0]);pros=json.loads(git('show','HEAD:tests/nomacro_science95/PROSPECTIVE_ORIGINAL_WATER_HEAT95_V1.json'));assert H(tt)==pros['TTUTIL_zip_sha256']
 selected_head=b0.select_dec_branches(source['headcalc.f90'].decode('cp1252')).encode('cp1252');generated=strict_source(selected_head);assert H(generated)==selection['generated_strict_headcalc_sha256'];changed=dict(source);changed['headcalc.f90']=generated;root=model/'source-input';folder=root/'tools/SWAP/source';folder.mkdir(parents=True);buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
  for name,body in sorted(changed.items()):z.writestr('SWAP/'+name,body)
 (folder/'SWAP.ZIP').write_bytes(buf.getvalue());(folder/'TTUTIL.ZIP').write_bytes(tt)
 fc=Path(shutil.which('gfortran')).resolve();context='native-'+('windows' if os.name=='nt' else 'ubuntu')+'-'+opt;runtime={};queries=[]
 if os.name=='nt':
  runtime={p.name:dict(path=str(p),sha256=H(p.read_bytes())) for p in fc.parent.glob('*.dll')};assert 'libgfortran-5.dll' in runtime
 else:
  for name in ['libgfortran.so.5','libquadmath.so.0','libgcc_s.so.1']:
   cmd=[str(fc),'-print-file-name='+name];q=subprocess.run(cmd,capture_output=True,check=True,timeout=30);p=Path(q.stdout.decode().strip()).resolve();assert p.is_file();runtime[name]=dict(path=str(p),sha256=H(p.read_bytes()));queries.append(dict(argv=cmd,stdout=q.stdout.decode(),returncode=q.returncode))
 events=[];r=dict(status='BEFORE99_FRESH_NATIVE_SOURCE_BUILD',actual_source=actor,input_context=context,native_system=platform.system(),native_python=sys.version,actual_host={k:os.environ.get(k) for k in ['RUNNER_OS','RUNNER_ARCH','ImageOS','ImageVersion','GITHUB_RUN_ID','GITHUB_SHA']},compiler=str(fc),compiler_sha256=H(fc.read_bytes()),compiler_version=subprocess.check_output([str(fc),'--version'],text=True),current_runtime=runtime,additional_compiler_identity_queries=queries,original63_manifest_sha256=H(manifest),literal_original_source_sha256={k:H(v) for k,v in source.items()},only_original_headcalc_source_changed_before_DEC_selection=True,generated_strict_headcalc_sha256=H(generated),TTUTIL_sha256=H(tt),source_helper_sha256=H(git('show','HEAD:tools/vq/b0_source_runner.py')),all_compiler_products_fresh_current_host=True,historical_compiler_product_ABI_reuse=False,reused_objects={},optimization=opt,actual_compiles=0,actual_links=0,actual_archive_calls=0,actual_model_processes=0,events=events,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def persist():(model/'BUILD_EXECUTION99.json').write_text(json.dumps(r,indent=2)+'\n')
 def command(cmd,cwd,timeout=60):
  start=time.monotonic();q=subprocess.run(list(map(str,cmd)),cwd=cwd,capture_output=True,timeout=timeout);label='command'+str(len(events));(model/(label+'.stdout')).write_bytes(q.stdout);(model/(label+'.stderr')).write_bytes(q.stderr);events.append(dict(argv=list(map(str,cmd)),cwd=str(cwd),returncode=q.returncode,seconds=time.monotonic()-start,stdout=label+'.stdout',stderr=label+'.stderr'));r['actual_compiles']+=int('-c' in cmd);r['actual_links']+=int('-o' in cmd and '-c' not in cmd);r['actual_archive_calls']+=int(Path(cmd[0]).stem=='ar');persist();return q
 persist();old_run=b0.run
 def original_command(cmd,cwd):
  q=command(cmd,cwd);q.stdout=q.stdout.decode(errors='replace');q.stderr=q.stderr.decode(errors='replace');return q
 b0.run=original_command
 try:plain,_=b0.build_gfortran(root,model/'original-build',extra_flags=('-'+opt,'-ffp-contract=off','-fcheck=all'))
 finally:b0.run=old_run
 if not plain.exists():plain=Path(str(plain)+'.exe')
 assert plain.is_file() and r['actual_compiles']==216 and r['actual_links']==r['actual_archive_calls']==1
 swap=model/'original-build/swap-obj';ttobj=model/'original-build/ttutil-obj';selected=model/'original-build/swap-selected';actual_selected={p.name:H(p.read_bytes()) for p in selected.iterdir()};assert set(actual_selected)==set(source)
 for name in source:
  expected=b0.select_dec_branches(changed[name].decode('cp1252')).replace('\r\n','\n');assert (selected/name).read_text(encoding='cp1252')==expected
 r.update(actual_selected_source_sha256=actual_selected,plain_linked_executable_not_executed=True,plain_linked_executable_sha256=H(plain.read_bytes()),original_temperature_object_sha256=H((swap/'temperature.o').read_bytes()))
 energy=model/'E08-source';energy.mkdir();physical=['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90'];flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];energy_objects=[]
 for path in physical:
  body=git('show','HEAD:'+path);assert body==git('show','20ceb67b57c3a37603d55e86490bfce40c3b9fd2:'+path);p=energy/Path(path).name;p.write_bytes(body);obj=energy/Path(path).with_suffix('.o').name;assert command([str(fc),*flags,'-c',str(p),'-o',str(obj)],energy).returncode==0;energy_objects.append(obj)
 callback=model/'original_warm_callback99.f90';callback.write_bytes(git('show','HEAD:tests/nomacro_science99/original_warm_callback99.f90'));obj=model/'original_warm_callback99.o';assert command([str(fc),*flags,'-I',str(swap),'-I',str(ttobj),'-I',str(energy),'-c',str(callback),'-o',str(obj)],model).returncode==0
 exe=model/'original99-corrected-full.exe';assert command([str(fc),'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',str(exe),*[str(p) for p in sorted(swap.glob('*.o'))],str(obj),*[str(p) for p in energy_objects],str(ttobj/'libttutil.a')],model).returncode==0
 assert r['actual_compiles']==220 and r['actual_links']==2 and r['actual_archive_calls']==1
 c=json.loads(git('show','HEAD:tests/nomacro_science99/PROSPECTIVE_FULL_WARM99_V1.json'));out=model
 results=model/'results';results.mkdir();inputs=[n for n in original.manifest['files'] if n.startswith('prepared/cases-v5/case1/')];assert len(inputs)==10
 sys.path.insert(0,str(R/'app/hybrid_water'));from experimental_project import switches
 cases=[]
 def replace_setting(text,key,value):
  pattern=r'(?im)^(\s*'+re.escape(key)+r'\s*=\s*)[^!\r\n]+'
  text,count=re.subn(pattern,lambda m:m.group(1)+value+' ',text);assert count==1,(key,count);return text
 for label in ['full-two-day','hot-day1','cold-day2']:
  target=results/label;target.mkdir()
  for name in inputs:(target/Path(name).name).write_bytes(original.read(name))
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
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 r.update(status='ORIGINAL99_FULL_TWO_DAY_AND_NATIVE_SPLIT_CONTINUATION_NORMAL_COMPLETION_INDEPENDENT_ENERGY_READ_PENDING',new_callback_source_sha256=H(callback.read_bytes()),accepted_corrected_callbacks=sum(x['accepted_corrected_callbacks'] for x in cases),original_full_CLI_period_censored=False,completed_calendar_days=4,original_unchanged95_periods_reexecuted=0,compiled_objects={p.relative_to(model).as_posix():H(p.read_bytes()) for p in model.rglob('*.o')},module_sha256={p.relative_to(model).as_posix():H(p.read_bytes()) for p in model.rglob('*.mod')});persist()
 report=read(model,output/'PRODUCER_FULL_ENERGY_NATIVE_CONTINUATION99_V1.json',expected_producer=actor,expected_compiles=220,expected_links=2);assert report['count']==38 and scope()[0]==actor
 native=dict(status='NATIVE99_FRESH_ORIGINAL_COMPLETE_PERIOD_SENSIBLE_ENERGY_NATIVE_CONTINUATION_AND_SCOPED_REFUSAL_RETRY_PASS',actual_source=actor,input_context=context,actual_compiles=220,actual_links=2,actual_archive_calls=1,actual_model_processes=3,accepted_corrected_callbacks=report['accepted_corrected_callbacks'],actual_original_thermal_calls=report['accepted_corrected_callbacks'],actual_E08_trial_calls=sum(x['actual_E08_trial_calls'] for x in cases),actual_E08_positive_calls=sum(x['actual_E08_positive_calls'] for x in cases),actual_real_E08_water_refusals=3,physical_controls_refused=38,source_bindings_rederived=report['accepted_corrected_callbacks'],scoped_state_words=352,all_compiler_products_fresh_current_host=True,historical_compiler_product_ABI_reuse=False,reused_objects={},maximum_cell_energy_residual_J_cm2=max(x['maximum_cell_energy_residual_J_cm2'] for x in report['cases']),maximum_fixed_origin_energy_residual_J_cm2=report['maximum_combined_hot_cold_fixed_original_energy_residual_J_cm2'],maximum_cell_mass_residual_kg_m2=max(x['maximum_cell_mass_residual_kg_m2'] for x in report['cases']),maximum_fixed_origin_mass_residual_kg_m2=report['maximum_combined_hot_cold_fixed_original_mass_residual_kg_m2'],native_restart=report['native_restart'],uninterrupted_vs_native_cold_endpoint=report['uninterrupted_vs_native_cold_endpoint'],original_configured_CLI_periods_normally_completed=3,original_full_CLI_period_censored=False,completed_calendar_days=4,distinct_simulated_calendar_days=2,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'NATIVE99.json').write_text(json.dumps(native,indent=2)+'\n');print(json.dumps(native))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.opt,a.preflight_only)
