"""Selected native interface driver; no legacy period or old source owner."""
import argparse,hashlib,json,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science56.native_run import qualify
BASE='33206bed6a5dfee9133dd01490894383ce3cb9c9'
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def main(output,opt):
    assert not git('status','--porcelain');actual=git('rev-parse','HEAD').decode().strip()
    git('merge-base','--is-ancestor',BASE,actual)
    changed=git('diff','--name-status',BASE,actual).decode().splitlines();names=[]
    for row in changed:
        kind,name=row.split('\t');assert kind=='A'and(name.startswith(('tests/nomacro_science56/','integration/nomacro-science56/'))or name in('src/process/mod_soil_phase_inventory_binding56.f90','.github/workflows/nomacro-science56.yml')),row;names.append(name)
    assert 'src/process/mod_soil_phase_inventory_binding56.f90'in names
    selection=json.loads((ROOT/'tests/nomacro_science56/NATIVE_SELECTION_V1.json').read_bytes());assert selection['original_model_periods_selected']==0 and selection['excluded_pair_actual_selections']==0
    before=json.loads((ROOT/'tests/nomacro_science56/NATIVE_DERIVATION_V1.json').read_bytes());local=(ROOT/before['original_local_runner']).read_text();native=(ROOT/'tests/nomacro_science56/native_run.py').read_text()
    assert native.count(before['replacement_after'])==1 and native.replace(before['replacement_after'],before['replacement_before'],1)==local
    output.mkdir(exist_ok=False);source_names=names+['src/process/mod_phase_energy13.f90','tests/nomacro_energy13/run.py','tests/nomacro_energy13/oracle.py','tests/nomacro_energy13/driver.py','app/soil_energy08/protocol.py']
    snapshots={}
    for name in source_names:
        b=git('show',actual+':'+name);p=output/'SOURCE_SNAPSHOT'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);snapshots[name]=hashlib.sha256(b).hexdigest()
    (output/'SOURCE.json').write_text(json.dumps(dict(actual_source=actual,baseline=BASE,all_old_paths_literal=True,source_files=snapshots,optimization=opt,old_closed_owners_executed=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0),indent=2))
    component=output/'component';component.mkdir();result=qualify(component,opt)
    (output/'RESULT.json').write_text(json.dumps(dict(status='NATIVE_FULL_WATER_AND_CALORIC_RECEIPT_INTERFACE_OBSERVED_INDEPENDENT_READ_PENDING',actual_source=actual,optimization=opt,compiler_sha256=hashlib.sha256(Path(shutil.which('gfortran')).read_bytes()).hexdigest(),component_processes=result['component_processes'],binding_calls=3*result['component_processes'],compile_link_commands=1,actual_soil_phase_state_producer_qualified=False,soil_freezing_curve_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0),indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();main(a.output,a.opt)
