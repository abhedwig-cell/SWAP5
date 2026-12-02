"""Selected unchanged native/FMR controls for bounded adjacent-time search."""
import sys
import json
import os
from run_science03_cold_material import PREVIOUS
from run_science03_saturated_material import build
from run_science03_arrival_cold import sealed

ROOT=PREVIOUS.parent/os.environ.get('SWAP5_ROOT_SEARCH_REGRESSION_DIR','adjacent-integrated');ROOT.mkdir(exist_ok=True)


def run(opt,action):
    if action=='active':
        import run_science03_fmr_material as m
        m.route(opt)
        r=json.loads((m.RAW/(opt+'-fmr-result.json')).read_text())
        old=json.loads(sealed('SCIENCE03_GROWN_INTERVAL_EVIDENCE.zip','raw/FMR/'+opt+'-fmr-result.json'))
        assert r['native']['stdout']==old['native']['stdout']
        return
    name,kind=action.split('-')
    if name=='grown' and kind=='native':import run_science03_grown_interval as m
    elif name=='grown' and kind=='cold':import run_science03_grown_cold as m
    elif name=='static' and kind=='native':import run_science03_arrival_interval as m
    elif name=='static' and kind=='cold':import run_science03_arrival_cold as m
    else:raise ValueError(action)
    m.RAW=ROOT/action;m.RAW.mkdir(exist_ok=True)
    if kind=='native':
        build(opt,m.PROBE.name,'worker-science03-adjacent-'+action,m.RAW)
        if name=='grown':m.route(opt)
        else:m.run(opt)
    else:
        m.build(opt);m.route(opt)
        if name=='grown':m.audit(opt)


if __name__=='__main__':run(sys.argv[1],sys.argv[2])
