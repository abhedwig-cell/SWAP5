"""Read four real native72 caches and actual ABI/source closure; zero compiler/model."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'app/hybrid_water')]
from fortran_build import closure,MODULE
from tests.nomacro_science71.git_bytes import H,git,blobs
from tests.nomacro_science73.source_scope import check
from tests.nomacro_science73.native_cache import NativeCompilerArchive73,ARTIFACTS
def main(output):
 actor=check()['actual_head'];selection=json.loads((ROOT/'tests/nomacro_science73/SELECT_JOINT_V1.json').read_bytes())
 units,imports=closure('tests/nomacro_science73/original_profile_driver73.f90');paths=[p.relative_to(ROOT).as_posix() for p in units]
 assert paths==selection['actual_compile_closure'] and len(paths)==44
 source=blobs(actor,paths);models={p:H(v) for p,v in source.items()}
 owners={m.lower():p for p,body in source.items() for m in MODULE.findall(body.decode())}
 dependencies={p.relative_to(ROOT).as_posix():{owners[m] for m in imports[p] if m in owners} for p in units}
 rows=[]
 for (host,opt),(artifact_id,_) in ARTIFACTS.items():
  cache=NativeCompilerArchive73(opt,artifact_id);old=json.loads(cache.read('BUILD.json'))
  changed={p for p in paths if old['model_source_sha256'].get(p)!=models[p]}
  while True:
   expanded=changed|{p for p,uses in dependencies.items() if uses&changed}
   if changed==expanded:break
   changed=expanded
  assert sorted(changed)==selection['actually_compiled_source_files'] and len(changed)==8
  old_paths=list(old['model_source_sha256']);objects={}
  for path in paths:
   if path in changed:continue
   assert models[path]==old['model_source_sha256'][path]
   name=str(old_paths.index(path))+'.o';body=cache.read(name)
   objects[path]=dict(member=name,sha256=H(body),bytes=len(body))
  assert len(objects)==36
  modules={m.lower() for p,body in source.items() if p not in changed for m in MODULE.findall(body.decode())}
  module_images={}
  for name in cache.manifest['files']:
   filename=Path(name).name
   if name.endswith(('.mod','.smod')) and filename.split('.')[0].split('@')[0] in modules:
    body=cache.read(name);module_images[name]=H(body)
  assert module_images
  rows.append(dict(host=host,optimization=opt,pin=cache.pin,compiler_sha256=old['compiler_sha256'],
   flags_without_locations=[f for f in old['flags'] if not f.startswith(('-J','-I'))],
   actual_current_source=actor,current_affected_compiles=sorted(changed),actual_objects_read=objects,actual_module_images_read=module_images,
   compiler_identity_on_target_runner='NOT_YET_EXECUTED_MUST_MATCH_EXACT_PROVIDER_BEFORE_REUSE'))
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 result=dict(status='ALL_FOUR_ORIGINAL72_NATIVE_CACHES_ACTUALLY_READ_SOURCE_ABI_PREFLIGHT',actual_reader=actor,
  rows=rows,total_exact_objects_read=144,compiler_executions=0,model_executions=0,
  current_native_energy_qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='rows'}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.output)
