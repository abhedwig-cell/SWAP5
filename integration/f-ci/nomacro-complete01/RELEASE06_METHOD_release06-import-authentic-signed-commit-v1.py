"""Import only a byte-exact upstream signed commit after cryptographic ID proof.

Fallback for a stalled Git transport. No HEAD, source, namespace or receipt is
projected. The object must hash to GitHub's exact original commit identifier.
"""
import argparse,hashlib,json,subprocess
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--repository',type=Path,required=True);p.add_argument('--api-json',type=Path,required=True);p.add_argument('--object-path',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
 q=json.loads(a.api_json.read_text(encoding='utf8'));v=q['verification'];assert v['verified'] and v['reason']=='valid';payload=v['payload'].encode();signature=v['signature'].encode();header,message=payload.split(b'\n\n',1);candidates=[]
 for sig in [signature.rstrip(b'\n'),signature]:
  for ending in [b'\n\n',b'\n']:
   body=header+b'\ngpgsig '+sig.replace(b'\n',b'\n ')+ending+message
   oid=hashlib.sha1(b'commit '+str(len(body)).encode()+b'\0'+body).hexdigest()
   if oid==q['sha']:candidates.append(body)
 assert candidates and len(set(candidates))==1,'API fields do not reproduce the authentic upstream signed object'
 body=candidates[0];oid=subprocess.check_output(['git','hash-object','-t','commit','-w','--stdin'],cwd=a.repository,input=body).decode().strip();assert oid==q['sha'];assert subprocess.check_output(['git','cat-file','commit',oid],cwd=a.repository)==body
 a.object_path.write_bytes(body);report=dict(status='EXACT_UPSTREAM_SIGNED_COMMIT_BYTES_CRYPTOGRAPHICALLY_VERIFIED_AND_IMPORTED',actual_original_commit=oid,sha256=hashlib.sha256(body).hexdigest(),bytes=len(body),official_verification_valid=True,tree=q['tree']['sha'],parents=[r['sha'] for r in q['parents']],HEAD_or_namespace_projected=False,source_or_receipt_rebound=False)
 a.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8');print(json.dumps(report))
if __name__=='__main__':main()
