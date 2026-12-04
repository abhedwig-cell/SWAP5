"""Controlled original-derived calendars; preserve every physical coefficient."""
from pathlib import Path
import argparse,hashlib,json,re,subprocess
R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
PLANS=[
 ('closed-age-regular3','process','closed-numerical-explicit-mean3-age',dict(PERIOD='3',SWCSV='1'),False),
 ('closed-age-subdaily4','process','closed-numerical-explicit-mean3-age',dict(NPRINTDAY='4',SWCSV='1'),False),
 ('groundwater-age-monthly','process','groundwater-explicit-numerical-mean5-age',dict(SWMONTH='1',SWCSV='3'),True),
 ('closed-reactive-cde-monthly','chemical','closed-numerical-explicit-mean3-reactive-cde',dict(SWMONTH='1',SWCSV='0'),True),
 ('groundwater-reactive-cde-dates','process','groundwater-implicit-numerical-mean2-reactive-cde',dict(PERIOD='0',SWODAT='1',SWCSV='1'),False),
 ('groundwater-conservative-cde-perstep-dates','process','groundwater-explicit-numerical-mean5-conservative-cde',dict(PERIOD='0',SWODAT='1',FLPRINTDT='.TRUE.',SWCSV='2'),False),
]

def create(process,chemical,output):
 assert not output.exists();output.mkdir();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();rows=[]
 parents=dict(process=Path(process),chemical=Path(chemical));manifests={key:json.loads((root/'SOURCE.json').read_bytes()) for key,root in parents.items()}
 def assign(text,key,value):
  pattern=r'(?mi)^([ \t]*'+key+r'[ \t]*=[ \t]*)[^!\r\n]+'
  text,count=re.subn(pattern,lambda m:m[1]+value+' ',text)
  assert count<=1,key
  return text if count else text+'\n'+key+' = '+value+'\n'
 for name,group,parent,changes,monthly in PLANS:
  source=next(v for v in manifests[group]['rows'] if v['name']==parent);root=parents[group]/parent;target=output/name;target.mkdir()
  for filename,digest in source['inventory'].items():
   raw=(root/filename).read_bytes();assert H(raw)==digest;dest=target/filename;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
  path=target/'swap.swp';text=path.read_text(encoding='cp1252');start='1980-03-29' if monthly else '1980-03-01'
  declared=dict(changes,TSTART=start,INLIST_CSV="'WATBAL,GWL'",NUM_DECIMALS='12')
  for key,value in declared.items():text=assign(text,key,value)
  # This is explicitly a controlled management/date change, not reconstructed field history.
  text,count=re.subn(r"(?m)^([ \t]*)1980-01-01([ \t]+1980-12-31[ \t]+'grass'[ \t]+2[ \t]*)$",lambda m:m[1]+start+m[2],text);assert count==1
  if changes.get('SWODAT')=='1':
   assert not re.search(r'(?mi)^[ \t]*OUTDATINT[ \t]*=',text)
   text+='\n* Controlled original calendar dates, not field observations\nOUTDATINT =\n 1980-03-03\n 1980-03-06\n* End of table\n'
  path.write_bytes(text.encode('cp1252'));inventory={p.relative_to(target).as_posix():H(p.read_bytes()) for p in target.rglob('*') if p.is_file()}
  assert {key for key in inventory if inventory[key]!=source['inventory'][key]}=={'swap.swp'}
  rows.append(dict(name=name,parent_group=group,parent=parent,base_inventory=source['inventory'],inventory=inventory,declared_calendar_values=declared,controlled_crop_rotation_start=start,original_crop_end_species_and_type_unchanged=True,soil_chemical_weather_and_crop_parameter_files_byte_identical=True,historical_field_case=False,planned_days=8,physical_subdivision_changed=changes.get('NPRINTDAY','1')!='1'))
 q=dict(status='LABELLED_CALENDAR58_SOFTWARE_INPUTS_NOT_RUNTIME_QUALIFIED',actual_factory=head,parent_manifest_sha256={k:H((p/'SOURCE.json').read_bytes()) for k,p in parents.items()},rows=rows,compiler_executions=0,model_executions=0,excluded_tillage9_model_periods=0,source_or_BUILD_rebound=False)
 (output/'SOURCE.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');return q

if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ['process-base','chemical-base','output']:p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();print(create(a.process_base,a.chemical_base,a.output)['status'])
