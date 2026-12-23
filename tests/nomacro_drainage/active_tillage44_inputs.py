"""Explicitly synthetic same-horizon multi-type fixtures from literal accepted43 input bytes."""
from pathlib import Path
from contextlib import ExitStack
from datetime import date,timedelta
import argparse,hashlib,json,re,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tests/nomacro_drainage'))
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
SHA=lambda b:hashlib.sha256(b).hexdigest();DATA='149048c8581b1dac875e421a31e610836a44b73b'

def replace_table(text,key,rows):
 lines=text.splitlines(keepends=True);i=next(i for i,v in enumerate(lines) if v.split() and v.split()[0].upper()==key)
 j=next(j for j in range(i+1,len(lines)) if 'end of table' in lines[j].lower());header=lines[i].split();ending='\r\n' if lines[i].endswith('\r\n') else '\n'
 lines[i+1:j]=[' '+' '.join(str(row[name.upper()]) for name in header)+ending for row in rows];return ''.join(lines)

def build(output):
 assert output.is_dir() and not list(output.iterdir());records=[]
 choices={(1,1):'model1-redist1-repeat',(1,2):'loosen-repeat',(2,1):'model2-redist1-repeat',(2,2):'model2-redist2-repeat',(3,1):'model3-redist1-repeat',(3,2):'model3-redist2-repeat'}
 with ExitStack() as stack:
  old=Archive(GitArchiveSource(R,DATA),'TILLAGE43_WINDOWS_O2_HOST_COHORT_RAW_V1',stack)
  for model,redist,future in [(m,r,False) for m in (1,2,3) for r in (1,2)]+[(3,2,True)]:
   base=choices[model,redist];case=f'model{model}-redist{redist}-multi-type'+('-future' if future else '');target=output/case;target.mkdir();prefix='work/tillage43-host-inputs-v1/'+base+'/';before={}
   for name in sorted(old.names):
    if name.startswith(prefix):
     relative=name.removeprefix(prefix);raw=old.get(name);p=target/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);before[relative]=SHA(raw)
   path=target/'swap.swp';raw=path.read_bytes();text=raw.decode('cp1252')
   text,n=re.subn(r'(?mi)^(\s*SWRAIN\s*=\s*)2\b',r'\g<1>0',text);assert n==1
   days=[6,15,29] if future else [1,15,29];events=[]
   for day,typ,intensity in zip(days,[1,2,1],['1.000','0.500','0.750']):events.append(dict(DATE_TILLAGE=(date(1980,1,1)+timedelta(days=day-1)).isoformat(),Z_TILLAGE='15.0',I_TILLAGE=intensity,TYPE_TILLAGE=str(typ)))
   coefficients=[dict(ITYPE_TILLAGE='1',RHO_CONS='1300.0',RHO_TILLAGE='1000.0',K_R='0.1000',RHO_MATCH='1100.0',N_MATCH='1.4'),dict(ITYPE_TILLAGE='2',RHO_CONS='1350.0',RHO_TILLAGE='1200.0',K_R='0.0500',RHO_MATCH='1050.0',N_MATCH='1.45')]
   text=replace_table(text,'DATE_TILLAGE',events);text=replace_table(text,'ITYPE_TILLAGE',coefficients);path.write_bytes(text.encode('cp1252'))
   inventory={p.relative_to(target).as_posix():SHA(p.read_bytes()) for p in sorted(target.rglob('*')) if p.is_file()};assert [n for n in inventory if inventory[n]!=before[n]]==['swap.swp']
   records.append(dict(case=case,n_model=model,redistribution=redist,source43_case=base,source43_actual_archive_sha256=old.record['sha256'],source43_input_inventory=before,inventory=inventory,explicit_synthetic_events=events,explicit_synthetic_coefficient_rows=coefficients,other_original_input_files_changed=False))
 q=dict(status='SEVEN_EXPLICIT_SYNTHETIC_MULTITYPE_FIXTURES_NOT_HOST_QUALIFIED',source43_data=DATA,source43_archive='TILLAGE43_WINDOWS_O2_HOST_COHORT_RAW_V1',user_authorized_synthetic_inputs=True,authentic_historical_field_case=False,original_physical_equations_changed=False,original_rain_values_changed=False,declared_rain_distribution='SWRAIN0',rows=records,model_executions=0)
 (output/'SOURCE.json').write_text(json.dumps(q,indent=2)+'\n');return q

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=build(a.output);print(q['status'],len(q['rows']))
