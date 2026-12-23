"""One immutable original source window; no manufactured crop or parameter search."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import importlib.util
_spec=importlib.util.spec_from_file_location('project08_original',ROOT/'tests/macro_project08/qualify.py');_module=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_module);original=_module.original
from macro_material_general07 import document_from_packet
from macro_v5_mapping import ENVELOPE
from macro_project import prepare_project
H=lambda b:hashlib.sha256(b).hexdigest()

def fixture(out):
 out=Path(out);out.mkdir(parents=True,exist_ok=False);e=json.loads(ENVELOPE.read_text());source=out/'original';source.mkdir();env=dict(os.environ)
 if env.get('GITHUB_ACTIONS')=='true':
  env.pop('GIT_NO_LAZY_FETCH',None)
  q=subprocess.run(['git','cat-file','-e',e['source_commit']+'^{commit}'],cwd=ROOT,env={**env,'GIT_NO_LAZY_FETCH':'1'},capture_output=True)
  if q.returncode:subprocess.run(['git','fetch','--filter=blob:none','--depth=1','origin',e['source_commit']],cwd=ROOT,env=env,capture_output=True,check=True,timeout=60)
 else:env['GIT_NO_LAZY_FETCH']='1'
 for name,h in e['original_inputs'].items():
  b=subprocess.check_output(['git','cat-file','blob',e['source_commit']+':'+e['source_directory']+name],cwd=ROOT,env=env);assert H(b)==h
  p=source/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 read=original();body=read('evidence/material001-O0/original50701.bin');document=document_from_packet(body,'Original source-bound Andelst50701; General07 raw '+H(body));(out/'material.json').write_text(json.dumps(document,indent=2))
 inputs={'material':'material.json','crop':'original/wintcer1.crp','soil_controls':'original/swap.swp','bottom':'original/swap.bbc','drainage':'original/swap.dra','weather':'original/andelst_meteo.998','rain1':'original/andelst_rain.998','rain2':'original/andelst_rain.999'}
 d=dict(schema='macro-v5-crop-project/1',profile='original-fixed-IDEV1-water-first-window',provenance=dict(role='source-transfer',reference='Original Andelst source water projection, no heat or solute; first source window only'),inputs={k:dict(path=n,sha256=H((out/n).read_bytes()))for k,n in inputs.items()},interval_ends_day=[.001,.002]);(out/'project.json').write_text(json.dumps(d,indent=2))
 reference=out/'reference';prepare_project(source,reference)
 return out/'project.json',reference/'native-input'
