"""Eight original-derived clock/month software fixtures, with exact parent bytes."""
from pathlib import Path
import argparse,hashlib,json,re,subprocess
R=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
BASES=[('closed-age','closed-age-subdaily4'),('groundwater-age','groundwater-age-monthly'),('closed-reactive-cde','closed-reactive-cde-monthly'),('groundwater-reactive-cde','groundwater-reactive-cde-dates')]


def create(base,output):
 base=Path(base);output=Path(output);assert not output.exists();output.mkdir()
 original=(base/'SOURCE.json').read_bytes();manifest=json.loads(original);rows=[]
 def assign(text,key,value):
  pattern=r'(?mi)^([ \t]*'+key+r'[ \t]*=[ \t]*)[^!\r\n]+'
  text,count=re.subn(pattern,lambda m:m[1]+value+' ',text);assert count<=1
  return text if count else text+'\n'+key+' = '+value+'\n'
 for label,parent in BASES:
  source=next(v for v in manifest['rows'] if v['name']==parent)
  for mode in ('subdaily4','perstep'):
   name=label+'-monthly-'+mode;target=output/name;target.mkdir()
   for filename,digest in source['inventory'].items():
    raw=(base/parent/filename).read_bytes();assert H(raw)==digest;dest=target/filename;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
   path=target/'swap.swp';text=path.read_text(encoding='cp1252')
   changes=dict(SWMONTH='1',NPRINTDAY='4' if mode=='subdaily4' else '1',FLPRINTDT='.FALSE.' if mode=='subdaily4' else '.TRUE.',SWCSV='1',NUM_DECIMALS='12',TSTART='1980-03-29')
   for key,value in changes.items():text=assign(text,key,value)
   text,count=re.subn(r"(?m)^([ \t]*)1980-03-(?:01|29)([ \t]+1980-12-31[ \t]+'grass'[ \t]+2[ \t]*)$",lambda m:m[1]+'1980-03-29'+m[2],text);assert count==1
   path.write_bytes(text.encode('cp1252'))
   inventory={p.relative_to(target).as_posix():H(p.read_bytes()) for p in target.rglob('*') if p.is_file()}
   assert {n for n in inventory if inventory[n]!=source['inventory'][n]}=={'swap.swp'}
   rows.append(dict(name=name,parent=parent,parent_inventory=source['inventory'],inventory=inventory,declared_values=changes,controlled_crop_rotation_start='1980-03-29',physical_parameter_weather_crop_files_byte_identical=True,historical_field_case=False,planned_days=4,planned_cold_windows=[[2,4]],calendar59=True))
 q=dict(status='LABELLED_CALENDAR59_CLOCK_MONTH_SOFTWARE_INPUTS_NOT_RUNTIME_QUALIFIED',actual_factory=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),actual_parent_manifest_sha256=H(original),accepted_parent_input_data='0ecc0ed40927b7c14eff92de92f08f1d9af9c1c0',accepted_parent_input_archive='COEFFICIENT58_INITIAL_SOURCE_INTERFACES_ORIGINAL_INPUTS_AND_FIRST_RUNTIME_RAW_V1',accepted_parent_input_prefix='original-inputs-v2/',rows=rows,compiler_executions=0,model_executions=0,excluded_tillage9_model_periods=0,canonical_admission=False)
 (output/'SOURCE.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');return q


if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(create(a.base,a.output)['status'])
