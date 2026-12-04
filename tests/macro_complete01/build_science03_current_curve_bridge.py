"""Test-only opaque native curve session, no extra runtime or copied checkout."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'current-curve-native'

def run(opt):
    unit_path=sorted(RAW.glob(opt+'-[0-9][0-9][0-9]/result.json'))[-1];unit=json.loads(unit_path.read_text())
    for row in unit['sources']:
        assert sha(REPO/row['original_source'])==row['source_sha256']==sha(row['source']) and sha(row['object'])==row['object_sha256']
    for row in unit['build']['objects']:
        assert sha(REPO/row['source'])==row['source_sha256'] and sha(row['object'])==row['object_sha256']
    i=1
    while (RAW/f'{opt}-bridge-{i:03d}.json').exists():i+=1
    worker=Path(unit['resource'])/f'bridge-{i:03d}';worker.mkdir()
    flags=[f for f in unit['flags'] if not f.startswith(('-I','-J'))]+['-I'+unit['worker'],'-I'+unit['build']['worker'],'-I'+str(worker),'-J'+str(worker)]
    label='tests/macro_complete01/science03_current_curve_bridge.f90';source=REPO/label;copied=worker/source.name;copied.write_bytes(source.read_bytes());obj=worker/(source.stem+'.o')
    result=dict(basis_unit_record=str(unit_path),basis_unit_sha256=sha(unit_path),basis_unit=unit,worker=str(worker),compiler_sha256=sha(COMPILER),flags=flags,
        source=str(copied),source_sha256=sha(copied),original_source=label)
    result['compile']=command([COMPILER,*flags,'-c',copied,'-o',obj],worker)
    out=RAW/f'{opt}-bridge-{i:03d}.json'
    def persist():out.write_text(json.dumps(result,indent=2)+'\n')
    persist();assert result['compile']['returncode']==0,result['compile']
    result.update(object=str(obj),object_sha256=sha(obj))
    objects=[e['object'] for e in unit['build']['objects'][:-1]]+[e['object'] for e in unit['sources'][:-1]]+[obj]
    library=worker/'current-curve.dll';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,'-shared',*objects,'-o',library])+'\n')
    result['link']=command([COMPILER,'@'+str(rsp)],worker);persist();assert result['link']['returncode']==0,result['link']
    result.update(library=str(library),library_sha256=sha(library),link_response=str(rsp),link_response_sha256=sha(rsp),test_bridge_only=True,native_physical_step_committed=False,full_macro_goal_achieved=False)
    persist();(RAW/f'{opt}-bridge.json').write_text(json.dumps(result,indent=2)+'\n');print(opt,sha(library))
if __name__=='__main__':run(sys.argv[1])
