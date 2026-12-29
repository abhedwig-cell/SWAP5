"""Reconstruct the accepted429-field inventory and retain exact original sources.

The output is source evidence, never automatic permission to remove a field.
"""
import argparse,base64,hashlib,io,json,subprocess,sys,tarfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
from private_process_state10 import OWNERS,transform
AUTH='988b46c3246e835b6f9bcd97b3f2714c56de30d2'
AUTH_PATH='integration/audits/evidence/SWAP431_B111_AUTHORITY.tar.gz.b64'
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.cache.mkdir(parents=True,exist_ok=False)
 blob=subprocess.check_output(['git','rev-parse',AUTH+':'+AUTH_PATH],cwd=R,text=True).strip();body=subprocess.check_output(['git','cat-file','blob',blob],cwd=R);raw=base64.b64decode(body);rows=[];members=[]
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz')as t:
  for filename,module in OWNERS:
   member='SWAP/'+filename+'.f90';data=t.extractfile(member).read();path=a.cache/(filename+'.f90');path.write_bytes(data);source=data.decode('cp1252').replace('\r\n','\n');_,row=transform(source,module,filename);row['source_member']=member;row['original_source_sha256']=H(data);row['original_source_LF_sha256']=H(source.encode('cp1252'));rows.append(row);members.append(dict(member=member,sha256=H(data),materialized_path=str(path.resolve())))
 provenance=dict(retained_ref=AUTH,path=AUTH_PATH,blob=blob,blob_sha256=H(body),archive_sha256=H(raw),recipe='Exact retained Git blob -> base64 decode -> gzip tar -> exact named member bytes',members=members);(a.cache/'MATERIALIZATION14.json').write_text(json.dumps(provenance,indent=2)+'\n')
 count=sum(len(r['fields'])for r in rows);heaps=sum(f['allocatable']for r in rows for f in r['fields']);assert count==429 and heaps==21,(count,heaps)
 result=dict(status='AUTHENTICATED_COMPLETE_ORIGINAL_INVENTORY_NOT_COMPACT_QUALIFICATION',canonical_source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),source_authority=provenance,owners=rows,fields=count,heap_slots=heaps,classification_complete=False,compact_implementation=False,compiler_calls=0,model_calls=0)
 a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(status=result['status'],owners=len(rows),fields=count,heaps=heaps)))
if __name__=='__main__':main()
