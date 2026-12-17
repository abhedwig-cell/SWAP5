"""Bound authentic retained crop components to an explicit verification composition."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
from prepare_normalized_case13 import prepare_case
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
from macro_biology14 import prepare
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir();root=a.output/'water';prepare_case(root);ref=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();rows=[]
 for mode,name in [('wofost','reference/swap-4.3.1/projects/4.salinitystress-04dS/fontane.crp'),('tsum','reference/swap-4.3.1/projects/1.hupselbrook/maize.crp')]:
  blob=subprocess.check_output(['git','rev-parse',ref+':'+name],cwd=R,text=True).strip();raw=subprocess.check_output(['git','cat-file','blob',blob],cwd=R);source=root/('biology-'+mode+'.crp');source.write_bytes(raw)
  d=dict(schema='macro-v5-biology-season/1',profile='classic-WOFOST-Andelst-DVS-roots'if mode=='wofost'else'fixed-IDEV2-Andelst-DVS-roots',provenance=dict(role='manufactured-verification',reference='Authentic retained crop physiology component with registered Andelst soil/weather and explicit DVS-root/no-oxygen policy; not an authentic whole coupled field.'),water_season=dict(path='season.json',sha256=H((root/'season.json').read_bytes())),biology_source=dict(path=source.name,sha256=H(raw)),root_policy='registered-Andelst-DVS-root-Feddes-no-oxygen',first_crop_calendar_extension_days=41 if mode=='wofost'else 0,maximum_caller_interval_days=.001 if mode=='wofost'else .002);f=root/(mode+'.json');f.write_text(json.dumps(d,indent=2)+'\n');q=prepare(f);assert q['complete_days']==481 and q['mode14']==(1 if mode=='wofost'else 2);rows.append(dict(mode=mode,retained_ref=ref,path=name,blob=blob,sha256=H(raw),decoding='Exact retained Git blob bytes',manifest_sha256=H(f.read_bytes())))
 (a.output/'MATERIALIZATION14.json').write_text(json.dumps(rows,indent=2)+'\n');print('Prepared explicit WOFOST/TSUM component compositions,481 days each')
if __name__=='__main__':main()
