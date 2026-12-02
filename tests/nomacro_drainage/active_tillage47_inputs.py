"""Draft synthetic general calendars and defined full-workspace mixed-depth inputs."""
from pathlib import Path
from contextlib import ExitStack
from datetime import date,timedelta
import argparse,hashlib,json,re,sys
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from active_tillage44_inputs import replace_table
from active_tillage43 import table
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
DATA='a7c3bb406c945397dd98f750dd0dcb56d92df651';SHA=lambda b:hashlib.sha256(b).hexdigest()

def build(output):
 assert output.is_dir() and not list(output.iterdir());records=[]
 with ExitStack() as stack:
  old=Archive(GitArchiveSource(R,DATA),'TILLAGE46_WINDOWS_O2_HOST_COHORT_RAW_V1',stack)
  for horizons in (3,4,5):
   for model,redist,future in [(m,r,False) for m in (1,2,3) for r in (1,2)]+[(3,2,True)]:
    source=f'model{model}-redist{redist}-horizons{horizons}'+('-future' if future else '');case=f'model{model}-redist{redist}-calendar-depths{horizons}'+('-future' if future else '');target=output/case;target.mkdir();prefix='work/tillage46-inputs-v3/'+source+'/';before={}
    for name in sorted(old.names):
     if name.startswith(prefix):
      relative=name.removeprefix(prefix);raw=old.get(name);p=target/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);before[relative]=SHA(raw)
    path=target/'swap.swp';text=path.read_bytes().decode('cp1252');original_text=text;grid=table(text,'ISUBLAY');bottoms={};depth=0.0
    for row in grid:depth+=float(row['HSUBLAY']);bottoms[int(row['ISOILLAY'])]=depth
    # Derive the literal retained epoch; only management tables change.
    start=date.fromisoformat(re.search(r'(?mi)^\s*TSTART\s*=\s*(\d{4}-\d{2}-\d{2})',text)[1]);days=[6,10,14,18,22,26,30] if future else [1,5,9,15,20,25,30]
    types=[1,2,3,1,3,2,1];event_horizons=[1,horizons,2,horizons,1,2,horizons];intensities=[1.0,.75,.5,1.0,.25,.5,.75]
    events=[dict(DATE_TILLAGE=(start+timedelta(days=d-1)).isoformat(),Z_TILLAGE=str(float(bottoms[h])),I_TILLAGE=str(i),TYPE_TILLAGE=str(t)) for d,t,h,i in zip(days,types,event_horizons,intensities)]
    coefficients=table(text,'ITYPE_TILLAGE');by_type={t:[v for v in coefficients if int(v['ITYPE_TILLAGE'])==t] for t in (1,2)};assert all(len(v)==horizons for v in by_type.values());bases=table(text,'ORES')
    third=[]
    for j in range(horizons):
     a,b=by_type[1][j],by_type[2][j];cons=(float(a['RHO_CONS'])+float(b['RHO_CONS']))/2
     third.append(dict(ITYPE_TILLAGE='3',RHO_CONS=str(cons),RHO_TILLAGE=str((float(a['RHO_TILLAGE'])+float(b['RHO_TILLAGE']))/2),K_R=str((float(a['K_R'])+float(b['K_R']))/2),RHO_MATCH=str(cons-200.0),N_MATCH=str(float(bases[j]['NPAR'])+.075)))
    coefficients+=third;assert len(coefficients)==3*horizons
    text=replace_table(text,'DATE_TILLAGE',events);text=replace_table(text,'ITYPE_TILLAGE',coefficients)
    without_management=lambda body:replace_table(replace_table(body,'DATE_TILLAGE',[]),'ITYPE_TILLAGE',[])
    assert without_management(text)==without_management(original_text)
    coefficients=table(text,'ITYPE_TILLAGE');path.write_bytes(text.encode('cp1252'))
    inventory={p.relative_to(target).as_posix():SHA(p.read_bytes()) for p in sorted(target.rglob('*')) if p.is_file()};assert [n for n in inventory if inventory[n]!=before[n]]==['swap.swp']
    records.append(dict(case=case,global_initialized_horizons=horizons,event_horizons=event_horizons,event_days=days,event_types=types,n_model=model,redistribution=redist,actual_source46_case=source,source46_archive_sha256=old.record['sha256'],source46_input_inventory=before,inventory=inventory,explicit_synthetic_events=events,explicit_synthetic_coefficient_rows=coefficients,all_types_initialize_full_global_workspace=True,other_original_input_files_changed=False))
 q=dict(status='TWENTY_ONE_EXPLICIT_SYNTHETIC_GENERAL_CALENDAR_MIXED_COMPLETE_DEPTH_FIXTURES_NOT_HOST_QUALIFIED',source46_data=DATA,user_authorized_synthetic_inputs=True,authentic_historical_field_case=False,original_physical_equations_changed=False,original_rain_values_changed=False,type3_rule='Per-horizon arithmetic means of retained type1/type2 consolidation density, target density and rate; Rho_match=Rho_cons-200; N_match=original_NPAR+0.075',rows=records,model_executions=0,compiler_executions=0)
 (output/'SOURCE.json').write_text(json.dumps(q,indent=2)+'\n');return q

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=build(a.output);print(q['status'],len(q['rows']))
