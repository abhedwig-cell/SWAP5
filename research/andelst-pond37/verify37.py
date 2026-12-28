"""Verify diagnostic neutrality, rollback, and potential-cap nonbinding."""
from pathlib import Path
import numpy as np
import hashlib, json, os, sys
D=Path(os.environ['MOD36_SCRATCH'])
E=Path(os.environ['MOD37_SCRATCH'])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def same(a,b):
    assert sha(a)==sha(b),(a,b)
    return sha(a)
def rows(p,tag):
    return np.array([list(map(float,x.split()[1:])) for x in p.read_text().splitlines() if x.strip().startswith(tag+' ')])
out={'canonical_observed':'8a453b14502a3396fb547859575c59403d31118f','historical_O0':{},'potential':{},'shadow_O2':{}}
for n in (104,410,438):
    a=E/'historicalO0'/str(n);b=D/'limitO0'/str(n)
    names=('stdout','state.bin','flux.bin','end.bin-initial.bin','end.bin-retained.bin')
    identities={k:same(a/k,b/k) for k in names}
    assert not (a/'end.bin').exists()
    splits=sum('OBS34_SPLIT' in line for line in (a/'stdout').read_text().splitlines())
    assert 1<=splits<=32
    for i in range(1,splits+1):
        same(a/f'end.bin.pre{i}',a/f'end.bin.post{i}')
        same(a/f'end.bin.pre{i}',b/f'end.bin.pre{i}')
    assert (a/f'end.bin.post{splits}').read_bytes()==(a/'end.bin-retained.bin').read_bytes()
    t=rows(a/'stderr','MOD37_TEMP')
    assert len(t)>0 and t.shape[1]==10
    assert np.isfinite(t).all() and (t[:,0]>t[:,1]).all()
    assert not any('MOD37_TOPO' in x for x in (a/'stderr').read_text().splitlines())
    v=t[-1]
    out['historical_O0'][n]={'identities':identities,'temporal_records':len(t),
        'last_rejected':dict(zip(['norm_cm','tolerance_cm','max_head_diff_cm','node','gwl_full_cm','gwl_half_cm','pond_diff_cm','macro_water_maxdiff_cm','volume_maxdiff_cm','dynamic_volume_maxdiff_cm'],v.tolist())),
        'native_retries_rolled_back':splits}
for mode,op in [('potential','O0'),('potential','O2'),('potential-strict','O2'),('potential-shadow','O2')]:
    key=mode+'_'+op;out['potential'][key]={}
    for n in (104,300,301,410,438):
        a=E/(mode+op)/str(n);b=D/('v'+op+'-1')/str(n)
        ids={k:same(a/k,b/k) for k in ('end.bin','end.bin-initial.bin','state.bin','flux.bin','stdout')}
        check=json.loads((a/'check.json').read_text())
        assert abs(check['residual_cm'])<=1e-9 and check['seconds']<=20
        assert 'MOD37_BIND' not in (a/'stderr').read_text()
        out['potential'][key][n]={'identities':ids,'seconds':check['seconds'],'residual_cm':check['residual_cm'],'bindings':0}
        if mode=='potential-shadow':
            t=rows(a/'stderr','MOD37_SHADOW')
            assert t.shape[1]==8 and np.isfinite(t).all()
            dt,donor,gwl,cap,stock,inc,outgoing,maximum=t.T
            margin=cap-stock-inc+outgoing
            assert np.min(margin)>0
            out['shadow_O2'][n]={'eligible_evaluations':len(t),'minimum_capacity_margin_cm':float(np.min(margin)),
                'donor_above_gwl_evaluations':int((donor>gwl).sum()),'max_donor_minus_gwl_cm':float(np.max(donor-gwl)),
                'shadow_log_sha256':sha(a/'stderr')}
Path(sys.argv[1]).write_text(json.dumps(out,indent=2)+'\n')
print('verified',sum(len(v) for v in out['potential'].values()),'completed differential windows and',len(out['historical_O0']),'neutral refusals')
