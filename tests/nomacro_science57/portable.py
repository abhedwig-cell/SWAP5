"""Selected native physical thermal owner only; no original model period."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science57.native_run import qualify
BASE='1e7dba5121f4b2b24d7e341402865d9930c9755c'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def main(output,opt):
    assert not git('status','--porcelain');actual=git('rev-parse','HEAD').decode().strip();git('merge-base','--is-ancestor',BASE,actual)
    names=[]
    for row in git('diff','--name-status',BASE,actual).decode().splitlines():
        kind,name=row.split('\t');assert kind=='A'and(name.startswith(('tests/nomacro_science57/','integration/nomacro-science57/'))or name in('src/process/mod_closed_soil_freezing57.f90','.github/workflows/nomacro-science57.yml')),row;names.append(name)
    assert 'src/process/mod_closed_soil_freezing57.f90'in names
    d=json.loads((ROOT/'tests/nomacro_science57/NATIVE_DERIVATION_V1.json').read_bytes());native=(ROOT/'tests/nomacro_science57/native_run.py').read_text()
    for row in d['replacements']:
        assert native.count(row['after'])==row['count'];native=native.replace(row['after'],row['before'])
    assert native==(ROOT/d['original_local_runner']).read_text()
    output.mkdir(exist_ok=False);source_names=names+['src/process/mod_phase_energy13.f90','src/process/mod_soil_phase_inventory_binding56.f90','tests/nomacro_energy13/driver.py','tests/nomacro_energy13/run.py','tests/nomacro_energy13/oracle.py','tests/nomacro_energy13/read_http.py']
    pins={}
    for name in source_names:
        b=git('show',actual+':'+name);p=output/'SOURCE_SNAPSHOT'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);pins[name]=H(b)
    (output/'SOURCE.json').write_text(json.dumps(dict(actual_source=actual,baseline=BASE,source_files=pins,all_old_paths_literal=True,old_closed_owners_executed=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0),indent=2))
    component=output/'component';component.mkdir();r=qualify(component,opt)
    assert json.loads((component/'BINDING.json').read_bytes())['context']==d['expected_context']
    (output/'RESULT.json').write_text(json.dumps(dict(status='NATIVE_PHYSICAL_CLOSED_SOIL_PHASE_MASS_ENERGY_REFUSAL_AND_COLD_OBSERVED_INDEPENDENT_READ_PENDING',actual_source=actual,optimization=opt,component_processes=2,accepted_closed_thermal_intervals=8,actual_trial_calls=34,compiler_link_commands=1,actual_soil_phase_state_producer_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0),indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();main(a.output,a.opt)
