"""Materialize exact retained original donor members in an owned source cache."""
import argparse,base64,hashlib,io,json,subprocess,tarfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];AUTH='988b46c3246e835b6f9bcd97b3f2714c56de30d2';H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir()
 from verify_scope import require_commit
 require_commit(AUTH);require_commit('5b31ca689948cc5be3031ffbfa65a0e8104785c3');path='integration/audits/evidence/SWAP431_B111_AUTHORITY.tar.gz.b64';blob=subprocess.check_output(['git','rev-parse',AUTH+':'+path],cwd=R,text=True).strip();body=subprocess.check_output(['git','cat-file','blob',blob],cwd=R);raw=base64.b64decode(body);members=[]
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz')as t:
  for name in('wofost.f90','functions.f90','MOD_meteo.f90','params.f90'):
   data=t.extractfile('SWAP/'+name).read();(a.output/name).write_bytes(data);members.append(dict(path=name,member='SWAP/'+name,sha256=H(data)))
 (a.output/'MATERIALIZATION14.json').write_text(json.dumps(dict(retained_ref=AUTH,path=path,blob=blob,blob_sha256=H(body),archive_sha256=H(raw),decoding='Exact retained Git blob -> base64 decode -> gzip tar -> exact named members',members=members),indent=2)+'\n');print('Authenticated original independent donor source members materialized')
if __name__=='__main__':main()
