"""Read exact retained E26 byte-parts and original identities; no models."""
import hashlib,io,json,subprocess,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2]
DATA='74021602367e88d10f931eb6d0c9d34cdbd46e4c';INDEX='integration/nomacro-energy26/RAW/ENERGY26_RAW_V1.zip.parts.json'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(path):return subprocess.check_output(['git','cat-file','blob',DATA+':'+path],cwd=R)
def original():
 index=json.loads(git(INDEX));parts=[]
 for row in index['parts']:
  b=git(row['path']);assert len(b)==row['bytes'] and H(b)==row['sha256'];parts.append(b)
 body=b''.join(parts);assert len(body)==index['bytes'] and H(body)==index['sha256'];z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
 return z,index
