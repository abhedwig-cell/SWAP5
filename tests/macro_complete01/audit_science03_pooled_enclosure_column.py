"""Independent bottom-cell and aggregate reference from actual native input bytes."""
import json,struct,sys,time
from pathlib import Path
import mpmath as mp
from audit_science03_pooled_reference import Oracle,RAW as REF
from audit_science03_pooled_stock_native import parse
from run_science03_pooled_geometry_integral import quad
from run_science03 import command,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'pooled-enclosure-column'
def load(p):return json.loads(Path(p).read_text())
def child(day):
    mp.mp.dps=50
    native=load(RAW/'O0-result.json');payload=Path(native['input']).read_bytes();assert sha(native['input'])==native['input_sha256']
    parsed=parse(payload);assert parsed['domains']==parsed['nodes']==2
    source=load(REF/'O0-result.json');o=Oracle(source['runs']['calibrated-8']['stdout'])
    # Independent byte decoding binds the actual bottom-cell reference volume.
    nd=n=2;offset=7+nd+5*nd*n+n+5+1+2*n
    matrix=struct.unpack_from('<2d',payload,offset*8);o.cfg[8]=mp.mpf(matrix[1])
    original=[]
    for f in parsed['frames']:
        v=f['time'];original.append(dict(node=f['node'],t0=mp.mpf(v[0]),t1=mp.mpf(v[1]),th0=mp.mpf(v[2]),th1=mp.mpf(v[3]),
            **{name:[mp.mpf(x) for x in f[key]] for name,key in (('c0','capacity_begin'),('c1','capacity_end'),('w0','water_begin'),('w1','water_end'))}))
    groups=[original[i:i+2] for i in range(0,len(original),2)]
    # The existing independent scalar oracle expects selected-cell0 and a
    # below-capacity term in slot1. For the actual bottom cell that term is
    # identically zero. Retain the original upper cell in the domain-W sum.
    # This is an algebraic input view, not a model grid or source alteration.
    o.groups=[]
    for upper,bottom in groups:
        zero=dict(bottom,**{name:[mp.mpf(0)]*2 for name in ('c0','c1','w0','w1')})
        o.groups.append([bottom,zero,upper])
    value,error=o.full(mp.mpf(day))
    print(json.dumps(dict(node=2,day=day,value=str(value),estimated_error=str(error),work=o.work,seconds=time.monotonic()-o.started,
        input_sha256=native['input_sha256'],matrix_reference=matrix[1],formal_interval_proof=False)))
def run():
    mp.mp.dps=90;oracles={}
    for day in (2,4):
        trial=command([sys.executable,'-B',Path(__file__).resolve(),'child',str(day)],RAW)
        p=RAW/f'node2-oracle-{day}.json';p.write_text(json.dumps(trial,indent=2)+'\n')
        assert trial['returncode']==0 and trial['seconds']<20,trial
        oracles[day]=json.loads(trial['stdout'])
    variants={};checks=[]
    for opt in ('O0','O2'):
        r=load(RAW/f'{opt}-result.json');variants[opt]=r
        assert r['trial']['stdout']==r['cold']['stdout'] and r['trial']['returncode']==r['cold']['returncode']==0
        for line in r['trial']['stdout'].splitlines():
            t=line.split()
            if t[0]=='COLUMN_CELL':
                day,node=map(int,t[1:3]);value=mp.mpf(float(t[3]));error=mp.mpf(float(t[4]))
                if node==1:truth=mp.mpf(json.loads(load(REF/f'oracle-calibrated-{day}.json')['stdout'])['value'])
                else:truth=mp.mpf(oracles[day]['value'])
                assert abs(value-truth)<=error and t[-1]=='T' and int(t[6])<=20000
                checks.append(dict(opt=opt,node=node,day=day,error=str(abs(value-truth)),allowance=str(error),paid=int(t[6])))
            elif t[0]=='COLUMN_REFERENCE':
                day,paid,status=map(int,t[1:4]);value,error=map(quad,t[4:6])
                first=mp.mpf(json.loads(load(REF/f'oracle-calibrated-{day}.json')['stdout'])['value']);second=mp.mpf(oracles[day]['value'])
                assert abs(value-first-second)<=error and paid<=20000 and status==1 and t[-1]=='T'
    assert variants['O0']['trial']['stdout']==variants['O2']['trial']['stdout']
    result=dict(status='SELECTED_TWO_CELL_NATIVE_REFERENCE_ONE_PAID_BUDGET_AND_INDEPENDENT_ORACLE_PASS_O0_O2',variants=variants,checks=checks,node2_oracles=oracles,
        observer='Sum of two volumetric theoretical references, not an actual water-balance result or accepted physical trajectory.',
        whole_coupled_exchange_qualified=False,production_changed=False,original_model_periods_launched=0,full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':
    if len(sys.argv)>1:child(int(sys.argv[2]))
    else:run()
