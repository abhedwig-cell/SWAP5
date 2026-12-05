"""Independent local Darcy formula/finite-difference checks, no water trajectory."""
import argparse,json,subprocess
from pathlib import Path
from run import ROOT,FC,command,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--opt',choices=['O0','O2'],required=True)
 for key in ('build-dir','result-dir'):p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();build=a.build_dir.resolve();out=a.result_dir.resolve();build.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
 flags=['-'+a.opt,'-std=f2008','-ffree-line-length-none','-I'+str(build),'-J'+str(build)]
 if a.opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
 sources=['src/process/macropore/mod_ppa_wu05a6_sorptivity_rate.f90','src/process/macropore/mod_ppa_wu05a6_unsat_absorption_rate.f90','tests/macro_core/manual_darcy_case.f90']
 r=dict(scope='Manufactured fixed-contact two-cell rate verification: formula, source-cutoff negative, two-scale local derivative FD, sorption max and incompatible smoothing refusal. No model step/field equivalence.',optimization=a.opt,compiler_sha256=sha(FC),source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),compile=[],complete=False)
 def persist():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
 objects=[]
 for i,label in enumerate(sources):
  source=ROOT/label;snapshot=build/source.name;snapshot.write_bytes(source.read_bytes());obj=build/(str(i)+'.o')
  c=command([FC,*flags,'-c',snapshot,'-o',obj],build,20);r['compile'].append(dict(source=label,source_sha256=sha(snapshot),snapshot=str(snapshot),command=c));persist();assert c['returncode']==0,c;objects.append(obj)
 exe=build/'manual.exe';r['link']=command([FC,*flags,*objects,'-o',exe],build,20);persist();assert r['link']['returncode']==0
 r['run']=command([exe,out/'point-rows.bin'],out,20);persist();assert r['run']['returncode']==0,r['run']
 r.update(complete=True,point_rows_sha256=sha(out/'point-rows.bin'));persist();print(a.opt,r['run']['stdout'].strip())
if __name__=='__main__':main()
