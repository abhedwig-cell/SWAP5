"""Explicit software AGE/GW-CDE fixtures, retaining original input provenance."""
from pathlib import Path
import argparse,hashlib,json,re,subprocess
R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()

def create(base,chemical,output):
 assert not output.exists();output.mkdir()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 water=json.loads((base/'SOURCE.json').read_bytes());chem=json.loads((chemical/'SOURCE.json').read_bytes());rows=[]
 parents=['closed-constant-explicit-mean1','closed-numerical-explicit-mean3','groundwater-implicit-numerical-mean2','groundwater-explicit-numerical-mean5']
 def assign(text,key,value):
  pattern=r'(?mi)^(\s*'+key+r'\s*=\s*)[^!\r\n]+'
  text,n=re.subn(pattern,lambda m:m[1]+str(value)+' ',text);assert n==1,key;return text
 for index,parent in enumerate(parents):
  source=next(v for v in water['rows'] if v['name']==parent)
  for kind in (['age'] if parent.startswith('closed') else ['age','conservative-cde','reactive-cde']):
   if kind=='age' and parent=='groundwater-implicit-numerical-mean2':continue
   name=parent+'-'+kind;target=output/name;target.mkdir();before={}
   for name_,digest in source['inventory'].items():
    raw=(base/parent/name_).read_bytes();assert H(raw)==digest
    dest=target/name_;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw);before[name_]=digest
   path=target/'swap.swp';text=path.read_text(encoding='cp1252');text=assign(text,'SWSOLU',2 if kind=='age' else 1)
   parameters={};initial=None
   if kind=='age':
    initial=0 if index%2==0 else 100
    parameters=dict(SWBR='0',DDIF='0.0',LDIS='10.0 10.0 10.0 10.0 10.0')
    text+='\n* Controlled software AGE profile; no historical field calibration\nAGEMLTB =\n 0.0 '+str(float(initial))+'\n -300.0 '+str(float(initial))+'\n* End of table\n'
   else:
    donor=next(v for v in chem['rows'] if v['name']=='closed-constant-implicit-mean4-'+kind)
    parameters=dict(donor['transferred_original_chemical_scalars']);parameters.update(donor['controlled_reactive_scalars'])
    text+='\n* Controlled software chemical profile; no historical field calibration\nCMLTB =\n 0.0 0.001\n -300.0 0.001\n* End of table\n'
   for key,value in parameters.items():
    assert not re.search(r'(?mi)^\s*'+key+r'\s*=',text),key
    text+='\n'+key+' = '+value+'\n'
   path.write_bytes(text.encode('cp1252'))
   rows.append(dict(name=name,parent=parent,kind=kind,controlled_initial_age_days=initial,transferred_parameters=parameters,base_inventory=before,inventory={p.relative_to(target).as_posix():H(p.read_bytes()) for p in target.rglob('*') if p.is_file()},historical_field_case=False))
 report=dict(status='LABELLED_PROCESS57_SOFTWARE_INPUTS_NOT_RUNTIME_QUALIFIED',actual_factory=head,water_manifest_sha256=H((base/'SOURCE.json').read_bytes()),chemical_manifest_sha256=H((chemical/'SOURCE.json').read_bytes()),original_AGE_profile_value_precedent='tests/nomacro_scheduled_subsurface/age_reference.py uses0 and100 days; values are controlled software inputs, not observations',rows=rows,model_executions=0,excluded_tillage9_model_periods=0)
 (output/'SOURCE.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8');return report

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--chemical-base',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(create(a.base,a.chemical_base,a.output)['status'])
