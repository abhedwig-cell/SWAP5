"""Qualify existing cold windows only inside actual accepted failed-full prefixes."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from explicit_bottom9_runtime import m,own
H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser()
for key in ['profile','full','reference-work','output']:p.add_argument('--'+key,type=Path,required=True)
a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
prior=json.loads((a.profile/'RESULT.json').read_bytes());full=json.loads((a.full/'RESULT.json').read_bytes())
assert prior['status']=='ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED'
assert full['status']=='FAILED_ACTUAL_FULL_CONTINUATION_NOT_QUALIFIED'
project=m.e.load(prior['input_root'],original_output=True,time_step_policy=prior['time_step_policy'],water_polish_policy=prior.get('water_polish_policy',m.h.ALWAYS_WATER_POLISH))
bundle=Path(prior['build_root']);m.validate_bundle(bundle,a.reference_work,project)
prefix=m.rows(a.profile/'trajectory');fresh=m.rows(a.full/'continuation');assert fresh[-1]['day']==1054 and not fresh[-1]['committed']
data=prefix+fresh[:-1];assert len(data)==1053 and all(r['committed'] for r in data)
a.output.mkdir();q=dict(status='RUNNING_AVAILABLE_ACCEPTED_PREFIX_COLD_WINDOWS_NOT_FULL_PASS',actual_observer=head,actual_binary_producer=prior['actual_binary_producer_source'],actual_failed_full_RESULT_sha256=H((a.full/'RESULT.json').read_bytes()),accepted_original_prefix_days=1053,original_refusal_day=1054,windows=[],compiler_executions=0,full_periods_reexecuted=0,canonical_admission=False)
save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
try:
 for low,high in [(100,102),(180,182),(364,366),(729,731)]:q['windows'].append(own(bundle,a.reference_work,project,a.full/'continuation',data,low,high,a.output/('cold-'+str(low))));save()
 q['status']='FOUR_EXISTING_ACCEPTED_PREFIX_COLD_NATIVE_ORIGINAL_OUTPUT_WINDOWS_EXACT_FULL1096_STILL_REFUSED1054'
except Exception as error:q.update(status='FAILED_ACCEPTED_PREFIX_COLD_NOT_QUALIFIED',error=repr(error));raise
finally:save()
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()==head
print(q['status'],a.profile.name,flush=True)
