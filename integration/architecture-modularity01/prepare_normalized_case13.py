"""Authenticated original sources -> explicit normalized seasonal manifest."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
from macro_v5_mapping import ENVELOPE
from macro_project import prepare_project
from macro_material_general07 import document_from_packet
from macro_season13 import prepare
H=lambda b:hashlib.sha256(b).hexdigest()

def prepare_case(out):
 out=Path(out);out.mkdir();original=out/'original';original.mkdir();e=json.loads(ENVELOPE.read_text());ref=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();rows=[]
 for name,digest in e['original_inputs'].items():
  path='reference/swap-4.3.1/projects/3.macroporeflow/'+name;blob=subprocess.check_output(['git','rev-parse',ref+':'+path],cwd=R,text=True).strip();raw=subprocess.check_output(['git','cat-file','blob',blob],cwd=R);body=raw;recipe='Exact Git blob'
  if H(body)!=digest:body=raw.replace(b'\n',b'\r\n');recipe='Git LF -> CRLF, authenticated original input SHA256'
  assert H(body)==digest;target=original/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body);rows.append(dict(ref=ref,path=path,blob=blob,sha256=digest,recipe=recipe))
 strict=out/'strict-reference-input';prepare_project(original,strict);body=(strict/'native-input/material.bin').read_bytes();doc=document_from_packet(body,'Original source-bound Andelst50701; General07 raw '+H(body));(out/'material.json').write_text(json.dumps(doc,indent=2))
 projects=[]
 for i in (1,2):
  names=dict(material='material.json',crop='original/wintcer'+str(i)+'.crp',soil_controls='original/swap.swp',bottom='original/swap.bbc',drainage='original/swap.dra',weather='original/andelst_meteo.998',rain1='original/andelst_rain.998',rain2='original/andelst_rain.999')
  d=dict(schema='macro-v5-crop-project/1',profile='original-fixed-IDEV1-water-first-window',provenance=dict(role='source-transfer',reference='Original Andelst source water projection, no heat or solute; first source window only'),inputs={k:dict(path=n,sha256=H((out/n).read_bytes()))for k,n in names.items()},interval_ends_day=[.001,.002]);path=out/('crop'+str(i)+'.json');path.write_text(json.dumps(d,indent=2));projects.append(dict(path=path.name,sha256=H(path.read_bytes())))
 d=dict(schema='macro-v5-crop-season/1',profile='source-bound-IDEV1-water-seasons',provenance=dict(role='source-transfer',reference='Original registered Andelst normalized material and two original prescribed IDEV1 crop seasons; water only'),crop_projects=projects,weather_files={str(year):dict(path='original/andelst_meteo.'+str(year)[-3:],sha256=H((original/('andelst_meteo.'+str(year)[-3:])).read_bytes())) for year in (1998,1999)})
 path=out/'season.json';path.write_text(json.dumps(d,indent=2));data=prepare(path);assert data['complete_days']==481 and len(data['calendar'])==2
 (out/'MATERIALIZATION13.json').write_text(json.dumps(dict(original_sources=rows,original_material_sha256=H(body),normalized_material_id=data['material']['material_id'],normalized_manifest_sha256=H(path.read_bytes()),no_model_execution=True),indent=2)+'\n')
 print('Authenticated normalized seasonal input',data['complete_days'],data['material']['material_id']);return path

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();prepare_case(a.output)
