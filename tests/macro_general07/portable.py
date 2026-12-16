"""Preselected Ubuntu material/inventory and bounded physical handoff, no full periods."""
import argparse,json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();work=a.root.resolve();work.mkdir(parents=True,exist_ok=False);ev=work/'macro-general07-evidence';ev.mkdir();build=work/('macro-general07-'+a.opt);build.mkdir()
r=dict(scope='Preselected explicit material seam, independent inventory and short manufactured handoff; bounded existing-public preservation. Not second field validation.',source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),optimization=a.opt,commands=[],complete=False)
def persist():(work/'PORTABLE.json').write_text(json.dumps(r,indent=2)+'\n')
def run(label,args):
 q=subprocess.run([sys.executable,'-B',*map(str,args)],cwd=ROOT,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},capture_output=True);(work/(label+'.stdout')).write_bytes(q.stdout);(work/(label+'.stderr')).write_bytes(q.stderr);r['commands'].append(dict(label=label,returncode=q.returncode));persist();assert q.returncode==0,(label,q.stderr.decode(errors='replace')[-2500:])
run('inventory',['tests/macro_general07/qualify.py','--output',ev/'inventory'])
run('material',['tests/macro_general07/material_qualification.py','--build',build/'material001','--output',ev/('material001-'+a.opt),'--opt',a.opt])
run('material-read',['tests/macro_general07/audit_material.py','--result',ev/('material001-'+a.opt),'--output',ev/('material-audit003-'+a.opt)])
run('public',['tests/macro_general07/public_preservation.py','--root',work,'--opt',a.opt])
run('handoff',['tests/macro_general07/handoff.py','--public-build',build/'public001/native-build/BUILD.json','--material',ev/('material001-'+a.opt)/'manufactured50702.bin','--build',build/'handoff004','--output',ev/('handoff004-'+a.opt)])
r.update(complete=True,material_normalization_qualified=True,inventory_original_bytes_read=True,public_default_preserved=True,manufactured_hot_cold_qualified=True,public_general_project_ready=False,second_field_qualified=False);persist();print(json.dumps(r))
