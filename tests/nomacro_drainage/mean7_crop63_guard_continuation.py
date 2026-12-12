"""Current read-only crop guard: adopt exact old native, compare two cold days.

Original BUILD, source, native bytes and producer identity remain unchanged.
Only the new output envelope has the current consumer's binding.
"""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,traceback,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
from mean7_crop63_native_guard import parent
from original_output_files import compare
from groundwater_water_output import metadata
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for key in ('inputs','reference-work','build','origin-build','profile','output'):p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();assert not a.output.exists();a.output.mkdir()
 q=dict(status='RUNNING_CURRENT_CROP63_GUARD_EXPLICIT_ORIGINAL_NATIVE_ADOPTION',actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),
        new_primary_days=0,additional_guard_cold_days=2,original_native_or_BUILD_rewritten=False,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
 save()
 try:
  project=m.e.load(a.inputs,original_output=True);meta,case=m.validate_bundle(a.build,a.reference_work,project)
  current=(a.build/'BUILD.json').read_bytes();old=(a.origin_build/'BUILD.json').read_bytes();om=json.loads(old)
  prior=json.loads((a.profile/'RESULT.json').read_bytes());assert prior['actual_BUILD_sha256']==H(old)
  assert meta['inputs']==om['inputs'] and parent((a.build/'swap.f90').read_text(encoding='cp1252'))==(a.origin_build/'swap.f90').read_text(encoding='cp1252')
  for name,pin in om['identity']['donor_generated'].items():
   if name!='swap.f90':assert meta['identity']['donor_generated'][name]==pin
  source=a.profile/'trajectory/accepted-column-1-day-2.zip';raw=source.read_bytes()
  receipt=m.h.verify_checkpoint(source,2,om['binding'],a.output/'origin')
  target=a.output/'current-cold';target.mkdir()
  result,seconds=m.bounded(90,lambda:m.h.run(m.h.executable(a.build,'day_donor'),m.h.executable(a.build,'day_kernel'),case,target,4,
      checkpoint_day=2,origin=a.output/'origin',origin_receipt=receipt,runtime=True,publish_day=4,checkpoint_binding=meta['binding'],model=project.model,project=project))
  assert result['first_refusal'] is None,result
  data=m.rows(target);reference=m.rows(a.profile/'trajectory');m.check(data)
  assert len(data)==2 and m.physical(data)==m.physical(reference[2:4])
  with zipfile.ZipFile(a.profile/'trajectory/accepted-column-1-day-4.zip') as before,zipfile.ZipFile(target/'accepted-column-1-day-4.zip') as after:
   for name in ('macro.bin','result.end'):assert before.read(name)==after.read(name),name
  output=compare(a.profile/'trajectory/original',target/'original',metadata(project),2,4,project.start_date)
  assert source.read_bytes()==raw and (a.build/'BUILD.json').read_bytes()==current and (a.origin_build/'BUILD.json').read_bytes()==old
  q.update(status='CURRENT_READONLY_CROP63_GUARD_EXACT_ORIGINAL_NATIVE_TWO_DAY_COLD_HARVEST_AND_USER_OUTPUT_PASS',
           original_primary_model_producer=prior['actual_source'],original_BUILD_sha256=H(old),current_BUILD_sha256=H(current),
           original_native_sha256=H(raw),model_seconds=seconds,exact_physical=True,exact_complete_native=True,original_user_output=output,
           actual_cold_days=2,original_source_role_unchanged=True)
 except Exception as error:q.update(status='FAILED_CURRENT_CROP63_GUARD_COLD_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'])


if __name__=='__main__':main()
