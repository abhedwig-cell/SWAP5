"""Fresh default curve closure; no overwrite of live historical DLL records."""
import json,sys
from pathlib import Path
import run_science03_current_curve_native as unit
from run_science03 import REPO
from run_science03_cold_material import PREVIOUS
from qualify_science03_pooled_enclosure import actual
def run(opt):
    raw=PREVIOUS.parent/'native-complete-potential'
    old=json.loads(actual('SCIENCE03_CURRENT_CURVE_NATIVE_EVIDENCE.zip','qualification.json'))['variants'][opt]['unit']
    resources=json.loads((REPO/'integration/macro-complete01/SCIENCE03_CURRENT_CURVE_RESOURCES.json').read_text())
    i=1
    while (Path(resources[opt]['path'])/f'potential-default-{i:03d}').exists():i+=1
    worker=Path(resources[opt]['path'])/f'potential-default-{i:03d}';worker.mkdir()
    unit.RAW=raw/'default-curve';unit.RAW.mkdir(exist_ok=True)
    unit.run(opt,worker)
    new=json.loads((unit.RAW/f'{opt}-result.json').read_text())
    assert old['trial']['stdout']==new['trial']['stdout']==new['cold']['stdout']
    (raw/f'{opt}-default-curve.json').write_text(json.dumps(dict(old=old,new=new,default_output_exact=True),indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1])
