"""Continue only uncompleted Ubuntu gates from exact retained original products."""
import io,json,os,pathlib,shutil,stat,subprocess,sys,traceback,zipfile
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R));sys.path.insert(0,str(R/'app/hybrid_water'))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science102.native_scope import scope
from tests.nomacro_science102.build_public import build
from tests.nomacro_science102.build_probe import build as build_probe
from tests.nomacro_science102.application import qualification,physical,native
from tests.nomacro_science102.run_probe import run as run_probe
from tests.nomacro_science102.read_controls import controls
from app.soil_energy08.protocol import frames

def main(output,export):
 assert not output.exists() and not export.exists();export.mkdir(parents=True)
 r=dict(status='BEFORE_CORRECTED_UBUNTU102_SOURCE_PREFLIGHT',actual_execution_source=git('rev-parse','HEAD').decode().strip(),contexts={},new_compile_only_calls=None,new_actual_model_child_processes=0,original_failures_preserved=True,Windows_reexecuted=False,Ubuntu_O0_application_reexecuted=False,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 def save():(export/'CORRECTED_NATIVE102.json').write_text(json.dumps(r,indent=2)+'\n')
 save()
 try:
  actor,s,proof=scope();r['source_preflight']=proof;pin=s['first_native'];a=RetainedArchive(pin);mf=a.manifest
  assert mf['original_Ubuntu_job_FAILED'] and mf['original_Windows_both_contexts_PASS'] and mf['actual_source']=='be0cc748adf1e4e3e7f5fb61307c7f2afa8c0010'
  raw=a.read('original-http/16668877480.zip');assert H(raw)=='8e523683c1a03b6b38fb7219debb1459154c370547ff73dd400e5dacf3c8eb9e';z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
  old=json.loads(z.read('NATIVE102.json'));assert old['exception']=='PermissionError' and old['actual_source']==mf['actual_source']
  for k in ['RUNNER_OS','RUNNER_ARCH','ImageOS','ImageVersion']:assert os.environ.get(k)==old['actual_host'][k],('Original/current native image mismatch before product reuse',k)
  assert os.name=='posix' and os.environ.get('RUNNER_OS')=='Linux' and sys.version==old['python']
  fc=pathlib.Path(shutil.which('gfortran')).resolve();assert H(fc.read_bytes())==old['compiler_sha256'];assert all(H(pathlib.Path(p).read_bytes())==sha for p,sha in old['current_native_runtime_sha256'].items())
  meta=json.loads(z.read('O0/build/energy/BUILD.json'));command=meta['commands'][-1];expected=pathlib.Path(command[command.index('-o')+1]).parents[3];assert output==expected,'Do not silently rebind absolute generated build/input paths'
  index=json.loads(a.read('original-http/16668877480-MEMBERS.json'));output.mkdir();locators={}
  for info in z.infolist():
   if info.is_dir():continue
   name=pathlib.PurePosixPath(info.filename);assert not name.is_absolute() and '..' not in name.parts and ':' not in str(name)
   mode=info.external_attr>>16;assert stat.S_ISREG(mode),('Unsupported original artifact member type',str(name))
   body=z.read(info);row=index[str(name)];assert len(body)==row['bytes'] and H(body)==row['sha256'];p=output.joinpath(*name.parts);assert p.resolve().is_relative_to(output.resolve());p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body);p.chmod(stat.S_IMODE(mode)&0o777)
   assert H(p.read_bytes())==row['sha256'];locators[str(name)]=dict(pin=pin,archive_logical='original-http/16668877480.zip',nested_member=str(name),**row,original_ZIP_regular_mode=oct(stat.S_IMODE(mode)&0o777))
  (export/'REUSED_ORIGINAL_MEMBER_LOCATORS.json').write_text(json.dumps(locators,indent=2)+'\n')
  provider=output/'provider-build/provider'
  import user_prepare
  verified=user_prepare.validate(provider)
  r['verified_original_provider_reuse']=dict(actual_compile_source=old['actual_source'],current_host_image_exact=True,current_compiler_and_runtime_hashes_exact=True,all_original_provider_files_validated=len(verified['provider_files']),cross_job_product_reuse=True,unverified_ABI_reuse=False,fresh_provider_compiles=0,original_native_runtime=old['current_native_runtime_sha256'])
  case=output/'inputs/heat-reversal';forcing=output/'inputs/forcing.dat';standard=output/'O0/application';original_app=json.loads((standard/'RESULT102.json').read_bytes());assert original_app['status']=='PUBLIC102_APPLICATION_ENERGY_NATIVE_AND_OUTER_TRANSACTION_PASS_INTERNAL_CALLBACK_PENDING'
  failed=json.loads((output/'O0/probe/PROBE_RESULT102.json').read_bytes());assert failed['exception']=='PermissionError' and all('pid' not in x for x in failed['children'])
  bundle=output/'O0/probe-build/bundle';source=output/'O0/build/energy/day_kernel';target=bundle/'day_kernel';before=H(target.read_bytes());source_mode=stat.S_IMODE(source.stat().st_mode);target_mode=stat.S_IMODE(target.stat().st_mode);assert before==H(source.read_bytes()) and source_mode==0o755 and target_mode==0o644
  shutil.copy2(source,target);assert H(target.read_bytes())==before and stat.S_IMODE(target.stat().st_mode)==source_mode
  r['packaging_correction']=dict(method='copy2 from original verified standard kernel; preserve original executable mode',original_probe_kernel_mode=oct(target_mode),original_standard_kernel_mode=oct(source_mode),corrected_probe_kernel_mode=oct(stat.S_IMODE(target.stat().st_mode)),body_sha256_before_and_after=before,Fortran_recompiles=0,old_failure_report_unchanged=True)
  # Export the one repaired product; every other reused body has an exact locator.
  (export/'CORRECTED_O0_DAY_KERNEL').write_bytes(target.read_bytes())
  probe=export/'O0-probe';probe.mkdir();p=run_probe(bundle,case,forcing,probe,standard);negative=export/'O0-independent-controls';negative.mkdir();c=controls(standard/'full/original/energy08-trace.txt',case,negative)
  r['contexts']['O0']=dict(status='CORRECTED_UBUNTU102_REAL_CALLBACK_WITH_UNCHANGED_ORIGINAL_APPLICATION_PASS',application=original_app,application_original_source=old['actual_source'],application_reexecuted=False,probe=p,independent_controls=c,fresh_original_origin=physical(standard/'HOT_COLD_FIXED_ORIGINAL_TRACE.txt',case));r['new_actual_model_child_processes']+=p['actual_model_child_processes'];save()
  root=export/'O2';root.mkdir();built=root/'build';built.mkdir();build('parent',built,'O2',provider,case);build('energy',built,'O2',provider,case);app=root/'application';app.mkdir();q=qualification(built/'energy',case,forcing,app);pb=root/'probe-build';pb.mkdir();build_probe(built/'energy',pb,'O2');po=root/'probe';po.mkdir();pp=run_probe(pb/'bundle',case,forcing,po,app);co=root/'independent-controls';co.mkdir();cc=controls(app/'full/original/energy08-trace.txt',case,co)
  r['contexts']['O2']=dict(status='CURRENT_UBUNTU102_PUBLIC_APPLICATION_CALLBACK_AND_CONTROLS_PASS',application=q,probe=pp,independent_controls=cc,fresh_original_origin=physical(app/'HOT_COLD_FIXED_ORIGINAL_TRACE.txt',case));r['new_actual_model_child_processes']+=q['actual_model_child_processes']+pp['actual_model_child_processes']
  n0=native(standard/'full/accepted-column-1-day-2.zip');n2=native(app/'full/accepted-column-1-day-2.zip');f0=list(frames(standard/'full/original/energy08-trace.txt'));f2=list(frames(app/'full/original/energy08-trace.txt'));assert len(f0)==len(f2)
  r['cross_opt_native']={k:dict(bytes=len(v),exact=v==n2[k],O0_sha256=H(v),O2_sha256=H(n2[k])) for k,v in n0.items()};r['cross_opt_accepted_frame_pairs']=len(f0);r['cross_opt_exact_frame_pairs']=sum(x==y for x,y in zip(f0,f2));r['cross_opt_unequal_frame_pairs']=sum(x!=y for x,y in zip(f0,f2))
  for n,row in locators.items():assert H((output/n).read_bytes())==row['sha256'],'Reused original body changed'
  assert H(fc.read_bytes())==old['compiler_sha256'] and all(H(pathlib.Path(p).read_bytes())==sha for p,sha in old['current_native_runtime_sha256'].items()) and scope()[0]==actor
  records=[json.loads((built/('BUILD_'+phase+'_EXECUTION102.json')).read_bytes()) for phase in ['PARENT','ENERGY']]+[json.loads((pb/'BUILD_PROBE102.json').read_bytes())]
  r.update(status='CORRECTED_UBUNTU102_REMAINING_GATES_PASS_UNCHANGED_WINDOWS_AND_UBUNTU_O0_APPLICATION_REUSED',new_compile_only_calls=sum(x['actual_compiles'] for x in records),new_link_calls=sum(x['actual_links'] for x in records),new_archive_calls=sum(x.get('actual_archives',0) for x in records),compiler_counter_meaning='Compile-only -c process calls; compile-and-link translation units remain explicit in original raw argv, not conflated with these counters',original_failed_run_not_promoted=True);save();print(r['status'])
 except BaseException as e:r.update(status='CORRECTED_UBUNTU102_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,message=str(e));(export/'ORIGINAL_EXCEPTION.txt').write_text(traceback.format_exc());save();raise
