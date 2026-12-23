"""Fresh native original full build and six new actual-water/heat controls, no old ABI."""
import argparse,json,os,platform,shutil,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science95.native_scope95 import scope
from tests.nomacro_science95.build_original95 import build
from tests.nomacro_science95.execute_original95 import run
from tests.nomacro_science95.read_actual95 import read
def main(output,opt,preflight=False):
 actor,s,a=scope()
 if preflight:print(json.dumps(dict(status='NATIVE95_LITERAL_FULL_SOURCE_AND_UNCHANGED_LOCAL_PHYSICAL_ARITHMETIC_PREFLIGHT_PASS',actual_source=actor,compiler_executions=0,model_executions=0)));return
 assert not output.exists();output.mkdir(parents=True);context='native-'+('windows' if os.name=='nt' else 'ubuntu')+'-'+opt;fc=Path(shutil.which('gfortran')).resolve();assert fc.is_file();runtime={};queries=[]
 if os.name=='nt':
  for p in sorted(fc.parent.glob('*.dll')):runtime[p.name]=dict(path=str(p),sha256=H(p.read_bytes()))
  assert all(n in runtime for n in ['libgfortran-5.dll','libquadmath-0.dll'])
 else:
  for name in ['libgfortran.so.5','libquadmath.so.0','libgcc_s.so.1']:
   cmd=[str(fc),'-print-file-name='+name];q=subprocess.run(cmd,capture_output=True,check=True,timeout=30);p=Path(q.stdout.decode().strip()).resolve();assert p.is_file();queries.append(dict(argv=cmd,stdout=q.stdout.decode(),returncode=q.returncode));runtime[name]=dict(path=str(p),sha256=H(p.read_bytes()))
 record=dict(status='BEFORE_NATIVE95_FRESH_COMPILATION',actual_source=actor,input_context=context,native_system=platform.system(),native_machine=platform.machine(),native_python=sys.version,actual_host={k:os.environ.get(k) for k in ['RUNNER_OS','RUNNER_ARCH','ImageOS','ImageVersion','GITHUB_RUN_ID','GITHUB_SHA']},compiler=str(fc),compiler_sha256=H(fc.read_bytes()),current_runtime=runtime,additional_compiler_identity_queries=queries,selection_sha256=H(git('show','HEAD:tests/nomacro_science95/SELECT_NATIVE95.json')),original_local_failure_roles_preserved=True,original_local_wrong_duration_labels_preserved=True,future_duration_counter_corrected_without_numerical_changes=True,all_compiler_products_fresh_current_host=True,historical_compiler_product_ABI_reuse=False,reused_objects={},whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def persist():(output/'NATIVE95.json').write_text(json.dumps(record,indent=2)+'\n')
 persist()
 mappings=[('source-cache/source/','source-cache/source/'),('source-cache/input/','input-cache/'),('prepared/cases-v5/','cases/')];counts={}
 for prefix,dest in mappings:
  names=sorted(n for n in a.manifest['files'] if n.startswith(prefix));assert names
  for name in names:
   rel=Path(name[len(prefix):]);assert not rel.is_absolute() and '..' not in rel.parts and ':' not in str(rel);p=output/dest/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(a.read(name))
  counts[prefix]=len(names)
 assert counts=={'source-cache/source/':63,'source-cache/input/':10,'prepared/cases-v5/':31}
 assert not any(p.suffix in ['.o','.mod','.exe','.a','.dll'] for folder in ['source-cache','input-cache','cases'] for p in (output/folder).rglob('*') if p.is_file())
 bundle=output/'build';bundle.mkdir();build(output/'source-cache',output/'input-cache',bundle,opt);bm=json.loads((bundle/'BUILD95.json').read_bytes());assert bm['actual_source']==actor and bm['actual_compiles']==217 and bm['actual_links']==2 and bm['actual_model_processes']==0
 results=output/'results';results.mkdir();run(bundle,output/'cases',results);execution=json.loads((results/'EXECUTION95.json').read_bytes());assert execution['actual_execution_source']==actor and execution['new_model_processes']==6 and execution['new_original_project_days']==12
 # Read the actual written report and returned object; no assumed publication.
 r=read(results,output/'PRODUCER_BALANCE_READ95_V1.json',expected_report_days=12);written=json.loads((output/'PRODUCER_BALANCE_READ95_V1.json').read_bytes());assert r==written and r['actual_model_execution_source']==r['actual_model_build_source']==r['actual_independent_reader_source']==actor and r['count']==8
 assert scope()[0]==actor;record.update(status='NATIVE95_FRESH_ORIGINAL_HYDRAULIC_THERMAL_DISCRIMINATOR_AND_PHYSICAL_CONTROLS_READ',source_files_materialized=counts,actual_compiles=bm['actual_compiles'],actual_links=bm['actual_links'],actual_archive_calls=bm['actual_archive_calls'],actual_model_processes=6,actual_original_calendar_days=12,actual_heat_callbacks=sum(m['accepted_heat_calls'] for c in execution['cases'].values() for m in c['modes']),detailed_frames_read=sum(c['frames'] for c in r['cases']),robust_inventory_negative_frames=sum(c['robust_heat_inventory_failure_frames'] for c in r['cases']),original_strict_inventory_failure_frames=sum(c['original_strict_inventory_energy_limit_failure_frames'] for c in r['cases']),physical_controls_refused=8,strict_original_boundary_water_balance_qualified=False,B1_patch_selected=False);persist();print(json.dumps({k:record[k] for k in ['status','actual_source','input_context','actual_compiles','actual_links','actual_model_processes','actual_original_calendar_days','actual_heat_callbacks','detailed_frames_read','robust_inventory_negative_frames']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.opt,a.preflight_only)
