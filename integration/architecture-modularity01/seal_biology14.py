"""Exact optional biology source inverse; no physical admission implied."""
import argparse,difflib,hashlib,json,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
BASE='2dfc7795026ed71a220659a8d79c18513eedaf1d'
FILES={'src/adapter/mod_fmr_project_sources.f90','tools/solute/run_water.py'}
NEW={'src/adapter/mod_fmr_macro_biology14_application.f90','app/hybrid_water/macro_biology14.f90','app/hybrid_water/macro_biology14.py','app/hybrid_water/macro_biology14_build.py','app/hybrid_water/biology_native14.py','.github/workflows/architecture-biology-macro-seasons14.yml','.github/workflows/architecture-biology-readback14.yml'}
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--implementation',required=True);a=p.parse_args();ref=a.implementation;assert len(ref)==40
 def read(ref,path):return subprocess.check_output(['git','show',ref+':'+path],cwd=R)
 record=dict(base=BASE,implementation=ref,files={})
 for path in sorted(FILES):
  old=read(BASE,path);new=read(ref,path);before=old.decode().splitlines(keepends=True);after=new.decode().splitlines(keepends=True);edits=[]
  for tag,i,j,k,l in difflib.SequenceMatcher(a=before,b=after,autojunk=False).get_opcodes():
   if tag!='equal':edits.append(dict(new_start=k,new_end=l,new=''.join(after[k:l]),old=''.join(before[i:j])))
  record['files'][path]=dict(old_sha256=H(old),new_sha256=H(new),inverse_splices=edits)
 record['new_files']={n:H(read(ref,n))for n in sorted(NEW)}
 (P/'BIOLOGY_RUNTIME_INVERSE14.json').write_text(json.dumps(record,indent=2)+'\n')
if __name__=='__main__':main()
