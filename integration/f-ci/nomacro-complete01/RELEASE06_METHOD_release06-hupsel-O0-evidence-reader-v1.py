"""Correct only observer routing; retain original O0 producer/full periods."""
from pathlib import Path
import importlib.util,json,subprocess,sys
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');W=Path(__file__).parent.parent;E=W/'evidence';P=W/'release06-clean-matrix-Windows-O0-v1/proof'
spec=importlib.util.spec_from_file_location('release06',R/'tools/solute/qualify_practical_release06.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
producer='4c865b68cf64da26b1bcdd5675e9a0fe2aff07a3';observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
assert not subprocess.check_output(['git','diff','--name-only',producer,observer,'--','app','src','reference','tools/solute/run_water.py'],cwd=R)
prior=json.loads((P/'QUALIFICATION.json').read_text());assert prior['source']==producer and prior['status']=='FAILED_ORIGINAL_EVIDENCE_RETAINED' and 'Original CDE output currently requires' in prior['error']
bundle=P/'hupsel-build';full=P/'hupsel-full';prefix=P/'hupsel-prefix';cold=P/'hupsel-cold';meta=json.loads((bundle/'BUILD.json').read_text());reference=P/'provider'
project=m.experimental_project.load(R/'reference/swap-4.3.1/projects/1.hupselbrook',original_output=True,soil_table_policy='original-tspack-v1')
rows,science=m.audit(full);suffix,cold_science=m.audit(cold);short,_=m.audit(prefix)
assert len(rows)==1096 and len(suffix)==1094 and len(short)==2
assert list(map(m.physical,short))==list(map(m.physical,rows[:2]))
assert list(map(m.physical,suffix))==list(map(m.physical,rows[2:]))
assert m.native(full/'accepted-column-1-day-1096.zip')==m.native(cold/'accepted-column-1-day-1096.zip')
selected=meta['identity']['original_output'];output=m.compare_output(full/'original',cold/'original',selected,2,1096,project.start_date)
assert output and sum(v['continuation_records'] for v in output.values())>0
out=W/'release06-hupsel-O0-evidence-reader-v1';column=m.CoupledDailyColumn(bundle,reference,out/'public',project,'release06')
for day in (0,1):
 trial=column.prepare();budget=trial.budget
 for key,value in budget.items():
  if key not in ('candidate_only','committed','revision','coupling'):assert value==rows[day][key],(day,key)
 checkpoint=column.checkpoint;column.discard(trial);assert column.day==day and column.checkpoint==checkpoint
 replay=column.prepare();assert replay.budget==budget;column.accept(replay)
 if day==0:column=m.CoupledDailyColumn(bundle,reference,out/'recovered',project,'release06',origin=column.checkpoint,day=1)
assert m.native(column.checkpoint)==m.native(prefix/'accepted-column-1-day-2.zip')
q=dict(status='ORIGINAL_O0_HUPSEL_FULL1096_COLD_NATIVE_MONTHLY_OUTPUT_PUBLIC_TRANSACTIONS_PASS_CORRECT_OBSERVER',original_producer=producer,actual_observer=observer,actual_BUILD_sha256=m.sha(bundle/'BUILD.json'),original_failure_role_preserved=True,full_periods_reexecuted=0,compiler_executions=0,actual_original_monthly_records=output,science=science,cold_science=cold_science,exact_complete_physical_and_native=True,public_discard_replay_recovery_exact=True,existing_source_canonical_admitted=False,general_release_qualified=False)
(E/'RELEASE06_HUPSEL_O0_CORRECTED_OBSERVER_V1.json').write_text(json.dumps(q,indent=2)+'\n');print(q['status'])
