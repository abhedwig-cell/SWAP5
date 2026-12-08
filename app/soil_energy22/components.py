"""Compiler-coherent E22 components: retain actual producer identities."""
import hashlib,io,json,subprocess,zipfile
from pathlib import Path
from app.soil_energy21.components import archive
from app.soil_energy22.render_leaf import render as leaf_source
from app.soil_energy22.render_coupled import render as coupled_source
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
PATHS=['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90','src/process/mod_bare_surface_energy15.f90','src/process/mod_dry_canopy_energy19.f90','src/process/mod_pmdirect_swetr0_process.f90','src/process/mod_soil_canopy_energy20.f90']
def retained(data,path):
 raw=subprocess.check_output(['git','cat-file','blob',data+':'+path],cwd=ROOT);z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;return z,H(raw)
def recover(output,opt,compiler_hash):
 z,prefix,old,provenance=archive(opt,compiler_hash);objects={};sources={}
 assert (ROOT/PATHS[4]).read_bytes().replace(b'\r\n',b'\n')==leaf_source()[0]
 assert (ROOT/PATHS[6]).read_bytes().replace(b'\r\n',b'\n')==coupled_source()[0]
 local=compiler_hash=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
 if local:
  coupled,pin=retained('a71c5b310f08c3e66dd62c5350146cb8ebf5086f','integration/nomacro-energy22/RAW/ENERGY22_COUPLED_CHECKPOINT01.zip');assert pin=='03f3d51796a114d60d13d3ef170d41799583133b0f5eb72eebeefe05a66d8204'
  cp='local/'+opt+'/coupled/';report=json.loads(coupled.read(cp+'RESULT.json'));assert report['actual_source']=='85e9215c112a30aea2ebf7242f290da3c96b4fdd' and report['compiler_sha256']==compiler_hash
  external=json.loads(coupled.read('EXTERNAL_REUSED_COMPILER_BYTES.json'))
 for path in PATHS:
  name=Path(path).stem;sources[path]=H((ROOT/path).read_bytes());changed=name in ('mod_dry_canopy_energy19','mod_soil_canopy_energy20')
  if not changed:
   original=subprocess.check_output(['git','cat-file','blob',old['actual_source']+':'+path],cwd=ROOT);assert original.replace(b'\r\n',b'\n')==(ROOT/path).read_bytes().replace(b'\r\n',b'\n')
  if changed and not local:continue
  for suffix in ('.o','.mod'):
   key=name+suffix
   if changed:
    member=cp+key
    if member in external:
     entry=external[member];r=entry['retained'];source,_=retained(r['data'],r['path']);body=source.read(r['member']);assert H(body)==entry['sha256'] and len(body)==entry['bytes']
    else:body=coupled.read(member)
    assert H(body)==report['reused_dependency_bytes'][key] if name=='mod_dry_canopy_energy19' else True
   else:body=z.read(prefix+key)
   (output/key).write_bytes(body);objects[key]=H(body)
 commands=[]
 if not local:
  import shutil
  compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())==compiler_hash
  for index in (4,6):
   path=PATHS[index];cmd=[str(compiler),'-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-I',str(output),'-J',str(output),'-c',str(ROOT/path)];commands.append(cmd)
   q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);(output/(Path(path).stem+'.compile.stdout')).write_bytes(q.stdout);(output/(Path(path).stem+'.compile.stderr')).write_bytes(q.stderr);assert q.returncode==0,q.stderr
   for suffix in ('.o','.mod'):
    key=Path(path).stem+suffix;objects[key]=H((output/key).read_bytes())
 return dict(objects=objects,sources=sources,compiler_sha256=compiler_hash,optimization=opt,provenance=dict(unchanged_E20=provenance,new_local_coupled_data='a71c5b310f08c3e66dd62c5350146cb8ebf5086f' if local else None,new_leaf_producer='c932df0e402fcf478e1b47ccc6faa8b4ea2648b2' if local else None,new_coupled_producer='85e9215c112a30aea2ebf7242f290da3c96b4fdd' if local else subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip()),production_compiles=len(commands),commands=commands,unchanged_physics_compiles=0)
