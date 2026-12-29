"""Materialize exact registered original Git inputs under authenticated envelope hashes."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2]
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir();sys.path.insert(0,str(R/'app/hybrid_water'));from macro_v5_mapping import ENVELOPE
 expected=json.loads(ENVELOPE.read_text())['original_inputs'];ref=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();prefix='reference/swap-4.3.1/projects/3.macroporeflow/';records=[]
 for name,digest in sorted(expected.items()):
  path=prefix+name;blob=subprocess.check_output(['git','rev-parse',ref+':'+path],cwd=R,text=True).strip();raw=subprocess.check_output(['git','cat-file','blob',blob],cwd=R);body=raw;recipe='Exact Git blob bytes'
  if hashlib.sha256(body).hexdigest()!=digest:body=raw.replace(b'\n',b'\r\n');recipe='Git LF to CRLF, authenticated original input SHA256'
  assert hashlib.sha256(body).hexdigest()==digest,name;f=a.output/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(body);records.append(dict(ref=ref,path=path,blob=blob,sha256=digest,recipe=recipe))
 (a.output.parent/'MATERIALIZATION12.json').write_text(json.dumps(records,indent=2)+'\n');print('Authenticated original files',len(records))
if __name__=='__main__':main()
