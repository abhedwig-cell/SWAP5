"""Reuse a qualified whole native executable only on an identical recorded runtime image."""
import io,json,os,platform,shutil,subprocess,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science100.common100 import contract,identity_guard,reuse_controls,program_bytes

def native_provider(output,opt):
 from tests.nomacro_science100.native_scope100 import scope
 actor,selection=scope();c=contract();pin=c['native99'];ar=RetainedArchive(pin);cust=json.loads(ar.read('audit/ORIGINAL_HTTP_CUSTODY99_V1.json'))
 host='windows' if os.name=='nt' else 'ubuntu';assert platform.system()==('Windows' if host=='windows' else 'Linux');context='native-'+host+'-'+opt
 rows=[(aid,r) for aid,r in cust['original_artifacts'].items() if r['actual_model_context']==context];assert len(rows)==1;aid,row=rows[0];logical='native-http/'+aid+'.zip';raw=ar.read(logical);assert 'sha256:'+H(raw)==row['original_artifact']['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
 for name,p in row['original_HTTP_members'].items():body=z.read(name);assert len(body)==p['bytes'] and H(body)==p['sha256']
 b=json.loads(z.read('model/BUILD_EXECUTION99.json'));source=pin['actual_native_source'];assert b['actual_source']==source and b['actual_compiles']==220 and b['actual_links']==2 and b['actual_model_processes']==3 and b['all_compiler_products_fresh_current_host'] and not b['historical_compiler_product_ABI_reuse']
 fc=Path(shutil.which('gfortran')).resolve();queries=[];cmd=[str(fc),'--version'];version=subprocess.check_output(cmd,text=True);queries.append(dict(argv=cmd,stdout=version));runtime={}
 if os.name=='nt':runtime={p.name:H(p.read_bytes()) for p in fc.parent.glob('*.dll')}
 else:
  for name in ['libgfortran.so.5','libquadmath.so.0','libgcc_s.so.1']:
   cmd=[str(fc),'-print-file-name='+name];text=subprocess.check_output(cmd,text=True);path=Path(text.strip()).resolve();assert path.is_file();runtime[name]=H(path.read_bytes());queries.append(dict(argv=cmd,stdout=text))
 current=dict(compiler=str(fc),compiler_sha256=H(fc.read_bytes()),compiler_version=version,runtime_sha256=runtime,actual_host={k:os.environ.get(k) for k in ['RUNNER_OS','RUNNER_ARCH','ImageOS','ImageVersion']})
 (output/'NATIVE_REUSE100_IDENTITY.json').write_text(json.dumps(dict(actual_execution_driver_source100=actor,context=context,expected_program_source99=source,qualified_original99_build=b,current_identity=current,compiler_identity_queries=queries,new_compiles=0,new_links=0,actual_model_processes=0),indent=2)+'\n')
 identity_guard(b,opt,current,source,native=True);controls=reuse_controls(b,opt,current,source,native=True)
 verified=0
 for name,sha in {**b['compiled_objects'],**b['module_sha256']}.items():assert H(z.read('model/'+name))==sha;verified+=1
 path='tests/nomacro_science99/original_warm_callback99.f90';assert git('show','HEAD:'+path)==git('show',source+':'+path)==z.read('model/original_warm_callback99.f90') and H(z.read('model/original_warm_callback99.f90'))==b['new_callback_source_sha256']
 for path in ['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90']:assert git('show','HEAD:'+path)==git('show','20ceb67b57c3a37603d55e86490bfce40c3b9fd2:'+path)
 proof=dict(status='QUALIFIED99_WHOLE_NATIVE_PROGRAM_SOURCE_COMPILER_RUNTIME_AND_IMAGE_VERIFIED',optimization=opt,input_context=context,actual_program_source99=source,qualified_original99_build=b,program_locator=dict(custody=pin,logical_member=logical,nested_zip_member='model/original99-corrected-full.exe'),executable_sha256=b['executable_sha256'],new_compiles=0,new_links=0,compiler_identity_queries=queries,current_identity=current,original_provider_object_and_module_bodies_actually_read=verified,original_native_HTTP_artifact_id=int(aid),original_native_HTTP_members_actually_read=len(row['original_HTTP_members']),reuse_negative_controls=controls,native_whole_executable_reuse=True,current_native_image_fields_exact=True,unverified_archival_ABI_reuse=False,compiler_products_or_physical_source_changed=False)
 body=z.read('model/original99-corrected-full.exe');assert H(body)==proof['executable_sha256'] and program_bytes(proof)==body
 folder=output/'qualified99-program';folder.mkdir();exe=folder/'original99-corrected-full.exe';exe.write_bytes(body)
 if os.name!='nt':exe.chmod(0o755)
 assert H(exe.read_bytes())==proof['executable_sha256'];return exe,proof
