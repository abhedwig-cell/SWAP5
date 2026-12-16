"""Pure exact inverse for the optional boundary insertion; no old owner invocation."""
import json,subprocess,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def inverse(raw):
 d=json.loads((Path(__file__).parent/'SOURCE_DERIVATION_V1.json').read_bytes());s=raw.decode().replace('\r\n','\n')
 for row in reversed(d['replacements']):
  assert s.count(row['after'])==1
  s=s.replace(row['after'],row['before'])
 out=s.encode();assert hashlib.sha256(out).hexdigest()==d['baseline_sha256']
 assert out==subprocess.check_output(['git','show',d['base']+':'+d['path']],cwd=ROOT)
 return out
