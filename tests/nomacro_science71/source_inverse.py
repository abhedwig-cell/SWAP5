"""Pure explicit-port inverses, never execute a closed predecessor owner."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]

def inverse(path,raw):
    d=json.loads((Path(__file__).parent/'SOURCE_DERIVATION_V1.json').read_bytes())
    row=d['files'][path];s=raw.decode().replace('\r\n','\n')
    for edit in reversed(row['replacements']):
        assert s.count(edit['after'])==1
        s=s.replace(edit['after'],edit['before'])
    out=s.encode();assert hashlib.sha256(out).hexdigest()==row['baseline_sha256']
    assert out==subprocess.check_output(['git','show',d['baseline']+':'+path],cwd=ROOT)
    return out
