"""Per-host actual M8 source emission: no cross-platform object-hash inheritance."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

R=Path(__file__).resolve().parents[2]
BASE='1c3badbffccf662873522a744f0a3b58d6bc7416'
OWNER='app/hybrid_water/daily_host.py'
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('provider','bundle','case','output','source-cache'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--opt',choices=('O0','O2'),required=True)
    a=p.parse_args();a.output.mkdir();a.source_cache.mkdir(parents=True,exist_ok=True)
    sys.path.insert(0,str(R/'app/hybrid_water'))
    from experimental_project import load,inspect
    from implicit_groundwater_state import enabled as implicit_groundwater
    from verify_scope import require_commit
    require_commit(BASE)
    raw=subprocess.check_output(['git','show',BASE+':'+OWNER],cwd=R)
    path=a.source_cache/'baseline_daily_host11.py'
    if path.exists():assert path.read_bytes()==raw
    else:path.write_bytes(raw)
    provenance=dict(retained_ref=BASE,path=OWNER,git_blob=subprocess.check_output(['git','rev-parse',BASE+':'+OWNER],cwd=R,text=True).strip(),
                    sha256=H(raw),materialized=str(path),decoding='Exact Git blob bytes; ROOT/APP explicitly rebound to byte-preserved current dependencies')
    (a.source_cache/'SOURCE_MATERIALIZATION11.json').write_text(json.dumps(provenance,indent=2)+'\n')
    spec=importlib.util.spec_from_file_location('baseline_host11',path);module=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=module;spec.loader.exec_module(module)
    module.ROOT=R;module.APP=R/'app/hybrid_water'
    project=load(a.case,original_output=True)
    current=json.loads((a.bundle/'BUILD.json').read_text())['identity']
    retry=project.solute or project.age or implicit_groundwater(project) or inspect(project.input_directory)['boundary']['SWBOTB']!=1
    emitted=module.build(a.provider,a.output,budget_retry=retry,runtime_checkpoint=True,project=project,
                         kernel_opt=a.opt,donor_opt=a.opt,source_only=True,
                         private_state_policy=current.get('private_process_state10',{}).get('policy'))
    assert emitted['compiler_executions']==emitted['model_executions']==0
    assert emitted['actual_generator_sha256']==H(raw)
    mapping={'generated':'donor_generated','donor_flags':'donor_flags','unchanged_donor_objects':'donor_objects',
             'donor_modules':'donor_modules','ttutil_modules':'ttutil_modules','ttutil_library':'ttutil_library'}
    assert all(emitted[k]==current[v] for k,v in mapping.items())
    changed=subprocess.check_output(['git','diff','--name-only',BASE,'HEAD','--','app/','src/','tools/solute/run_water.py'],cwd=R,text=True).splitlines()
    assert changed==[OWNER],changed
    result=dict(status='ACTUAL_M8_EMITTED_COMPILE_INPUTS_LITERAL_NOT_MODEL_PASS',source=provenance,
                emitted=emitted,current_BUILD_sha256=H((a.bundle/'BUILD.json').read_bytes()),fields=list(mapping),
                only_changed_production_owner=changed,compiler_executions=0,model_executions=0,
                scope='Eligibility on this actual provider/compiler platform. No Windows/Linux object identity or new seasonal PASS inferred.')
    (a.output/'EMISSION11.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])


if __name__=='__main__':main()
