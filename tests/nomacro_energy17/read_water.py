"""Read raw numerical closure outputs independently, without a compiler."""
import argparse,hashlib,json,math,zipfile
from decimal import Decimal as D,localcontext
from pathlib import Path
def read(path,opt):
    cases=[]
    def add(name,**changes):
        q=dict(dt=1.,pde=[0.]*4,dz=[1.]*4,w0=[.25]*4,w1=[.25]*4,v0=0.,v1=0.,inlet=0.,evap=0.,out=0.,top=0.,shape=False);q.update(changes);cases.append((name,q))
    add('closed');add('pond-store',v0=.2,v1=.21,inlet=.01);add('local-cancellation',pde=[1e-12,-1e-12,0.,0.]);add('column-only',pde=[2e-15]*4);add('pond-loss',inlet=.01);add('wrong-shape',shape=True);add('nan-dt',dt=float('nan'));add('negative-water',w0=[-.01]*4);add('zero-dt',dt=0.);add('retry-closed')
    with zipfile.ZipFile(path) as z:raw=z.read('qualification/water/water-policy-'+opt+'/run.stdout')
    rows=iter(raw.decode().splitlines());observations=[]
    with localcontext() as ctx:
        ctx.prec=100;ex=D.from_float
        for i,(name,c) in enumerate(cases):
            h=next(rows).split();assert h[:2]==['CASE',str(i)];evaluated=h[2]=='T';closed=h[3]=='T'
            assert evaluated==(not c['shape'] and math.isfinite(c['dt']) and c['dt']>0 and min(c['w0'])>=0)
            expected_closed=False
            if evaluated:
                actual=[list(map(D,next(rows).split())) for _ in range(3)]
                residual=[ex(c['dt'])*ex(x) for x in c['pde']]
                limits=[D('.25')*min(D('1e-10'),128*ex(2**-52)*ex(dz)*(ex(a)+ex(b))) for dz,a,b in zip(c['dz'],c['w0'],c['w1'])]
                pond=ex(c['v1'])-ex(c['v0'])+ex(c['evap'])-ex(c['inlet'])+ex(c['out'])-ex(c['top'])
                scale=max(ex(2**-1022),sum(map(ex,[c['v0'],c['v1'],c['inlet'],c['evap'],c['out'],abs(c['top'])]),D(0)))
                pl=D('.25')*min(D('1e-10'),128*ex(2**-52)*scale)
                expected=[residual,limits,[sum(residual,D(0)),limits[0],pond,pl]]
                for a,b in zip(actual,expected):assert len(a)==len(b) and all(abs(x-y)<=max(D('1e-360'),D('1e-33')*abs(y)) for x,y in zip(a,b))
                expected_closed=all(abs(x)<=y for x,y in zip(residual,limits)) and abs(sum(residual,D(0)))<=limits[0] and abs(pond)<=pl
            assert closed==expected_closed
            observations.append(dict(name=name,evaluated=evaluated,closed=closed))
        assert next(rows,None) is None
    return dict(artifact=int(path.stem),raw_stdout_sha256=hashlib.sha256(raw).hexdigest(),observations=observations,precision=100,compiler_executions=0,model_executions=0)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);a=p.parse_args();rows=[]
    for aid,opt in [(16130449468,'O0'),(16131701520,'O2'),(16130878613,'O0'),(16132180977,'O2')]:rows.append(read(a.directory/f'{aid}.zip',opt))
    q=dict(status='INDEPENDENT_ORIGINAL_FOUR_HOST_RAW_WATER_LIMITS_PASS',reports=rows,reader_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),excluded_pair_actual_selections=0)
    (a.directory/'READ_WATER_FOUR_HOST.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'])
