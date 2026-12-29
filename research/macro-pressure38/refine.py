"""Prespecified 2x and 4x subdivision of every forcing interval."""
from pathlib import Path
import json,sys,hashlib,copy
H=lambda b:hashlib.sha256(b).hexdigest()
source=Path(sys.argv[1]);target=Path(sys.argv[2]);target.mkdir(exist_ok=False)
f=json.loads((source/'forcing.json').read_bytes());p=json.loads((source/'project.json').read_bytes())
k=int(sys.argv[3]);out=[]
for row in f['intervals']:
    for i in range(k):
        q=copy.deepcopy(row)
        a,b=row['t0_day'],row['t1_day']
        q['t0_day']=a+(b-a)*i/k
        q['t1_day']=b if i==k-1 else a+(b-a)*(i+1)/k
        out.append(q)
f['intervals']=out
(target/'forcing.json').write_text(json.dumps(f,indent=2)+'\n')
for name in ['material','boundary','initial']:(target/(name+'.json')).write_bytes((source/(name+'.json')).read_bytes())
p['provenance']['reference']+='; all intervals subdivided by '+str(k)
p['inputs']['forcing']['sha256']=H((target/'forcing.json').read_bytes())
(target/'project.json').write_text(json.dumps(p,indent=2)+'\n')
