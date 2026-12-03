"""Same accepted20: real caprefusal/retry, and own21native/cold22."""
import json,sys
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
import run_science03_refinement128_recovery as driver
ROOT=PREVIOUS.parent
def run(opt):
    prior=json.loads((ROOT/'old-enclosure-private'/(opt+'-result.json')).read_text());entries=[]
    for e in prior['build']['objects']:
        if e['source'].endswith('mod_macropore_growing_history_exchange.f90'):
            for label in ('source','object'):assert sha(prior[label])==prior[label+'_sha256']
            e=dict(e,source=prior['source'],source_sha256=prior['source_sha256'],object=prior['object'],object_sha256=prior['object_sha256'],
                flags=prior['compile']['argv'][1:-4],recipe=prior['compile'],modules=prior['modules'])
        entries.append(e)
    driver.CACHE=ROOT/'old-enclosure-cache';driver.CACHE.mkdir(exist_ok=True)
    b=dict(objects=entries,complete=True,worker=str(Path(prior['source']).parent),public_module_bytes_exact=True,
        scope='1actual private growing body+197current official objects, source/object/module/compiler checked by each reader. Not198freshcompilations.',full_macro_goal_achieved=False)
    (driver.CACHE/(opt+'-dependency-build.json')).write_text(json.dumps(b,indent=2)+'\n')
    driver.PRIOR=ROOT/'old-enclosure-private';driver.BASE_STEP=21;driver.CAP=15401
    driver.RAW=ROOT/'old-enclosure-recovery';driver.RAW.mkdir(exist_ok=True);driver.run(opt)
if __name__=='__main__':run(sys.argv[1])
