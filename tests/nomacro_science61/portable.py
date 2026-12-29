"""Selected genuine native61 producer; unchanged old source and local custody first."""
import argparse,hashlib,io,json,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science61.native_run import run,UNITS
BASE='4fbb67ab986fefae575e744a61038f453ee41bc2';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def main(output,opt):
 assert not git('status','--porcelain');actual=git('rev-parse','HEAD').decode().strip();git('merge-base','--is-ancestor',BASE,actual);names=[]
 for row in git('diff','--name-status',BASE,actual).decode().splitlines():
  kind,name=row.split('\t');names.append(name)
  assert kind=='A'and(name.startswith(('tests/nomacro_science61/','integration/nomacro-science61/'))or name in('src/process/mod_profile_soil_energy61.f90','src/process/mod_surface_profile_energy61.f90','.github/workflows/nomacro-science61.yml')),row
 assert set(UNITS[-2:]).issubset(names)
 derivation=json.loads((ROOT/'tests/nomacro_science61/NATIVE_DERIVATION_V1.json').read_bytes());native=(ROOT/'tests/nomacro_science61/native_run.py').read_text()
 for row in derivation['replacements']:
  assert native.count(row['after'])==row['count'];native=native.replace(row['after'],row['before'])
 assert native==(ROOT/derivation['original_local_runner']).read_text()
 selection=json.loads((ROOT/'tests/nomacro_science61/NATIVE_SELECTION_V1.json').read_bytes());c=selection['actual_local_custody']
 if subprocess.run(['git','cat-file','-e',c['data']+'^{commit}'],cwd=ROOT,capture_output=True).returncode:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',c['data']],cwd=ROOT,check=True)
 body=git('show',c['data']+':'+c['path']);assert len(body)==c['bytes']and H(body)==c['sha256']
 with zipfile.ZipFile(io.BytesIO(body))as z:
  assert z.testzip()is None;mf=json.loads(z.read('MANIFEST.json'));entry=mf['files']['INDEPENDENT_LOCAL_V1.json'];r=json.loads(z.read(entry['member']));assert r['bounded_local_observations_pass']and r['actual_reader']==selection['actual_fresh_local_reader']and r['actual_binary_source']==selection['actual_local_binary_source']and r['actual_accepted_profile_intervals']==48
  for row in mf['files'].values():
   b=z.read(row['member']);assert len(b)==row['bytes']and H(b)==row['sha256']
 required=[*UNITS[:10],'tests/nomacro_science57/driver57.py','tests/nomacro_science57/packet.py','tests/nomacro_science58/read.py','tests/nomacro_science59/read.py','tests/nomacro_science60/read.py','tests/nomacro_energy13/driver.py','tests/nomacro_energy13/run.py','tests/nomacro_energy13/oracle.py','tests/nomacro_energy13/read_http.py']
 output.mkdir(exist_ok=False);pins={}
 for name in sorted(set(names+required)):
  b=git('show',actual+':'+name);p=output/'SOURCE_SNAPSHOT'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);pins[name]=H(b)
 (output/'SOURCE.json').write_text(json.dumps(dict(actual_source=actual,baseline=BASE,source_files=pins,all_old_source_entries_literal=True,old_closed_owners_executed=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0),indent=2))
 component=output/'component';component.mkdir();r=run(component,opt)
 for case in r['cases']:
  binding=json.loads((component/('N'+str(case['cells']))/'BINDING.json').read_bytes());expected=derivation['expected_contexts_by_cells'][str(case['cells'])];assert binding['context']==expected['context']and binding['soil_context']==expected['soil_context']and binding['cell_contexts']==expected['cell_contexts']
 (output/'RESULT.json').write_text(json.dumps(dict(status='NATIVE_VARIABLE_PROFILE_EVERY_LEAF_AND_ATOMIC_STATE_OBSERVED_INDEPENDENT_READ_PENDING',actual_source=actual,optimization=opt,component_processes=6,accepted_profile_intervals=24,parent_trials_with_original_observation_files=153,compiler_link_commands=1,actual_profile_producer_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0),indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();main(a.output,a.opt)
