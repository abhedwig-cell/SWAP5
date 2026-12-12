"""Labelled thermal mean7 fixtures; retain all parent inputs and original tables."""
from pathlib import Path
import argparse,hashlib,json,re,subprocess
R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for n in ('prior-water','prior-constituents','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 assert not a.output.exists();a.output.mkdir()
 manifests={};parents=[]
 for kind,root in [('water',a.prior_water),('constituents',a.prior_constituents)]:
  raw=(root/'INPUTS.json').read_bytes();q=json.loads(raw);manifests[kind]=H(raw)
  for item in q['cases']:
   if kind=='water' and item['name'] not in ('ordinary','log81'):continue
   parents.append((root,item,'water' if kind=='water' else item['kind']))
 assert len(parents)==8
 report=dict(status='RUNNING_LABELLED_THERMAL_MEAN7_INPUT_FACTORY',actual_factory_source=head,actual_parent_canonical='b49a8b625dc8ab253fcec9369ceaba0695f602cd',actual_parent_admission='75bab1079ac192956046d0dbc83c577f60726cec',parent_manifest_sha256=manifests,parent_inputs_rewritten=False,historical_field_calibration=False,positive_GAMPAR_role='Explicit synthetic software sensitivity0.05 per degree C within original accepted0..0.5; not historical calibration',cases=[],compiler_executions=0,model_executions=0,excluded_tillage9_model_or_negative_selections=0)
 for root,item,kind in parents:
  oldroot=root/item['name'];inventory=item['input_inventory'];assert all(H((oldroot/n).read_bytes())==pin for n,pin in inventory.items())
  for route,selector in [('analytical',1),('numerical',2)]:
   name=kind+'-'+('log81' if item['log81'] else 'ordinary')+'-'+route;target=a.output/name;target.mkdir();changes={'SWHEA':1,'SWCALT':selector}
   if kind=='reactive-cde':changes['GAMPAR']=0.05
   for filename,pin in inventory.items():
    assert Path(filename).name==filename and not (oldroot/filename).is_symlink();raw=(oldroot/filename).read_bytes();assert H(raw)==pin
    if filename=='swap.swp':
     text=raw.decode('cp1252')
     for key,value in changes.items():
      text,count=re.subn(r'(?m)^([ \t]*'+key+r'[ \t]*=[ \t]*)[^!\r\n]+',lambda m:m[1]+str(value)+' ',text);assert count==1,(name,key,count)
     raw=text.encode('cp1252')
    (target/filename).write_bytes(raw)
   current={f.name:H(f.read_bytes()) for f in sorted(target.iterdir()) if f.is_file()};assert current.keys()==inventory.keys()
   assert all(current[n]==pin for n,pin in inventory.items() if n!='swap.swp')
   report['cases'].append(dict(name=name,kind=kind,axis='log81' if item['log81'] else 'ordinary',temperature_route=route,SWCALT=selector,SWHEA=1,parent_name=item['name'],parent_manifest=manifests['water' if kind=='water' else 'constituents'],parent_input_inventory=inventory,input_inventory=current,explicit_labelled_changes=changes,role='NEW_THERMAL_WATER_CONSTITUENT_SOFTWARE_FIXTURE_NOT_HISTORICAL_FIELD_CALIBRATION'))
 assert len(report['cases'])==16
 report['status']='SIXTEEN_LABELLED_ORIGINAL_MEAN7_THERMAL_INPUTS_WRITTEN_NO_COMPILER_OR_MODEL'
 (a.output/'INPUTS.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8');print(report['status'],H((a.output/'INPUTS.json').read_bytes()),flush=True)
if __name__=='__main__':main()
