"""Actual native63 producer, original source inverse and exact local custody first."""
import argparse,hashlib,io,json,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science63.native_run import run,UNITS
BASE='cb6928a858e0c40d606ea375a5511f6a0a417408';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)

def main(output,opt,preflight_only=False):
 assert not git('status','--porcelain')and not git('for-each-ref','--format=%(refname)','refs/replace');actual=git('rev-parse','HEAD').decode().strip();git('merge-base','--is-ancestor',BASE,actual)
 query=json.loads((ROOT/'tests/nomacro_science63/READONLY_STOCK_QUERY_INVERSE_V1.json').read_bytes());assert query['baseline']==BASE and query['path']=='src/process/mod_profile_gas_soil_energy62.f90'
 old=git('show',BASE+':'+query['path']);assert H(old)==query['baseline_sha256'];body=git('show',actual+':'+query['path'])
 for insertion in query['insertions']:
  raw=insertion.encode();assert body.count(raw)==1;body=body.replace(raw,b'',1)
 assert body==old;names=[]
 for row in git('diff','--name-status',BASE,actual).decode().splitlines():
  kind,name=row.split('\t');names.append(name)
  if name==query['path']:assert kind=='M'
  else:assert kind=='A'and(name.startswith(('tests/nomacro_science63/','integration/nomacro-science63/'))or name in ['src/process/mod_surface_gas_energy63.f90','.github/workflows/nomacro-science63.yml']),row
 assert UNITS[-1]in names
 derivation=json.loads((ROOT/'tests/nomacro_science63/NATIVE_DERIVATION_V1.json').read_bytes());native=(ROOT/'tests/nomacro_science63/native_run.py').read_text()
 for row in reversed(derivation['replacements']):assert native.count(row['after'])==row['count'];native=native.replace(row['after'],row['before'])
 assert native==(ROOT/derivation['original_local_runner']).read_text()
 selection=json.loads((ROOT/'tests/nomacro_science63/NATIVE_SELECTION_V1.json').read_bytes());c=selection['actual_local_custody']
 if subprocess.run(['git','cat-file','-e',c['data']+'^{commit}'],cwd=ROOT,capture_output=True).returncode:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',c['data']],cwd=ROOT,check=True)
 body=git('show',c['data']+':'+c['path']);assert len(body)==c['bytes']and H(body)==c['sha256']
 with zipfile.ZipFile(io.BytesIO(body))as z:
  assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'));entry=mf['files']['audit/INDEPENDENT_LOCAL_FULL_ENERGY_V2.json'];r=json.loads(z.read(entry['member']));assert r['bounded_local_O0_O2_qualified']and r['actual_reader_source']==selection['actual_fresh_local_reader']and r['actual_binary_source']==selection['actual_local_binary_source']and r['actual_counts']['accepted_intervals']==64 and r['actual_counts']['actual_leaf_packets']==1312
  for row in mf['files'].values():b=z.read(row['member']);assert len(b)==row['bytes']and H(b)==row['sha256']
 required=[*UNITS,'tests/__init__.py','tests/nomacro_science57/driver57.py','tests/nomacro_science57/packet.py','tests/nomacro_science58/read.py','tests/nomacro_science59/read.py','tests/nomacro_science60/read.py','tests/nomacro_science60/physics.py','tests/nomacro_science61/read.py','tests/nomacro_science62/read.py','tests/nomacro_science62/physics.py','tests/nomacro_energy13/driver.py','tests/nomacro_energy13/run.py','tests/nomacro_energy13/oracle.py','app/soil_energy08/protocol.py']
 output.mkdir(exist_ok=False);pins={}
 for name in sorted(set(names+required)):
  b=git('show',actual+':'+name);p=output/'SOURCE_SNAPSHOT'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);pins[name]=H(b)
 (output/'SOURCE.json').write_text(json.dumps(dict(actual_source=actual,baseline=BASE,source_files=pins,all_old_source_entries_literal_after_exact_readonly_stock_query_inverse=True,query_inverse_record=query,old_closed_owners_executed=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0),indent=2))
 if preflight_only:
  result=dict(status='ACTUAL_SOURCE_AND_LOCAL_CUSTODY_PREFLIGHT_ONLY_PASS',actual_source=actual,compiler_executions=0,model_executions=0,native_four_qualified=False);(output/'PREFLIGHT_RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));return result
 component=output/'component';component.mkdir();r=run(component,opt);assert r==json.loads((component/'RESULT.json').read_bytes())
 for case in r['cases']:assert json.loads((component/('N'+str(case['cells']))/'BINDING.json').read_bytes())['context']==derivation['expected_contexts_by_cells'][str(case['cells'])]
 actual_leaf_files=[p for p in component.glob('N*/*/step-*-soil-leaf-*-request.txt')];assert len(actual_leaf_files)==656
 result=dict(status='NATIVE_COMPLETE_SURFACE_ATMOSPHERE_WATER_ICE_GAS_AND_OWN_ATOMIC_STATE_OBSERVED_INDEPENDENT_READ_PENDING',actual_source=actual,optimization=opt,component_processes=r['component_processes'],accepted_profile_intervals=r['accepted_coupled_intervals'],actual_direct_retry_leaf_packets=len(actual_leaf_files),actual_compile_units=r['actual_complete_source_closure'],compiler_commands=r['compiler_link_commands'],producer_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));return result
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);parser.add_argument('--opt',choices=['O0','O2'],required=True);parser.add_argument('--preflight-only',action='store_true');args=parser.parse_args();main(args.output,args.opt,args.preflight_only)
