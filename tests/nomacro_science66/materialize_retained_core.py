"""Recover exact qualified typed core compiler products into an owned cache."""
import argparse,hashlib,io,json,shutil,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];DATA='1c22072a155c2392d136eabf1902944df46742ee'
ARCHIVE='integration/nomacro-science65/RAW/SCIENCE65_FIXED_HISTORY_LOCAL_V2.zip';SHA='0a73b452b5ac18ebf5bdcf7d0d1b06edf69c73b14e44a051e64b1ea8ae0bdd8b'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def main(output):
 assert output.is_dir() and not list(output.iterdir())
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 raw=git('show',DATA+':'+ARCHIVE);assert H(raw)==SHA;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
 assert mf['bounded_local_fixed_history_joint_qualified'] and mf['context_fixed_origins_and_shared_exterior_exact']
 fc=Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe').resolve();compiler_sha=H(fc.read_bytes());variants={};files={}
 def member(name):
  pin=mf['files'][name];b=z.read(pin['member']);assert len(b)==pin['bytes'] and H(b)==pin['sha256'];return b,pin
 def copy(name,target):
  b,pin=member(name);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b);assert target.read_bytes()==b
  files[target.relative_to(output).as_posix()]=dict(bytes=len(b),sha256=H(b),logical_member=name,body_member=pin['member'])
 for opt in ['O0','O2']:
  prefix='science65-joint-history-v2-'+opt+'-v1/compiled/';b,pin=member(prefix+'BUILD.json');build=json.loads(b)
  assert build['compiler_sha256']==compiler_sha and build['standalone_HeadCalc_objects_reused']==0 and build['full_own_hot_cold_final_bytes_exact']
  assert build['provider_count']==34
  for path,sha in build['canonical_compiled_model_source_sha256'].items():assert H(git('show','HEAD:'+path))==sha
  copy(prefix+'BUILD.json',output/opt/'ORIGINAL_BUILD.json');objects={}
  for event in build['events']:
   if event['kind']!='compile':continue
   assert event['returncode']==0;command=event['command'];source=command[command.index('-c')+1].replace('\\','/');obj=Path(command[command.index('-o')+1].replace('\\','/')).name
   matches=[p for p in build['canonical_compiled_model_source_sha256'] if source.endswith('/'+p)];assert len(matches)==1;path=matches[0]
   if path=='tests/nomacro_science65/joint_driver65.f90':continue
   target=output/opt/obj;copy(prefix+obj,target);objects[path]=dict(file=opt+'/'+obj,source_sha256=build['canonical_compiled_model_source_sha256'][path],object_sha256=H(target.read_bytes()),original_compile_event=event)
  assert len(objects)==33 and 'src/legacy/b1_10_port/headcalc.f90' in objects
  mods=[]
  for name in mf['files']:
   if name.startswith(prefix) and name.lower().endswith(('.mod','.smod')):
    target=output/opt/Path(name).name;copy(name,target);mods.append(target.relative_to(output).as_posix())
  variants[opt]=dict(original_source=build['actual_source'],compiler_sha256=compiler_sha,flags=build['flags'],objects=objects,module_files=mods)
 report=dict(schema='SCIENCE66_COMPILER_MATCHED_LITERAL_TYPED_CORE_CACHE_V1',actual_materializer_source=actual,retained_data=DATA,retained_archive=ARCHIVE,retained_archive_sha256=SHA,
  retained_archive_blob=git('rev-parse',DATA+':'+ARCHIVE).decode().strip(),compiler=str(fc),compiler_sha256=compiler_sha,variants=variants,files=files,
  source_and_all_materialized_bytes_read_back=True,standalone_original_HeadCalc_ABI_substitution=False,compiler_executions=0,model_executions=0,old_closed_owner_executed=False,new_physical_qualification=False)
 assert actual==git('rev-parse','HEAD').decode().strip();(output/'MATERIALIZATION.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps(dict(status='EXACT_QUALIFIED_TYPED_CORE_CACHE_MATERIALIZED',compiler_sha256=compiler_sha,objects_per_variant=33,materialized_files=len(files),new_compilations=0,model_executions=0)))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);main(p.parse_args().output)
