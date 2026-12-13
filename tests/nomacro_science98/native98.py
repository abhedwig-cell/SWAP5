"""Fresh original63/TTUTIL and unchanged E08 native coupled prefix; no old ABI reuse."""
import argparse,io,json,os,platform,shutil,subprocess,sys,time,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tools.vq import b0_source_runner as b0
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science97.prefix97 import strict_source
from tests.nomacro_science98.read_callback98 import read
from tests.nomacro_science98.native_scope98 import scope
def main(output,opt,preflight=False):
 actor,selection=scope()
 if preflight:print(json.dumps(dict(status='NATIVE98_FRESH_ORIGINAL_COUPLING_PREFLIGHT_PASS',actual_source=actor,compiler_executions=0,model_executions=0)));return
 assert not output.exists();output.mkdir(parents=True);model=output/'model';model.mkdir();original=RetainedArchive(selection['original95_custody']);source={Path(n).name:original.read(n) for n in original.manifest['files'] if n.startswith('source-cache/source/')};assert len(source)==63 and set(source)==set(b0.SWAP_ORDER)
 manifest=''.join(f'{H(v)}  {len(v):8d}  SWAP/{k}\n' for k,v in sorted(source.items())).encode();assert H(manifest)=='5bab54598c3519c1b1f2f313431ba0947f39c9673eb1fbc7eec719477f9f2d0e'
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
 events=[];r=dict(status='BEFORE98_FRESH_NATIVE_SOURCE_BUILD',actual_source=actor,input_context=context,native_system=platform.system(),native_python=sys.version,actual_host={k:os.environ.get(k) for k in ['RUNNER_OS','RUNNER_ARCH','ImageOS','ImageVersion','GITHUB_RUN_ID','GITHUB_SHA']},compiler=str(fc),compiler_sha256=H(fc.read_bytes()),compiler_version=subprocess.check_output([str(fc),'--version'],text=True),current_runtime=runtime,additional_compiler_identity_queries=queries,original63_manifest_sha256=H(manifest),literal_original_source_sha256={k:H(v) for k,v in source.items()},only_original_headcalc_source_changed_before_DEC_selection=True,generated_strict_headcalc_sha256=H(generated),TTUTIL_sha256=H(tt),source_helper_sha256=H(git('show','HEAD:tools/vq/b0_source_runner.py')),all_compiler_products_fresh_current_host=True,historical_compiler_product_ABI_reuse=False,reused_objects={},optimization=opt,actual_compiles=0,actual_links=0,actual_archive_calls=0,actual_model_processes=0,events=events,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def persist():(model/'BUILD_EXECUTION98.json').write_text(json.dumps(r,indent=2)+'\n')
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
 callback=model/'original_warm_callback98.f90';callback.write_bytes(git('show','HEAD:tests/nomacro_science98/original_warm_callback98.f90'));obj=model/'original_warm_callback98.o';assert command([str(fc),*flags,'-I',str(swap),'-I',str(ttobj),'-I',str(energy),'-c',str(callback),'-o',str(obj)],model).returncode==0
 exe=model/'original98-corrected-prefix.exe';assert command([str(fc),'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',str(exe),*[str(p) for p in sorted(swap.glob('*.o'))],str(obj),*[str(p) for p in energy_objects],str(ttobj/'libttutil.a')],model).returncode==0
 assert r['actual_compiles']==220 and r['actual_links']==2 and r['actual_archive_calls']==1
 results=model/'results';results.mkdir();inputs=[n for n in original.manifest['files'] if n.startswith('prepared/cases-v5/case1/')];assert len(inputs)==10
 for name in inputs:(results/Path(name).name).write_bytes(original.read(name))
 r.update(status='BEFORE98_FRESH_NATIVE_BOUNDED_ORIGINAL_PROCESS',new_callback_source_sha256=H(callback.read_bytes()),executable_sha256=H(exe.read_bytes()),input_inventory={p.name:H(p.read_bytes()) for p in results.iterdir()},actual_model_processes=1);persist()
 q=command([str(exe),'./swap.swp'],results,timeout=20);assert q.returncode==98 and (results/'PREFIX98_END.txt').is_file(),('Native98 actual original refusal',q.returncode,q.stderr.decode(errors='replace')[-2000:]);marker=(results/'PREFIX98_END.txt').read_text().splitlines();assert marker[0]=='TEN_CORRECTED_CALLBACK_PREFIX_ONLY_FULL_CLI_CENSORED' and list(map(int,marker[1].split()))==[10,12,11,1]
 assert (results/'late98_BEFORE.bin').read_bytes()==(results/'late98_AFTER_BAD.bin').read_bytes()==(results/'late98_AFTER_RETRY.bin').read_bytes();assert (results/'late98_VALID_CANDIDATE.bin').read_bytes()==(results/'late98_RETRY_CANDIDATE.bin').read_bytes()==(results/'e08-result98-004.bin').read_bytes()
 r.update(status='BOUNDED98_ORIGINAL_CONSERVATIVE_CALLBACK_AND_LATE_REFUSAL_RETRY_EXECUTED_INDEPENDENT_BALANCE_READ_PENDING',accepted_corrected_callbacks=10,actual_original_thermal_calls=10,actual_E08_trial_calls=12,actual_E08_positive_calls=11,actual_real_E08_water_refusals=1,declared_public_thermal_and_observed_water_images_exact_after_refusal_and_retry=True,valid_candidate_and_direct_retry_all_result_bytes_exact=True,original_full_CLI_period_censored=True,new_calendar_days_completed=0,original_unchanged95_periods_reexecuted=0,result_files={p.name:dict(bytes=p.stat().st_size,sha256=H(p.read_bytes())) for p in results.iterdir()},compiled_objects={p.relative_to(model).as_posix():H(p.read_bytes()) for p in model.rglob('*.o')},module_sha256={p.relative_to(model).as_posix():H(p.read_bytes()) for p in model.rglob('*.mod')});persist()
 report=read(model,output/'PRODUCER_BALANCE_STATE_CONTROLS98_V1.json',expected_producer=actor,expected_compiles=220,expected_links=2);assert report['count']==12 and scope()[0]==actor
 native=dict(status='NATIVE98_FRESH_ORIGINAL_CONSERVATIVE_CALLBACK_FULL_PREFIX_ENERGY_AND_REAL_LATE_REFUSAL_RETRY_PASS',actual_source=actor,input_context=context,actual_compiles=220,actual_links=2,actual_archive_calls=1,actual_model_processes=1,accepted_corrected_callbacks=10,actual_original_thermal_calls=10,actual_E08_trial_calls=12,actual_E08_positive_calls=11,actual_real_E08_water_refusals=1,physical_controls_refused=12,source_bindings_rederived=10,scoped_state_words=352,all_compiler_products_fresh_current_host=True,historical_compiler_product_ABI_reuse=False,reused_objects={},maximum_cell_energy_residual_J_cm2=report['maximum_cell_energy_residual_J_cm2'],maximum_fixed_origin_energy_residual_J_cm2=report['maximum_fixed_origin_energy_residual_J_cm2'],maximum_cell_mass_residual_kg_m2=report['maximum_cell_mass_residual_kg_m2'],maximum_fixed_origin_mass_residual_kg_m2=report['maximum_fixed_origin_mass_residual_kg_m2'],original_full_CLI_period_censored=True,completed_calendar_days=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'NATIVE98.json').write_text(json.dumps(native,indent=2)+'\n');print(json.dumps(native))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.opt,a.preflight_only)
