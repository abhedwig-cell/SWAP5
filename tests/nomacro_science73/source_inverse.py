"""Pure strict reverse-byte helper, never an old source owner or HEAD projection."""
import json
from pathlib import Path
from tests.nomacro_science71.git_bytes import H
ROOT=Path(__file__).resolve().parents[2]
def inverse(path,body,derivation=None):
 if derivation is None:derivation=json.loads((ROOT/'tests/nomacro_science73/SOURCE_DERIVATION_V1.json').read_bytes())
 row=derivation['files'][path];assert H(body)==row['actual_sha256']
 value=bytearray(body)
 for edit in reversed(row['replacements']):
  start,end=edit['actual_start'],edit['actual_end'];assert value[start:end]==edit['after'].encode()
  value[start:end]=edit['before'].encode()
 result=bytes(value);assert H(result)==row['baseline_sha256'];return result
