"""Reuse actual compiler-coherent seven-component bytes, otherwise compile seven."""
import io,json,pathlib,shutil,subprocess,sys,zipfile
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import RetainedArchive,H,blobs,git
from app.soil_energy24.original_project import COMPONENT_PATHS
LOCAL=dict(data='a30a638b49c09b4b0f4c42a3719aac2854bde57a',path='integration/nomacro-science107/RAW/SCIENCE107_LOCAL_FINITE_CANOPY_PRIVATE_CALLBACK_AND_PREFIX_BOOKS_V1.zip',sha256='46612703e6aa04bf58339084067ddfe8d67ba16f2e06418e5fa0b46362aa5b69')
NATIVE=dict(data='690e5b9c10a2b9052207613c50ca2f4ae9d5385e',path='integration/nomacro-science107/RAW/SCIENCE107_FOUR_NATIVE_PRIVATE_CANOPY_CALLBACK_AND_FRESH_SIX_CONTEXT_ENERGY_V1.zip',sha256='2aeffce9877172991ba628e876bb5997cddfba6dbea2fa72ffcc0c9ce288babb')

def prepare(out,opt):
 out.mkdir(exist_ok=False);fc=pathlib.Path(shutil.which('gfortran')).resolve();compiler=H(fc.read_bytes());flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[];objects={};origin=None;reader=None;prefix=None;producer=None
 local=RetainedArchive(LOCAL);q=json.loads(local.read('local-'+opt+'/callback/CALLBACK107.json'))
 if q['compiler_sha256']==compiler:
  reader=local.read;prefix='local-'+opt+'/callback/modern/';producer=q;origin=dict(custody=LOCAL,callback='local-'+opt+'/callback/CALLBACK107.json',actual_compiler_sha256=compiler,actual_original_callback_source=q['actual_source'])
 else:
  native=RetainedArchive(NATIVE)
  for host,pin in native.manifest['qualification']['native_original_HTTPs'].items():
   if pin['compiler_sha256']!=compiler:continue
   raw=native.read('original-http/'+str(pin['artifact'])+'.zip');assert H(raw)==pin['sha256'];z=zipfile.ZipFile(io.BytesIO(raw));q=json.loads(z.read(opt+'/CALLBACK107.json'));assert q['compiler_sha256']==compiler;reader=z.read;prefix=opt+'/modern/';producer=q;origin=dict(custody=NATIVE,HTTP_member='original-http/'+str(pin['artifact'])+'.zip',HTTP_sha256=H(raw),callback=opt+'/CALLBACK107.json',actual_compiler_sha256=compiler,actual_original_callback_source=q['actual_source']);break
 sources={p:H((R/p).read_bytes()) for p in COMPONENT_PATHS}
 if reader is not None:
  assert producer['optimization']==opt and producer['status']=='CURRENT_FINITE_CANOPY_CALLBACK107_LITERAL_PRIVATE_WITNESS_AND_INTERNAL_RESTORE_PASS';actual=blobs(producer['actual_source'],COMPONENT_PATHS)
  for p in COMPONENT_PATHS:
   old=actual[p].replace(b'\r\n',b'\n');assert (R/p).read_bytes().replace(b'\r\n',b'\n')==old and producer['current_source_hashes'][p] in [H(actual[p]),H(old),H(old.replace(b'\n',b'\r\n'))]
   matching=[e for e in producer['commands'] if e['kind']=='compile_calls' and any(a.replace('\\','/').endswith('/'+p) for a in e['argv'])];assert len(matching)==1 and matching[0]['returncode']==0 and matching[0]['argv'][1:5]==flags
   for suffix in ['.o','.mod']:
    n=pathlib.Path(p).stem+suffix;b=reader(prefix+n);(out/n).write_bytes(b);objects[n]=H(b)
 else:
  origin=dict(reason='Actual compiler hash has no accepted107 component ABI; seven source units newly compiled',actual_compiler_sha256=compiler,actual_compile_source=git('rev-parse','HEAD').decode().strip())
  for p in COMPONENT_PATHS:
   cmd=[str(fc),*flags,'-I',str(out),'-J',str(out),'-c',str(R/p),'-o',str(out/(pathlib.Path(p).stem+'.o'))];commands.append(cmd);q=subprocess.run(cmd,cwd=out,capture_output=True,timeout=60)
   (out/(pathlib.Path(p).stem+'.stdout')).write_bytes(q.stdout);(out/(pathlib.Path(p).stem+'.stderr')).write_bytes(q.stderr);assert q.returncode==0,q.stderr
   for suffix in ['.o','.mod']:n=pathlib.Path(p).stem+suffix;objects[n]=H((out/n).read_bytes())
 receipt=dict(objects=objects,sources=sources,compiler_sha256=compiler,optimization=opt,provenance=origin,production_compiles=len(commands),commands=commands,unchanged_physics_compiles=0 if reader is not None else len(commands),same_compiler_exact_object_and_source_binding_reused=reader is not None,foreign_compiler_ABI_reuse=False)
 result=dict(actual_source=git('rev-parse','HEAD').decode().strip(),compiler_sha256=compiler,optimization=opt,sources=sources,reused_component_receipt=receipt,compiler_executions=len(commands),model_executions=0)
 (out/'BUILD.json').write_text(json.dumps(result,indent=2)+'\n');return result
