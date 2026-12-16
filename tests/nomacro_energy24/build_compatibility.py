"""Exercise the existing public E22 component builder with actual extended sources."""
import argparse,hashlib,io,json,shutil,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest()
from app.soil_energy22.components import recover,archive,PATHS
def run(output,opt):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 output.mkdir(exist_ok=False);compiler=Path(shutil.which('gfortran'));pin=H(compiler.read_bytes());receipt=recover(output,opt,pin)
 assert receipt['production_compiles']==2 and receipt['unchanged_physics_compiles']==0 and receipt['provenance']['checked_finite_inventory_extension']
 source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip();assert receipt['provenance']['new_leaf_producer']==source and receipt['provenance']['new_coupled_producer']==source
 z,prefix,_,_=archive(opt,pin);raw=subprocess.check_output(['git','cat-file','blob','a71c5b310f08c3e66dd62c5350146cb8ebf5086f:integration/nomacro-energy22/RAW/ENERGY22_COUPLED_CHECKPOINT01.zip'],cwd=ROOT);assert H(raw)=='03f3d51796a114d60d13d3ef170d41799583133b0f5eb72eebeefe05a66d8204';wet=zipfile.ZipFile(io.BytesIO(raw));assert wet.testzip() is None
 objects=[str(output/(Path(p).stem+'.o')) for p in PATHS];observed={}
 (output/'fixture.o').write_bytes(z.read(prefix+'fixture.o'))
 for label,caller,expected in [('dry',z.read(prefix+'driver.o'),z.read(prefix+'run.stdout')),('wet',wet.read('local/'+opt+'/coupled/coupled_driver.o'),wet.read('local/'+opt+'/coupled/run-coupled.stdout'))]:
  (output/(label+'.o')).write_bytes(caller);binary=output/(label+'.exe');cmd=[str(compiler),'-'+opt,*objects,str(output/'fixture.o'),str(output/(label+'.o')),'-o',str(binary)];q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);(output/(label+'.link.stderr')).write_bytes(q.stderr);assert q.returncode==0,q.stderr
  q=subprocess.run([str(binary)],cwd=output,capture_output=True,timeout=60);(output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);assert q.returncode==0 and q.stdout==expected;observed[label]=H(q.stdout)
 r=dict(status='PUBLIC_E22_BUILDER_EXACT_EXTENDED_SOURCE_AND_OLD_COMPILED_CALLERS_PASS',actual_source=source,optimization=opt,receipt=receipt,old_dry_cases=20,old_wet_cases=33,old_caller_objects_recompiled=0,original_periods_repeated=0,stdout_sha256=observed,excluded_pair_actual_selections=0,original_Rutter_application_qualified=False,canonical_admitted=False);(output/'RESULT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='receipt'}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
