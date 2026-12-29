"""Literal callback operations with explicitly current-host B1 provenance."""
import ast,json,pathlib,subprocess,shutil
from tests.nomacro_science107 import callback as original
from app.soil_energy24.render_original import transform
from app.soil_energy105 import private_source,backend

def prepare(provider,out):
 out.mkdir(exist_ok=False);fc=pathlib.Path(shutil.which('gfortran')).resolve();legacy=provider/'build/swap-obj';tt=provider/'build/ttutil-obj';prepared=json.loads((provider/'PREPARED.json').read_bytes());assert original.H(fc.read_bytes())==prepared['toolchain']['gfortran']['sha256']
 body,inverse=private_source.render();p=out/'private_b1_temperature.f90';p.write_bytes(body);cmd=[str(fc),*backend.LEGACY_FLAGS,'-I',str(legacy),'-I',str(tt),'-J',str(out),'-c',str(p),'-o',str(out/'private_b1_temperature.o')];q=subprocess.run(cmd,cwd=out,capture_output=True,timeout=60)
 (out/'compile.stdout').write_bytes(q.stdout);(out/'compile.stderr').write_bytes(q.stderr)
 receipt=dict(status='CURRENT_HOST_DERIVED105_B1_COMPILE_RETURNED',returncode=q.returncode,actual_source=original.subprocess.check_output(['git','rev-parse','HEAD'],cwd=original.R).decode().strip(),command=cmd,compiler_sha256=original.H(fc.read_bytes()),flags=backend.LEGACY_FLAGS,B1_inverse=inverse,original_provider_temperature_sha256=original.H((legacy/'temperature.o').read_bytes()),cross_host_ABI_reuse=False,original_archive_or_provider_modified=False,actual_compiles=1,actual_links=0,thermal_driver_processes=0,files={n:dict(bytes=(out/n).stat().st_size,sha256=original.H((out/n).read_bytes())) for n in ['private_b1_temperature.f90','private_b1_temperature.o','mod_soiltemperature.mod'] if (out/n).exists()})
 (out/'BUILD_PRIVATE107.json').write_text(json.dumps(receipt,indent=2)+'\n');assert q.returncode==0,q.stderr;return receipt

def method():
 text=pathlib.Path(original.__file__).read_text();node=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name=='run');source=('\n'.join(text.splitlines()[node.lineno-1:node.end_lineno])+'\n').encode()
 start=source.index(b' archive=RetainedArchive(PIN);reused={}')
 end=source.index(b' assert (b1/',start)
 replacement=b''' receipt=json.loads((b1/'BUILD_PRIVATE107.json').read_bytes());assert receipt['returncode']==0 and receipt['compiler_sha256']==H(fc.read_bytes()) and receipt['flags']==backend.LEGACY_FLAGS and not receipt['cross_host_ABI_reuse'] and not receipt['original_archive_or_provider_modified']
 assert receipt['original_provider_temperature_sha256']==H((legacy/'temperature.o').read_bytes())
 reused={}
 for name,pin in receipt['files'].items():
  raw=(b1/name).read_bytes();assert len(raw)==pin['bytes'] and H(raw)==pin['sha256'];reused[name]=dict(**pin,current_host_build_receipt_sha256=H((b1/'BUILD_PRIVATE107.json').read_bytes()),cross_host_ABI_reuse=False)
'''
 body,inverse=transform(source,[(source[start:end].decode(),replacement.decode(),1),('reused_exact_accepted105_B1=reused','current_host_derived105_B1=reused',1)],'Current-host original-provider-bound derived105 B1 provenance only; every actual callback compiler/link/driver/output operation literal')
 namespace=dict(original.__dict__);namespace['backend']=backend;exec(body,namespace);return namespace['run'],inverse

def run(provider,b1,out,opt):
 execute,inverse=method();result=execute(provider,b1,out,opt);(out/'CURRENT_HOST_CALLBACK_METHOD_INVERSE107.json').write_text(json.dumps(inverse,indent=2)+'\n');return result
