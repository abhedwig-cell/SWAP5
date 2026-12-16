"""Materialize unchanged original99 native products only after exact source/compiler/runtime/image checks."""
import io,json,os,platform,shutil,subprocess,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science100.common100 import identity_guard,reuse_controls
from tests.nomacro_science101.native_scope101 import scope
def provider(out,opt,c):
 actor,s=scope();pin=c['native99'];ar=RetainedArchive(pin);cust=json.loads(ar.read('audit/ORIGINAL_HTTP_CUSTODY99_V1.json'));context='native-'+('windows' if os.name=='nt' else 'ubuntu')+'-'+opt;rows=[(aid,r) for aid,r in cust['original_artifacts'].items() if r['actual_model_context']==context];assert len(rows)==1;aid,row=rows[0];logical='native-http/'+aid+'.zip';raw=ar.read(logical);assert 'sha256:'+H(raw)==row['original_artifact']['digest'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
 for n,p in row['original_HTTP_members'].items():body=z.read(n);assert len(body)==p['bytes'] and H(body)==p['sha256']
 b=json.loads(z.read('model/BUILD_EXECUTION99.json'));source=pin['actual_native_source'];assert b['actual_source']==source and b['actual_compiles']==220 and b['actual_links']==2 and b['all_compiler_products_fresh_current_host'] and not b['historical_compiler_product_ABI_reuse']
 fc=Path(shutil.which('gfortran')).resolve();queries=[];cmd=[str(fc),'--version'];version=subprocess.check_output(cmd,text=True);queries.append(dict(argv=cmd,stdout=version));runtime={}
 if os.name=='nt':runtime={p.name:H(p.read_bytes()) for p in fc.parent.glob('*.dll')}
 else:
  for name in ['libgfortran.so.5','libquadmath.so.0','libgcc_s.so.1']:
   cmd=[str(fc),'-print-file-name='+name];text=subprocess.check_output(cmd,text=True);path=Path(text.strip()).resolve();assert path.is_file();runtime[name]=H(path.read_bytes());queries.append(dict(argv=cmd,stdout=text))
 current=dict(compiler=str(fc),compiler_sha256=H(fc.read_bytes()),compiler_version=version,runtime_sha256=runtime,actual_host={k:os.environ.get(k) for k in ['RUNNER_OS','RUNNER_ARCH','ImageOS','ImageVersion']})
 (out/'NATIVE_PRODUCT_REUSE101_IDENTITY.json').write_text(json.dumps(dict(actual_execution_source101=actor,expected_original_program_source99=source,qualified_original99_build=b,current_identity=current,compiler_identity_queries=queries,actual_model_processes=0),indent=2)+'\n');identity_guard(b,opt,current,source,native=True);ctrl=reuse_controls(b,opt,current,source,native=True)
 for path in c['unchanged_sources']:assert git('show','HEAD:'+path)==git('show','20ceb67b57c3a37603d55e86490bfce40c3b9fd2:'+path)
 providers=out/'providers';providers.mkdir();original=providers/'original99';retained={}
 def materialize(name,body,sha,target):
  assert H(body)==sha;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body);retained[target.relative_to(out).as_posix()]=dict(custody=pin,logical_member=logical,nested_zip_member='model/'+name,bytes=len(body),sha256=sha)
 for name,sha in {**b['compiled_objects'],**b['module_sha256']}.items():
  body=z.read('model/'+name);assert H(body)==sha
  if name.startswith('original-build/swap-obj/') or (name.startswith('original-build/ttutil-obj/') and name.endswith('.mod')):
   relative=name.removeprefix('original-build/');materialize(name,body,sha,original/'build'/relative)
  elif name.startswith('E08-source/'):materialize(name,body,sha,providers/'E08'/Path(name).name)
  else:assert name=='original_warm_callback99.o' or (name.startswith('original-build/ttutil-obj/') and name.endswith('.o'))
 name='original-build/ttutil-obj/libttutil.a';body=z.read('model/'+name);lib=original/'build/ttutil-obj/libttutil.a';materialize(name,body,H(body),lib)
 head=original/'build/swap-obj/headcalc.o';energy=[providers/'E08'/Path(path).with_suffix('.o').name for path in c['unchanged_sources']]
 identity=dict(status='EXACT_ORIGINAL_NATIVE_PRODUCTS_AND_CURRENT_COMPILER_RUNTIME_IMAGE_VERIFIED_BEFORE_NEW_CALLBACK',input_context=context,actual_program_source99=source,current_identity=current,original_HTTP_artifact_id=int(aid),original_HTTP_members_actually_read=len(row['original_HTTP_members']),compiler_identity_queries=queries,all_old_objects_and_modules_actually_read=True,unverified_archival_ABI_reuse=False,all_products_fresh_current_source_claimed=False,new_callback_compiles=1,new_links=1)
 return fc,current,ctrl,retained,original,head,energy,providers,identity
