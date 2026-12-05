"""Exact old build-generator identity across one runtime receipt enrichment."""
from pathlib import Path
import hashlib
OLD=b"validate_mean7((current.directory/'macro.bin').read_bytes(),budget,self.project)"
NEW=b"validate_mean7((current.directory/'macro.bin').read_bytes(),{**budget,**solute_budget},self.project)"


def compatible_source_file(name,digest,project):
 if name!='daily_host.py':return False
 from mean7_dispatch61 import enabled
 if not enabled(project):return False
 raw=Path(__file__).with_name(name).read_bytes()
 if raw.count(NEW)!=1 or OLD in raw:return False
 old=raw.replace(NEW,OLD,1)
 # The complete source must invert exactly, including its original EOL bytes.
 return hashlib.sha256(old).hexdigest()==digest
