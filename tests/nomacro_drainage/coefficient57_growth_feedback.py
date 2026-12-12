"""Targeted continuation of unchanged original57 bundles across grass growth.

No compiler, source replacement, checkpoint rebinding or initial35 replay.
See COEFFICIENT57_GROWTH_SELECTION_V1.md before physical execution.
"""
from pathlib import Path
from contextlib import ExitStack
from datetime import date
from decimal import Decimal,localcontext
import argparse,csv,hashlib,io,json,struct,subprocess,sys,time,traceback,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from explicit_bottom9_runtime import m,own
from coefficient57_policies import policies
from coefficient57_age_checkpoint_science import observe as age_observe
from coefficient57_cde_checkpoint_science import observe as cde_observe
from coefficient55_checkpoint_science import native_records
from initial_profile_age_ledger import read as age_ledger
from frost_boundary_convergence import require_convergence
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for key in ('inputs','build','reference-work','original-profile','output'):p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 selection=R/'integration/f-ci/nomacro-complete01/COEFFICIENT57_GROWTH_SELECTION_V1.md';selection_raw=selection.read_bytes()
 assert a.inputs.name in ('groundwater-explicit-numerical-mean5-age','groundwater-implicit-numerical-mean2-reactive-cde')
 soil,water=policies(a.inputs);project=m.e.load(a.inputs,original_output=True,soil_table_policy=soil,water_polish_policy=water)
 meta,case=m.validate_bundle(a.build,a.reference_work,project);original_build=(a.build/'BUILD.json').read_bytes();prior=json.loads((a.original_profile/'RESULT.json').read_bytes())
 assert prior['actual_source']=='cddd04f4057b7fc8a2826460f0226e6b4aa272dc' and prior['days']==35 and prior['actual_BUILD_sha256']==H(original_build)
 original=a.original_profile/'trajectory/accepted-column-1-day-35.zip';original_raw=original.read_bytes();a.output.mkdir()
 q=dict(status='RUNNING_TARGETED_PROCESS57_GROWTH_CONTINUATION_NOT_ADMITTED',actual_controller_source=head,actual_source=prior['actual_source'],actual_BUILD_sha256=H(original_build),actual_original_checkpoint_sha256=H(original_raw),actual_original_profile_result_sha256=H((a.original_profile/'RESULT.json').read_bytes()),actual_selection_sha256=H(selection_raw),name=a.inputs.name,first_day=36,last_day=120,new_primary_days=85,old_primary_days_reexecuted=0,compiler_executions=0,source_or_BUILD_or_checkpoint_rebound=False,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save();started=time.perf_counter()
 try:
  origin=a.output/'origin';receipt=m.h.verify_checkpoint(original,35,meta['binding'],origin)
  full=a.output/'trajectory';full.mkdir();(full/'BUILD.json').write_bytes(original_build)
  def continuation():
   with ExitStack() as stack:
    host=m.h.DailyHost(stack,m.h.executable(a.build,'day_donor'),m.h.executable(a.build,'day_kernel'),case,full,[m.h.ColumnStart('original',35,origin,receipt)],checkpoint_enabled=True,runtime=True,binding=meta['binding'],model=project.model,project=project)
    with (full/'daily.jsonl').open('x') as journal:
     for day in range(36,121):
      row=host.step(1,checkpoint=True);journal.write(json.dumps(row)+'\n');journal.flush()
      assert row['day']==day and row['committed'],row
    host.close()
  _,seconds=m.bounded(900,continuation);q['primary_seconds']=seconds;save()
  old=[json.loads(line) for line in (a.original_profile/'trajectory/daily.jsonl').read_bytes().splitlines()];new=m.rows(full);assert len(old)==35 and len(new)==85
  joined=old+new;q['generic_daily_checks']=m.check(new)
  daily=prefix=water_max=chemical_daily=chemical_prefix=Decimal(0);chemical_flows=[Decimal(0)]*6
  with localcontext() as context:
   context.prec=80
   for row in joined:
    D=lambda x:Decimal(str(x));residual=sum(map(D,row['stock_start_cm']))-sum(map(D,row['stock_end_cm']))+sum(map(D,row['external_flux_cm'][:7]))-sum(map(D,row['external_flux_cm'][7:]));daily=max(daily,abs(residual));prefix+=residual;water_max=max(water_max,abs(prefix));assert abs(residual)<=Decimal('1e-10') and abs(prefix)<=Decimal('1e-10')
    if not project.age:
     ledger=list(map(D,row['solute_ledger_mg_cm2']));first=D(row['solute_start_mg_cm2']);last=D(row['solute_end_mg_cm2']);residual=last-first-sum(ledger[2:5])+sum(ledger[5:8]);chemical_daily=max(chemical_daily,abs(residual));assert abs(residual)<=Decimal('1e-10')
     chemical_flows=[x+y for x,y in zip(chemical_flows,ledger[2:8])];residual=last-D(joined[0]['solute_start_mg_cm2'])-sum(chemical_flows[:3])+sum(chemical_flows[3:]);chemical_prefix=max(chemical_prefix,abs(residual));assert abs(residual)<=Decimal('1e-10')
  q['water']=dict(max_daily_cm=str(daily),max_every_prefix_cm=str(water_max),includes_original_first35_observations_without_reexecution=True)
  if project.age:
   initial=next(tuple(map(float,line.split()[1:])) for line in (a.original_profile/'trajectory/original/donor.stdout').read_text().splitlines() if line.startswith('HYBRID_AGE_CUMULATIVE '));q['AGE']=age_ledger(joined,initial)
  else:q['CDE']=dict(max_daily_mg_cm2=str(chemical_daily),max_every_prefix_mg_cm2=str(chemical_prefix))
  output=(full/'original/result_output.csv').read_bytes();crop=list(csv.DictReader([line for line in output.decode().splitlines() if line.strip() and not line.startswith('*')]))
  initial_mass=700.;growth=[r for r in crop if float(r['WDM'])!=initial_mass and date.fromisoformat(r['DATE'])>=date(1980,2,5)];assert growth,'Active WOFOST biomass change not observed by selected day120'
  first=(date.fromisoformat(growth[0]['DATE'])-date(1980,1,1)).days+1;peak=max(crop,key=lambda r:float(r['TACT']));peak_day=(date.fromisoformat(peak['DATE'])-date(1980,1,1)).days+1
  q['growth']=dict(original_output_sha256=H(output),first_observed_biomass_change_day=first,actual_biomass_kg_ha=sorted({float(r['WDM']) for r in crop}),maximum_transpiration_cm=max(float(r['TACT']) for r in crop),active_uptake_days=sum(float(r['TACT'])>0 for r in crop),maximum_dry_reduction_cm=max(float(r['TREDDRY']) for r in crop),maximum_wet_reduction_cm=max(float(r['TREDWET']) for r in crop),maximum_salinity_reduction_cm=max(float(r['TREDSOL']) for r in crop),simple_crop_claimed=False)
  assert q['growth']['maximum_transpiration_cm']>0
  windows=[(max(35,first-2),min(120,first+2)),(max(35,min(116,peak_day-2)),min(120,max(39,peak_day+2)))]
  q['own_cold']=[]
  for start,end in sorted(set(windows)):
   assert start<end and start>=35
   if start==35:(full/f'accepted-column-1-day-{start}.zip').write_bytes(original_raw)
   q['own_cold'].append(own(a.build,a.reference_work,project,full,joined,start,end,a.output/('own-cold-'+str(start))));save()
  q['native_constituent_laws']=(age_observe if project.age else cde_observe)(a.output,a.build,a.inputs)
  temperatures=[]
  for day in (36,first,120):
   with zipfile.ZipFile(full/f'accepted-column-1-day-{day}.zip') as z:records=native_records(z.read('result.end'))
   assert [struct.unpack('<i',records[i])[0] for i in (0,1,2,5,6,9,10)]==[1,0,113,0,2,0,1]
   temperatures.append(dict(day=day,temperature_c=list(struct.unpack('<113d',records[11]))))
  assert temperatures[0]['temperature_c']!=temperatures[-1]['temperature_c'];q['temperature_snapshots']=temperatures
  q['convergence']=require_convergence(a.output)
  assert original.read_bytes()==original_raw and (a.build/'BUILD.json').read_bytes()==original_build and selection.read_bytes()==selection_raw
  q.update(status='TARGETED_PROCESS57_ORIGINAL_BUNDLE_ACTIVE_WOFOST_GROWTH_HEAT_UPTAKE_CONSTITUENT_AND_EXACT_COLD_PASS_NOT_ADMITTED',internal_substep_rollback_claimed=False,full_heat_energy_PDE_equivalence_claimed=False)
 except Exception as error:q.update(status='FAILED_TARGETED_PROCESS57_GROWTH_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:q['seconds']=time.perf_counter()-started;save()
 print(q['status'],a.inputs.name,flush=True)


if __name__=='__main__':main()
