"""Reissue an unchanged *same-build* public capsule from a retained accepted prefix.
No cross-build rebinding or experimental state mixing is allowed."""
from pathlib import Path
import sys,json,zipfile,hashlib
from run40 import project
H=lambda b:hashlib.sha256(b).hexdigest()
bundle,run,output=map(lambda s:Path(s).resolve(),sys.argv[1:4]);day=int(sys.argv[4]);meta,exe=project.verify_bundle(bundle)
with zipfile.ZipFile(run/'latest-accepted.zip')as z:r=json.loads(z.read('record.json'))
assert r['binding']==meta['binding'] and 0<day<=r['day']
r['rows']=r['rows'][:day];r['day']=day;r['total_in_cm']=0.0;r['total_out_cm']=0.0
# Match the original host's sequential arithmetic, not Python 3.12 compensated sum.
for row in r['rows']:
 r['total_in_cm']+=row['in_cm'];r['total_out_cm']+=row['out_cm']
native=run/f'day-{day:04d}'/'native.bin';assert H(native.read_bytes())==r['rows'][-1]['native_sha256']
project.checkpoint(output,native,r)
