"""Recover actual119 and its exact original component inputs; no physics rebuild."""
import argparse,json,shutil
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science112.custody import Archive
R=Path(__file__).resolve().parents[2]
def prepare(cache):
 assert cache.is_dir() and not list(cache.iterdir()) and not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip();compiler=Path(shutil.which('gfortran')).resolve();compiler_sha=H(compiler.read_bytes())
 pin=json.loads(git('show','67d5ced74953198b852bac69f1e5f3df7d5ba532:integration/nomacro-science119/CURRENT_CUSTODY_V1.json'))['local119'];a=RetainedArchive(pin);old_body=a.read('reused-input/PREPARED119.json');old=json.loads(old_body);assert old['compiler']['sha256']==compiler_sha;ars={};rows={}
 for opt in ['O0','O2']:
  (cache/opt).mkdir()
  for key,row in old['materialized'].items():
   if not key.startswith(opt+'/'):continue
   p=row['pin'];token=(p['data'],p.get('path',p.get('manifest_path')))
   if token not in ars:ars[token]=Archive(p) if 'manifest_path' in p else RetainedArchive(p)
   b=ars[token].read(row['logical']);assert len(b)==row['bytes'] and H(b)==row['sha256'];(cache/key).write_bytes(b)
   rows[key]={k:row[k] for k in ['pin','logical','bytes','sha256']}
   rows[key]['original_provenance_locator']=dict(pin=pin,logical='reused-input/PREPARED119.json',JSON_pointer='/materialized/'+key.replace('/','~1'))
  report=json.loads(a.read('products/'+opt+'/EXECUTION119.json'));assert report['compiler']['sha256']==compiler_sha and report['opt']==opt
  source='src/process/mod_soil_tissue_energy119.f90';assert git('show',report['actual_source']+':'+source)==git('show',actor+':'+source)
  for ext in ['.o','.mod']:
   name='mod_soil_tissue_energy119'+ext;logical='products/'+opt+'/'+name;b=a.read(logical);(cache/opt/name).write_bytes(b);rows[opt+'/'+name]=dict(pin=pin,logical=logical,bytes=len(b),sha256=H(b),origin=dict(actual_source=report['actual_source'],generation_event=report['events'][0],compiler_sha256=compiler_sha))
 q=dict(status='EXACT_ADMITTED119_AND_ORIGINAL_SOIL_TISSUE_PRODUCTS_RECOVERED_NO_COMPILER_OR_MODEL',actual_source=actor,compiler=dict(path=str(compiler),sha256=compiler_sha),materialized=rows,original_complete_input_binding=dict(pin=pin,logical='reused-input/PREPARED119.json',bytes=len(old_body),sha256=H(old_body)),original_nested_build_recipes_retained_once_not_copied_per_object=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
 assert len(rows)==40;(cache/'PREPARED120.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(dict(status=q['status'],materialized_files=len(rows))));return q
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);a=p.parse_args();prepare(a.cache)
