"""Explicitly synthetic uniform two-horizon inputs from genuine retained44 bytes."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,sys
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from active_tillage44_inputs import replace_table
from active_tillage43 import table
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
DATA='558155a3c374178297fee529c288782eedf70223';SHA=lambda b:hashlib.sha256(b).hexdigest()

def build(output):
 assert output.is_dir() and not list(output.iterdir());records=[]
 with ExitStack() as stack:
  old=Archive(GitArchiveSource(R,DATA),'TILLAGE44_WINDOWS_O2_HOST_COHORT_RAW_V1',stack)
  for model,redist,future in [(m,r,False) for m in (1,2,3) for r in (1,2)]+[(3,2,True)]:
   source=f'model{model}-redist{redist}-multi-type'+('-future' if future else '');case=f'model{model}-redist{redist}-two-horizons'+('-future' if future else '');target=output/case;target.mkdir();prefix='work/tillage44-inputs-v1/'+source+'/';before={}
   for name in sorted(old.names):
    if name.startswith(prefix):
     relative=name.removeprefix(prefix);raw=old.get(name);p=target/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);before[relative]=SHA(raw)
   path=target/'swap.swp';text=path.read_bytes().decode('cp1252');events=table(text,'DATE_TILLAGE')
   assert all(v['Z_TILLAGE']=='15.0' for v in events)
   for row in events:row['Z_TILLAGE']='25.0'
   # Each contiguous type slice supplies one row for each affected horizon.
   # All new management/coefficient values are synthetic software controls.
   coefficients=[
    dict(ITYPE_TILLAGE='1',RHO_CONS='1300.0',RHO_TILLAGE='1000.0',K_R='0.1000',RHO_MATCH='1100.0',N_MATCH='1.4'),
    dict(ITYPE_TILLAGE='1',RHO_CONS='1325.0',RHO_TILLAGE='1100.0',K_R='0.0750',RHO_MATCH='1080.0',N_MATCH='1.42'),
    dict(ITYPE_TILLAGE='2',RHO_CONS='1350.0',RHO_TILLAGE='1200.0',K_R='0.0500',RHO_MATCH='1050.0',N_MATCH='1.45'),
    dict(ITYPE_TILLAGE='2',RHO_CONS='1380.0',RHO_TILLAGE='1050.0',K_R='0.1250',RHO_MATCH='1120.0',N_MATCH='1.38')]
   text=replace_table(text,'DATE_TILLAGE',events);text=replace_table(text,'ITYPE_TILLAGE',coefficients);path.write_bytes(text.encode('cp1252'))
   inventory={p.relative_to(target).as_posix():SHA(p.read_bytes()) for p in sorted(target.rglob('*')) if p.is_file()};assert [n for n in inventory if inventory[n]!=before[n]]==['swap.swp']
   records.append(dict(case=case,n_model=model,redistribution=redist,actual_source44_case=source,source44_archive_sha256=old.record['sha256'],source44_input_inventory=before,inventory=inventory,explicit_synthetic_events=events,explicit_synthetic_coefficient_rows=coefficients,other_original_input_files_changed=False))
 q=dict(status='SEVEN_EXPLICIT_SYNTHETIC_UNIFORM_TWO_HORIZON_FIXTURES_NOT_HOST_QUALIFIED',source44_data=DATA,source44_archive='TILLAGE44_WINDOWS_O2_HOST_COHORT_RAW_V1',user_authorized_synthetic_inputs=True,authentic_historical_field_case=False,original_physical_equations_changed=False,original_rain_values_changed=False,rows=records,model_executions=0)
 (output/'SOURCE.json').write_text(json.dumps(q,indent=2)+'\n');return q

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=build(a.output);print(q['status'],len(q['rows']))
