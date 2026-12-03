"""Same nine literal points on private enclosure; exact owner, paid standalone."""
import json,sys
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
import run_science03_refinement21_points as driver
ROOT=PREVIOUS.parent
def run(opt):
    private=json.loads((ROOT/'refinement21-private'/(opt+'-result.json')).read_text());entries=[]
    for e in private['build']['objects']:
        if e['source'].endswith('mod_macropore_growing_history_exchange.f90'):
            for label in ('source','object'):assert sha(private[label])==private[label+'_sha256']
            e=dict(e,source=private['source'],source_sha256=private['source_sha256'],object=private['object'],object_sha256=private['object_sha256'],
                flags=private['compile']['argv'][1:-4],recipe=private['compile'],modules=private['modules'])
        entries.append(e)
    driver.CACHE=ROOT/'refinement21-private-cache';driver.CACHE.mkdir(exist_ok=True)
    b=dict(objects=entries,complete=True,worker=str(Path(private['source']).parent),public_module_bytes_exact=True,
        scope='1actual private body+197current official objects; actual bytes checked by each reader. Not198freshcompilations.',full_macro_goal_achieved=False)
    (driver.CACHE/(opt+'-dependency-build.json')).write_text(json.dumps(b,indent=2)+'\n')
    driver.RAW=ROOT/'refinement21-private-points';driver.run(opt)
if __name__=='__main__':run(sys.argv[1])
