"""Selected genuine native60; complete old source/query inverse before production."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science60.native_run import run
BASE='bd4430d21d9cbb411c68ae9c4c892f8d8c69def4';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def main(output,opt):
 assert not git('status','--porcelain');actual=git('rev-parse','HEAD').decode().strip();git('merge-base','--is-ancestor',BASE,actual)
 seams=json.loads((ROOT/'tests/nomacro_science60/QUERY_SEAMS_V1.json').read_bytes());names=[]
 for row in git('diff','--name-status',BASE,actual).decode().splitlines():
  kind,name=row.split('\t');names.append(name)
  if name in seams['queries']:
   assert kind=='M';b=git('show',actual+':'+name)
   for insertion in seams['queries'][name]['insertions']:
    raw=insertion.encode();assert b.count(raw)==1;b=b.replace(raw,b'',1)
   assert H(b)==seams['queries'][name]['baseline_sha256']and b==git('show',BASE+':'+name)
  else:assert kind=='A'and(name.startswith(('tests/nomacro_science60/','integration/nomacro-science60/'))or name in('src/process/mod_surface_frozen_energy60.f90','.github/workflows/nomacro-science60.yml')),row
 assert set(seams['queries']).issubset(names)and 'src/process/mod_surface_frozen_energy60.f90'in names
 derivation=json.loads((ROOT/'tests/nomacro_science60/NATIVE_DERIVATION_V1.json').read_bytes());native=(ROOT/'tests/nomacro_science60/native_run.py').read_text()
 for row in derivation['replacements']:
  assert native.count(row['after'])==row['count'];native=native.replace(row['after'],row['before'])
 assert native==(ROOT/derivation['original_local_runner']).read_text()
 required=['src/process/'+name for name in('mod_linear_mixture_sensible_storage.f90','mod_soil_energy08.f90','mod_phase_energy13.f90','mod_pure_water_phase31.f90','mod_open_water_phase33.f90','mod_atmosphere_phase_soil39.f90','mod_soil_phase_inventory_binding56.f90','mod_closed_soil_freezing57.f90','mod_open_soil_energy58.f90','mod_coupled_soil_energy59.f90')]+['src/solver/mod_reference_linear_solver.f90','tests/nomacro_science57/driver57.py','tests/nomacro_science57/packet.py','tests/nomacro_science58/read.py','tests/nomacro_science59/read.py','tests/nomacro_energy13/driver.py','tests/nomacro_energy13/run.py','tests/nomacro_energy13/oracle.py','tests/nomacro_energy13/read_http.py']
 output.mkdir(exist_ok=False);pins={}
 for name in sorted(set(names+required)):
  b=git('show',actual+':'+name);p=output/'SOURCE_SNAPSHOT'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);pins[name]=H(b)
 (output/'SOURCE.json').write_text(json.dumps(dict(actual_source=actual,baseline=BASE,source_files=pins,old_complete_body_and_type_inverses_exact=True,old_closed_owners_executed=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0),indent=2))
 component=output/'component';component.mkdir();r=run(component,opt);binding=json.loads((component/'BINDING.json').read_bytes())
 assert binding['context']==derivation['expected_context']and binding['soil_context']==derivation['expected_soil_context']and binding['cell_contexts']==derivation['expected_cell_contexts']
 (output/'RESULT.json').write_text(json.dumps(dict(status='NATIVE_STAGED_SURFACE_ATMOSPHERE_FROZEN_COLUMN_AND_ATOMIC_STATE_OBSERVED_INDEPENDENT_READ_PENDING',actual_source=actual,optimization=opt,component_processes=2,accepted_coupled_intervals=8,parent_trials_with_original_observation_files=45,compiler_link_commands=1,actual_staged_thermal_state_producer_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0),indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();main(a.output,a.opt)
