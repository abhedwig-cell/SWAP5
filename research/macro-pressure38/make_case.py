"""Manufactured independent pressure-forcing qualification, no field claim."""
from pathlib import Path
import hashlib,json,sys,copy
H=lambda b:hashlib.sha256(b).hexdigest()
SOURCE=Path(sys.argv[1]);OUT=Path(sys.argv[2])
def load(n):return json.loads((SOURCE/n).read_bytes())
def write(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
for factor in (1,2):
    target=OUT/f'grid{5*factor}'
    target.mkdir(parents=True,exist_ok=False)
    m=load('material.json');p=load('project.json')
    m['dimensions']['nodes']*=factor
    m['provenance']['reference']='MOD38 manufactured pressure-pulse, subdividing the qualified general07 material; not field data'
    m['provenance']['source_sha256']=H((SOURCE/'material.json').read_bytes())
    m['values']['rapid_drain_level_cm']=-20.0
    for name in ('layer','dz_cm','static_macropore_cm','domain_fractions','diameter_cm'):
        m[name]=[copy.deepcopy(v/factor if name in ('dz_cm','static_macropore_cm') else v) for v in m[name] for i in range(factor)]
    m['potential_bottom_nodes']=[i*factor for i in m['potential_bottom_nodes']]
    n=m['dimensions']['nodes']
    intervals=[]
    dt=0.001
    # Hold, add from below, relax, withdraw exactly the same total, relax.
    for i,flux in enumerate((0.,1.,0.,-1.,0.)):
        intervals.append(dict(t0_day=i*dt,t1_day=(i+1)*dt,top_flux_cm_day=0.,bottom_flux_cm_day=flux,net_rain_cm_day=0.,
            root_extraction_cm_day=[0.]*n,subsurface_irrigation_cm_day=[0.]*n,matrix_drainage_cm_day=[0.]*n))
    write(target/'material.json',m)
    write(target/'forcing.json',dict(schema='macro-v5-forcing/1',intervals=intervals))
    for k in ('boundary','initial'):(target/(k+'.json')).write_bytes((SOURCE/(k+'.json')).read_bytes())
    p['provenance']['reference']='MOD38 manufactured equilibrium and pressure-only bottom pulse, grid '+str(n)
    p['tile_id']=607100+n
    for k,v in p['inputs'].items():v['sha256']=H((target/v['path']).read_bytes())
    write(target/'project.json',p)
