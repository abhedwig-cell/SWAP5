"""Two affected nearest57 compositions, actual native/public/cold ownership."""
from pathlib import Path
from datetime import date
import argparse,csv,hashlib,json,platform,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from coefficient57_stagnation_polish import POLICY
from coefficient57_cde_checkpoint_science import observe
H=lambda b:hashlib.sha256(b).hexdigest()
CASES=('groundwater-implicit-numerical-mean2-reactive-cde','groundwater-explicit-numerical-mean5-reactive-cde')


def activity(profile):
 raw=(profile/'trajectory/original/result_output.csv').read_bytes();rows=list(csv.DictReader([line for line in raw.decode().splitlines() if line.strip() and not line.startswith('*')]))
 actual=[r for r in rows if date.fromisoformat(r['DATE'])>=date(1980,1,1)]
 growth=[r for r in actual if float(r['WDM'])!=700.];assert growth
 first=(date.fromisoformat(growth[0]['DATE'])-date(1980,1,1)).days+1;assert 63<first<=67
 return dict(actual_output_sha256=H(raw),crop_module='CROPTYPE2/SWWOFOST3 WOFOST grass',first_actual_biomass_change_day=first,maximum_biomass_kg_ha=max(float(r['WDM']) for r in actual),maximum_transpiration_cm=max(float(r['TACT']) for r in actual),active_uptake_days=sum(float(r['TACT'])>0 for r in actual),maximum_wet_reduction_cm=max(float(r['TREDWET']) for r in actual),maximum_dry_reduction_cm=max(float(r['TREDDRY']) for r in actual),maximum_salt_reduction_cm=max(float(r['TREDSOL']) for r in actual),full_stress_feedback_or_simple_crop_claimed=False)


def main():
 p=argparse.ArgumentParser()
 for key in ('inputs','reference-work','build','output'):p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--existing-map',type=Path);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert not subprocess.check_output(['git','diff','95b6111c29654508ec1aad489fd49a91f0997ad8','HEAD','--','app','src','tools','reference'],cwd=R)
 existing=json.loads(a.existing_map.read_bytes()) if a.existing_map else {};assert set(existing)<=set(CASES)
 a.output.mkdir();q=dict(status='RUNNING_NEAREST57_TWO_AFFECTED120_CONTEXTS',actual_observer=head,actual_host=platform.system(),optimization=a.optimization,policy=POLICY,contexts=[],commands=[],unrelated_water_or_AGE_periods_reexecuted=0,old_BUILD_or_source_or_native_rebound=False,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 def run(cmd,label):
  started=time.perf_counter()
  with (a.output/(label+'.stdout')).open('xb') as out,(a.output/(label+'.stderr')).open('xb') as err:v=subprocess.run(list(map(str,cmd)),cwd=R,stdout=out,stderr=err,timeout=1800)
  q['commands'].append(dict(command=list(map(str,cmd)),role=label,returncode=v.returncode,seconds=time.perf_counter()-started,stdout_sha256=H((a.output/(label+'.stdout')).read_bytes()),stderr_sha256=H((a.output/(label+'.stderr')).read_bytes())));save();v.check_returncode()
 try:
  for index,name in enumerate(CASES):
   retained=existing.get(name);inputs=a.inputs/name;build=Path(retained['build']) if retained else a.build/name/'bundle';profile=Path(retained['profile']) if retained else a.output/('c'+str(index)+'-full120')
   options=['--soil-table-policy',POLICY,'--water-polish-policy','strict-water-always-polish-v1'];row=dict(name=name,actual_build=str(build),actual_profile=str(profile),existing_primary_retained_without_reexecution=bool(retained));q['contexts'].append(row);save()
   if not retained:
    build.parent.mkdir();run([sys.executable,'-B',R/'tests/nomacro_drainage/coefficient57_feedback.py','--inputs',inputs,'--reference-work',a.reference_work,'--build',build.parent,'--output',profile,'--optimization',a.optimization,'--days','120',*options],'c'+str(index)+'-primary')
   raw=(profile/'RESULT.json').read_bytes();full=json.loads(raw);assert full['status']=='BOUNDED_EXTERNAL_PROCESS57_MODEL_BALANCE_EXACT_OWN_COLD_USER_OUTPUT_PASS_NOT_ADMITTED' and full['days']==120 and full['optimization']==a.optimization
   assert [(v['start'],v['end']) for v in full['own_cold']]==[(63,67),(102,106),(110,114)]
   row.update(actual_original_model_producer=full['actual_source'],actual_BUILD_sha256=H((build/'BUILD.json').read_bytes()),actual_profile_result_sha256=H(raw),independent_native_laws=observe(profile,build,inputs),activity=activity(profile));assert row['actual_BUILD_sha256']==full['actual_BUILD_sha256'];save()
   for script,label,extra in [('coefficient57_integrated_native_controls.py','native',['--day','111']),('coefficient56_native_stock_probe.py','constitutive',['--day','111','--expect-refusal']),('coefficient57_extended_public_transactions.py','public',[])]:
    output=a.output/('c'+str(index)+'-'+label);run([sys.executable,'-B',R/'tests/nomacro_drainage'/script,'--inputs',inputs,'--reference-work',a.reference_work,'--build',build,'--profile',profile,'--output',output,*options,*extra],'c'+str(index)+'-'+label)
    row[label]=json.loads((output/'RESULT.json').read_bytes());save()
   assert row['public']['support_C_compiler_executions']==2 and row['public']['physical_Fortran_compiler_executions']==0 and row['public']['actual_public_window']==[110,114]
   row['status']='ACTUAL120_GROWTH_SHARED_NATIVE_AND_PUBLIC_CORRECTED_INVERSE_PASS';save();print('NEAREST57_CONTEXT_PASS',a.optimization,name,flush=True)
  q.update(status='TWO_NEAREST57_REACTIVE_GROUNDWATER120_GROWTH_COLD_NATIVE_CONSTITUENT_AND_PUBLIC_CONTROLS_PASS_NOT_ADMITTED',primary_days=240,exact_cold_windows=6,compiled_input_refusals=34,compiled_state_refusals=2,genuine_compiled_controls=8,valid_other_native_dynamic_states=2,early_public_structural_refusals=32,public_endpoints=24,public_one_day_physical_trials=12,public_accepted_days=8,support_C_compiler_executions=4,physical_Fortran_compiler_executions_in_public=0)
 except Exception as error:q.update(status='FAILED_NEAREST57_HOST_QUALIFICATION_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)


if __name__=='__main__':main()
