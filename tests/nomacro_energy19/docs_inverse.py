"""Exact post-science documentation-only prefix inverse, no model replay."""
import difflib,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='bdd2eb5179b67fb511989d2b2fbab91e099b26d9';H=lambda b:hashlib.sha256(b).hexdigest()
def prepare():
    files={}
    for path in ('docs/status-a/CURRENT_STATUS.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md'):
        old=subprocess.check_output(['git','cat-file','blob',BASE+':'+path],cwd=ROOT);new=(ROOT/path).read_bytes().replace(b'\r\n',b'\n');a=old.decode().splitlines(keepends=True);b=new.decode().splitlines(keepends=True);edits=[]
        title,tail=old.decode().split('\n\n',1);assert new.decode().startswith(title+'\n\n') and new.decode().endswith(tail)
        for tag,i,j,k,l in difflib.SequenceMatcher(a=a,b=b,autojunk=False).get_opcodes():
            if tag!='equal':edits.append(dict(old_start=i,old_end=j,new_start=k,new_end=l,old=''.join(a[i:j]),new=''.join(b[k:l])))
        files[path]=dict(original_sha256=H(old),target_sha256=H(new),edits=edits)
    (ROOT/'integration/nomacro-energy19/DOC_SOURCE_INVERSES_V1.json').write_text(json.dumps(dict(baseline=BASE,files=files),indent=2)+'\n',encoding='utf8')
if __name__=='__main__':prepare()
