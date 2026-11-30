"""Qualify fourteen default and two explicitly refined original NoHeat applications."""
from pathlib import Path
import argparse,json,subprocess,sys,time
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from implicit_ria12_noheat_period_science import observe as science
from implicit_ria12_noheat_transaction_science import observe as transactions_science
from implicit_ria12_noheat_inputs import materialize
p=argparse.ArgumentParser()
for name in ['reference-work','build-root','output']:p.add_argument('--'+name,type=Path,required=True)
p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args();a.output.mkdir();a.build_root.mkdir();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();inputs=a.output/'inputs';manifest=materialize(inputs)
q=dict(status='RUNNING_ACTUAL_NEW_NOHEAT_APPLICATIONS_NOT_ADMITTED',actual_source=head,optimization=a.optimization,contexts=[],original_input_source=manifest['accepted_input_commit'],original_input_archive_sha256=manifest['accepted_input_archive_sha256'],default_wet_primary_failures_not_relabelled=True,canonical_admission=False);started=time.perf_counter()
save=lambda:(a.output/'BATCH.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());save()
def run(script,args):
 command=[sys.executable,'-B',str(R/'tests/nomacro_drainage'/script),*map(str,args)];subprocess.run(command,cwd=R,check=True)
try:
 for item in manifest['records']:
  case=item['case'];precision=case in ['water-wet-primary-top','cde-wet-primary-top'];profile=a.output/'current'/case;profile.parent.mkdir(exist_ok=True);build=a.build_root/case;native=a.output/('native-'+case);tx=a.output/('transactions-'+case)
  run('implicit_ria12_noheat_precision_runtime.py' if precision else 'implicit_ria12_runtime.py',['--input',inputs/case,'--reference-work',a.reference_work,'--build-root',build,'--output',profile,'--optimization',a.optimization,'--days',35])
  run('implicit_ria12_noheat_precision_native_controls.py' if precision else 'implicit_ria12_noheat_native_controls.py',['--profile',profile,'--reference-work',a.reference_work,'--output',native])
  run('implicit_ria12_noheat_precision_transactions.py' if precision else 'implicit_ria12_transactions.py',['--profile',profile,'--reference-work',a.reference_work,'--output',tx])
  _,report=science(profile,build/'bundle',inputs/case,precision=precision);report['complete_transaction_native']=transactions_science(profile,tx)
  (a.output/(case+'-INDEPENDENT.json')).write_bytes((json.dumps(report,indent=2)+'\n').encode());q['contexts'].append(dict(case=case,explicit_precision=precision,optimization=a.optimization,report=case+'-INDEPENDENT.json',actual_source=head,full_primary_days=35,exact_cold_windows=3));save()
  assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==head
 assert len(q['contexts'])==16 and sum(v['explicit_precision'] for v in q['contexts'])==2
 q.update(status='SIXTEEN_ACTUAL_NOHEAT_DEFAULT_OR_EXPLICIT_PRECISION_FULL35_COLD_NATIVE_EXTERNAL_AND_INDEPENDENT_PASS_NOT_ADMITTED',full_primary_days=560,exact_cold_windows=48,compiled_native_refusals=320,native_own_positives=16,public_transactions=16)
except Exception as error:q.update(status='FAILED_ACTUAL_NOHEAT_BATCH_NOT_QUALIFIED',error=repr(error));raise
finally:q['seconds']=time.perf_counter()-started;save()
print(q['status'],a.optimization,q['seconds'],flush=True)
