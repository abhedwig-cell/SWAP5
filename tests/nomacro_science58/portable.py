"""Selected native physical thermal owner only; no original model period."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science58.native_run import run as qualify
BASE='f50dcf99a73c92411352790b8ce780499ac90528'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def main(output,opt):
    assert not git('status','--porcelain');actual=git('rev-parse','HEAD').decode().strip();git('merge-base','--is-ancestor',BASE,actual)
    names=[]
    for row in git('diff','--name-status',BASE,actual).decode().splitlines():
        kind,name=row.split('\t');assert kind=='A'and(name.startswith(('tests/nomacro_science58/','integration/nomacro-science58/'))or name in('src/process/mod_open_soil_energy58.f90','.github/workflows/nomacro-science58.yml')),row;names.append(name)
    assert 'src/process/mod_open_soil_energy58.f90'in names
    d=json.loads((ROOT/'tests/nomacro_science58/NATIVE_DERIVATION_V1.json').read_bytes());native=(ROOT/'tests/nomacro_science58/native_run.py').read_text()
    for row in d['replacements']:
        assert native.count(row['after'])==row['count'];native=native.replace(row['after'],row['before'])
    assert native==(ROOT/d['original_local_runner']).read_text()
    output.mkdir(exist_ok=False);source_names=names+['src/process/mod_closed_soil_freezing57.f90','tests/nomacro_science57/driver57.py','tests/nomacro_science57/packet.py','src/process/mod_phase_energy13.f90','src/process/mod_soil_phase_inventory_binding56.f90','tests/nomacro_energy13/driver.py','tests/nomacro_energy13/run.py','tests/nomacro_energy13/oracle.py','tests/nomacro_energy13/read_http.py']
    pins={}
    for name in source_names:
        b=git('show',actual+':'+name);p=output/'SOURCE_SNAPSHOT'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);pins[name]=H(b)
    (output/'SOURCE.json').write_text(json.dumps(dict(actual_source=actual,baseline=BASE,source_files=pins,all_old_paths_literal=True,old_closed_owners_executed=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0),indent=2))
    component=output/'component';component.mkdir();r=qualify(component,opt)
    assert json.loads((component/'BINDING.json').read_bytes())['context']==d['expected_context']
    assert json.loads((component/'MIXING_BINDING.json').read_bytes())['context']==d['expected_mixing_context']
    (output/'RESULT.json').write_text(json.dumps(dict(status='NATIVE_OPEN_SOIL_PHASE_ENERGY_GROSS_DONOR_REFUSAL_AND_COLD_OBSERVED_INDEPENDENT_READ_PENDING',actual_source=actual,optimization=opt,component_processes=2,accepted_open_thermal_intervals=11,actual_trial_calls=54,compiler_link_commands=1,actual_soil_phase_state_producer_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0),indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();main(a.output,a.opt)
