"""Labelled four-day Snow/cache event inputs; never a historical field case."""
from pathlib import Path
import argparse,csv,hashlib,io,json,re,subprocess

R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser();p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert not a.output.exists();a.output.mkdir();raw=(a.parent/'INPUTS.json').read_bytes();old=json.loads(raw);assert len(old['cases'])==2
 q=dict(status='LABELLED_SYNTHETIC67_ACCUMULATION_TO_MELT_INPUTS_NOT_FIELD_CALIBRATION',actual_factory_source=head,parent_manifest_sha256=H(raw),cases=[],compiler_executions=0,model_executions=0,canonical_admission=False)
 weather={(29,3,2002):(-5.,-3.,6.),(30,3,2002):(-3.,-1.,4.),(31,3,2002):(4.,8.,0.),(1,4,2002):(8.,12.,0.)}
 for item in old['cases']:
  source=a.parent/'mean7'/item['name'];files={n:(source/n).read_bytes() for n in item['input_inventory']};assert all(H(b)==item['input_inventory'][n] for n,b in files.items())
  text=files['swap.swp'].decode('cp1252');text,count=re.subn(r'(?mi)^([ \t]*SNOWINCO[ \t]*=[ \t]*)[^!\r\n]+',lambda m:m[1]+'0.0 ',text);assert count==1;files['swap.swp']=text.encode('cp1252')
  lines=files['283.met'].decode('cp1252').splitlines();header=next(i for i,s in enumerate(lines) if s.startswith('Station,DD,MM,YYYY,'));reader=csv.DictReader(lines[header:]);out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=reader.fieldnames,lineterminator='\r\n');writer.writeheader();seen=set();changes=[]
  for row in reader:
   key=tuple(int(row[k]) for k in ('DD','MM','YYYY'))
   if key in weather:
    before=dict(row)
    for k,v in zip(('Tmin','Tmax','Rain'),weather[key]):row[k]=str(v)
    seen.add(key);changes.append(dict(date=key,before=before,after=dict(row)))
   writer.writerow(row)
  assert seen==set(weather);files['283.met']=('\r\n'.join(lines[:header])+'\r\n'+out.getvalue()).encode('cp1252')
  name=item['name'].replace('-snow-source','-snow-event');target=a.output/name;target.mkdir()
  for n,b in files.items():(target/n).write_bytes(b)
  q['cases'].append(dict(item,name=name,parent_case=item['name'],input_inventory={n:H(b) for n,b in files.items()},parent_input_inventory=item['input_inventory'],synthetic_weather_changes=changes,explicit_state_parameter_delta=dict(SNOWINCO=[22.,0.]),primary_days=4,cold_from_day=2,cold_to_day=4,expected_event='Positive accumulation by day2 followed by melt after cold boundary; measured rather than presumed',new_weather_or_active_snow_period_selected=True))
 (a.output/'INPUTS.json').write_bytes(json.dumps(q,indent=2).encode()+b'\n');print(q['status'],len(q['cases']))


if __name__=='__main__':main()
