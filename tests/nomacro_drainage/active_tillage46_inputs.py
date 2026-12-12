"""Synthetic uniform three-/four-/five-horizon controls from literal retained45 inputs."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,sys
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from active_tillage44_inputs import replace_table
from active_tillage43 import table
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
DATA='67cd76c381a15e95a3f04ad2d2d023c85059bbbd';SHA=lambda b:hashlib.sha256(b).hexdigest()

def build(output):
 assert output.is_dir() and not list(output.iterdir());records=[]
 with ExitStack() as stack:
  old=Archive(GitArchiveSource(R,DATA),'TILLAGE45_WINDOWS_O2_HOST_COHORT_RAW_V1',stack)
  for horizons in (3,4,5):
   for model,redist,future in [(m,r,False) for m in (1,2,3) for r in (1,2)]+[(3,2,True)]:
    source=f'model{model}-redist{redist}-two-horizons'+('-future' if future else '');case=f'model{model}-redist{redist}-horizons{horizons}'+('-future' if future else '');target=output/case;target.mkdir();prefix='work/tillage45-inputs-v1/'+source+'/';before={}
    for name in sorted(old.names):
     if name.startswith(prefix):
      relative=name.removeprefix(prefix);raw=old.get(name);p=target/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);before[relative]=SHA(raw)
    path=target/'swap.swp';text=path.read_bytes().decode('cp1252');events=table(text,'DATE_TILLAGE');grid=table(text,'ISUBLAY');depth=0.0;bottoms={}
    for row in grid:depth+=float(row['HSUBLAY']);bottoms[int(row['ISOILLAY'])]=depth
    for row in events:row['Z_TILLAGE']=str(bottoms[horizons])
    coefficients=[];bases=table(text,'ORES')
    for typ in (1,2):
     for j in range(horizons):
      cons=([1300,1325,1350,1375,1400] if typ==1 else [1350,1380,1390,1410,1420])[j]
      target_rho=([1000,1100,1150,1200,1250] if typ==1 else [1200,1050,1125,1175,1225])[j]
      rate=([.1,.075,.05,.06,.04] if typ==1 else [.05,.125,.08,.07,.045])[j]
      # RDDATA distinguishes real and integer columns lexically. Preserve the
      # original real-field contract even for numerically integral densities.
      coefficients.append(dict(ITYPE_TILLAGE=str(typ),RHO_CONS=str(float(cons)),RHO_TILLAGE=str(float(target_rho)),K_R=str(float(rate)),RHO_MATCH=str(float(cons-200)),N_MATCH=str(float(bases[j]['NPAR'])+.05)))
    text=replace_table(text,'DATE_TILLAGE',events);text=replace_table(text,'ITYPE_TILLAGE',coefficients);path.write_bytes(text.encode('cp1252'))
    inventory={p.relative_to(target).as_posix():SHA(p.read_bytes()) for p in sorted(target.rglob('*')) if p.is_file()};assert [n for n in inventory if inventory[n]!=before[n]]==['swap.swp']
    records.append(dict(case=case,affected_horizons=horizons,depth_cm=bottoms[horizons],n_model=model,redistribution=redist,actual_source45_case=source,source45_archive_sha256=old.record['sha256'],source45_input_inventory=before,inventory=inventory,explicit_synthetic_events=events,explicit_synthetic_coefficient_rows=coefficients,other_original_input_files_changed=False))
 q=dict(status='TWENTY_ONE_EXPLICIT_SYNTHETIC_UNIFORM_HORIZON_FIXTURES_NOT_HOST_QUALIFIED',source45_data=DATA,user_authorized_synthetic_inputs=True,authentic_historical_field_case=False,original_physical_equations_changed=False,original_rain_values_changed=False,rows=records,model_executions=0)
 (output/'SOURCE.json').write_text(json.dumps(q,indent=2)+'\n');return q

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=build(a.output);print(q['status'],len(q['rows']))
