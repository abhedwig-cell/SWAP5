"""Recover exact compiler-compatible component objects without physics replay."""
import argparse,json,shutil
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science112.custody import Archive
R=Path(__file__).resolve().parents[2]
def prepare(cache):
 assert cache.is_dir() and not list(cache.iterdir()) and not git('status','--porcelain')
 source=git('rev-parse','HEAD').decode().strip();compiler=Path(shutil.which('gfortran')).resolve();compiler_sha=H(compiler.read_bytes())
 oldpin=json.loads(git('show','310a20daad21850ebd3a184bd844de2049a0c45c:integration/nomacro-science112/CURRENT_CUSTODY_V1.json'))['local112'];old=Archive(oldpin)
 pins=json.loads(git('show','dbbfe8b696502173d14b0ee0f746b1da3172c6b9:integration/nomacro-science118/CURRENT_CUSTODY_V1.json'));local=RetainedArchive(pins['local118'])
 prepared=json.loads(local.read('reused-input/PREPARED118.json'));assert prepared['compiler']['sha256']==compiler_sha
 ars={};rows={};builds={}
 paths={'mod_linear_mixture_sensible_storage':'src/process/mod_linear_mixture_sensible_storage.f90','mod_reference_linear_solver':'src/solver/mod_reference_linear_solver.f90','mod_soil_energy08':'src/process/mod_soil_energy08.f90','mod_bare_surface_energy15':'src/process/mod_bare_surface_energy15.f90','mod_pmdirect_swetr0_process':'src/process/mod_pmdirect_swetr0_process.f90','mod_soil_canopy_energy20':'src/process/mod_soil_canopy_energy20.f90'}
 def put(opt,name,b,pin,logical,origin):
  target=cache/opt/name;target.write_bytes(b);rows[opt+'/'+name]=dict(pin=pin,logical=logical,bytes=len(b),sha256=H(b),origin=origin)
 for opt in ['O0','O2']:
  (cache/opt).mkdir();build=json.loads(old.read('local/'+opt+'/build/selected/BUILD.json'));assert build['compiler_sha256']==compiler_sha and build['optimization']==opt
  for name,path in paths.items():
   before=git('show',build['actual_source']+':'+path);now=git('show',source+':'+path);assert before==now,(name,build['actual_source'])
   for ext in ['.o','.mod']:
    n=name+ext;logical='local/'+opt+'/build/selected/'+n;put(opt,n,old.read(logical),oldpin,logical,dict(actual_source=build['actual_source'],unchanged_source=path,source_sha256=H(now),original_BUILD=build))
  for name in ['mod_dry_canopy_energy19','mod_finite_canopy_tissue117']:
   for ext in ['.o','.mod']:
    n=name+ext;row=prepared['materialized'][opt+'/'+n];pin=row['pin'];key=pin['data']
    if key not in ars:ars[key]=Archive(pin) if 'manifest_path' in pin else RetainedArchive(pin)
    b=ars[key].read(row['logical']);assert H(b)==row['sha256'];put(opt,n,b,pin,row['logical'],row)
  execution=json.loads(local.read('raw/EXECUTION_'+opt+'118.json'));assert execution['compiler']['sha256']==compiler_sha
  path='src/process/mod_finite_tissue_state118.f90';assert git('show',execution['actual_source']+':'+path)==git('show',source+':'+path)
  for ext in ['.o','.mod']:
   n='mod_finite_tissue_state118'+ext;logical='products/'+opt+'/'+n;put(opt,n,local.read(logical),pins['local118'],logical,dict(actual_source=execution['actual_source'],generation_event=execution['events'][0],compiler_sha256=compiler_sha))
  builds[opt]=dict(original112_source=build['actual_source'],actual118_source=execution['actual_source'])
 q=dict(status='EXACT_ORIGINAL112_SOIL_AND_ADMITTED117_118_PRODUCTS_RECOVERED_NO_COMPILER_OR_MODEL',actual_source=source,compiler=dict(path=str(compiler),sha256=compiler_sha),materialized=rows,original_profiles=builds,compiler_executions=0,model_executions=0)
 (cache/'PREPARED119.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(dict(status=q['status'],materialized_files=len(rows))));return q
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);a=p.parse_args();prepare(a.cache)
