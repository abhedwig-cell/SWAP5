"""Fresh nonmacro user routes, full periods, independent ledgers and transactions.

Each application runs one full period, a two-day prefix and its own cold suffix.
O0/O2 select kernel and generated donor units; the immutable provider stays O2.
This evidence does not establish historical completeness or whole equivalence.
"""
import argparse, hashlib, json, os, platform, subprocess, sys, time, traceback, zipfile
from decimal import Decimal, localcontext
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'app/hybrid_water'),str(ROOT/'tests/nomacro_scheduled_subsurface'),str(ROOT/'tests/nomacro_drainage')]
import daily_host as host
import experimental_project
from daily_coupling import CoupledDailyColumn
from original_output_files import compare as compare_output
from frost_boundary_convergence import require_convergence

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def physical(row):return {k:v for k,v in row.items() if k not in ('column','revision')}
def native(path):
 with zipfile.ZipFile(path) as archive:return {name:archive.read(name) for name in ('result.end','macro.bin')}

def audit(folder):
 rows=[json.loads(line) for line in (folder/'daily.jsonl').read_text().splitlines()]
 with localcontext() as context:
  context.prec=100;maximum=Decimal(0);solute_max=Decimal(0);prefix=Decimal(0);prefix_max=Decimal(0)
  for line in (folder/'daily.jsonl').read_text().splitlines():
   row=json.loads(line,parse_float=Decimal)
   residual=sum(row['stock_start_cm'])-sum(row['stock_end_cm'])+sum(row['external_flux_cm'][:7])-sum(row['external_flux_cm'][7:])
   assert row['committed'] and abs(residual)<=Decimal('1e-10') and abs(row['kernel_residual_cm'])<=Decimal('1e-10')
   maximum=max(maximum,abs(residual));prefix+=residual;prefix_max=max(prefix_max,abs(prefix))
   if 'solute_ledger_mg_cm2' in row:
    ledger=row['solute_ledger_mg_cm2']
    # Actual receipt schema is checked explicitly, without using its reported residual.
    assert len(ledger)==9,ledger
    end,delta,rain,irrig,bottom,drain,decay,root,reported=ledger
    solute=end-row['solute_start_mg_cm2']-rain-irrig-bottom+drain+decay+root
    assert abs(solute)<=Decimal('1e-10');solute_max=max(solute_max,abs(solute))
 return rows,dict(water_daily_max_cm=str(maximum),water_prefix_max_cm=str(prefix_max),solute_daily_max_mg_cm2=str(solute_max),prefix_bound_claimed=False,original_diagnostics=require_convergence(folder))

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--output',type=Path,required=True)
 parser.add_argument('--optimization',choices=('O0','O2'),required=True)
 parser.add_argument('--reference',type=Path,help='Reuse a validated original source provider; application builds remain fresh')
 parser.add_argument('--projects',choices=('grass','hupsel','saltfarm'),nargs='+',default=['grass','hupsel','saltfarm'])
 args=parser.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
 manifest=ROOT/'RELEASE_MANIFEST.json'
 if manifest.exists():
  record=json.loads(manifest.read_text());source=record['source_commit']
  for name,digest in record['files'].items():
   path=(ROOT/name).resolve();assert path.is_relative_to(ROOT) and sha(path)==digest,name
 else:source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
 result=dict(status='RUNNING',source=source,platform=platform.platform(),optimization=args.optimization,projects=args.projects,original_provider_optimization='O2',events=[],applications=[],general_release_qualified=False)
 def save():(out/'QUALIFICATION.json').write_text(json.dumps(result,indent=2)+'\n')
 def call(label,arguments,script='tools/solute/run_water.py',timeout=900):
  command=[sys.executable,'-B',str(ROOT/script),*map(str,arguments)];tick=time.perf_counter()
  with (out/(label+'.stdout')).open('x') as stdout,(out/(label+'.stderr')).open('x') as stderr:
   process=subprocess.run(command,cwd=ROOT,stdout=stdout,stderr=stderr,timeout=timeout)
  result['events'].append(dict(label=label,command=command,returncode=process.returncode,seconds=time.perf_counter()-tick));save()
  assert process.returncode==0,(label,process.returncode)
  print(label,'PASS',flush=True)
 reference=args.reference.resolve() if args.reference else out/'provider';save()
 try:
  if args.reference:
   import user_prepare
   user_prepare.validate(reference)
   (out/'PREPARED_REUSED.json').write_bytes((reference/'PREPARED.json').read_bytes())
  else:call('prepare',['--no-macro-release','--prepare-sources','--reference-work',reference])
  for name,case,model,last in [('grass','2.grassgrowth','HYBRID_GRASSGROWTH_WATER',1827),('hupsel','1.hupselbrook','HYBRID_HUPSEL_WATER',1096),('saltfarm',None,'HYBRID_SALTFARM_WATER',1461)]:
   if name not in args.projects:continue
   bundle=out/(name+'-build');full=out/(name+'-full');prefix=out/(name+'-prefix');cold=out/(name+'-cold')
   if case:
    inputs=ROOT/'reference/swap-4.3.1/projects'/case
    base=['--project',inputs,'--reference-work',reference];script='tools/solute/run_original_project.py'
    project=experimental_project.load(inputs,original_output=True,soil_table_policy='original-tspack-v1')
   else:
    base=['--no-macro-release','--model',model,'--reference-work',reference];script='tools/solute/run_water.py';project=host.SALTFARM
   call(name+'-build',base+['--build-only','--kernel-opt',args.optimization,'--donor-opt',args.optimization,'--output',bundle],script)
   reuse=base+['--build-bundle',bundle,'--timeout-seconds',300]
   call(name+'-full',reuse+['--days',last,'--checkpoint-at',last,'--output',full],script)
   call(name+'-prefix',reuse+['--days',2,'--checkpoint-at',2,'--output',prefix],script)
   origin=prefix/'accepted-column-1-day-2.zip';before=sha(origin)
   call(name+'-cold',reuse+['--days',last,'--restart',origin,'--restart-day',2,'--checkpoint-at',last,'--output',cold],script)
   rows,science=audit(full);suffix,cold_science=audit(cold);short,_=audit(prefix)
   assert len(rows)==last and len(suffix)==last-2 and len(short)==2
   assert list(map(physical,short))==list(map(physical,rows[:2]))
   assert list(map(physical,suffix))==list(map(physical,rows[2:]))
   assert native(full/f'accepted-column-1-day-{last}.zip')==native(cold/f'accepted-column-1-day-{last}.zip')
   # Read the actual routed output owner: the base original_output selector
   # deliberately excludes the separately admitted monthly CDE owner.
   selected=json.loads((bundle/'BUILD.json').read_text())['identity']['original_output'] if case else dict(flprintdt=False,nprintday=1)
   output=compare_output(full/'original',cold/'original',selected,2,last,project.start_date)
   assert output and sum(item['continuation_records'] for item in output.values())>0
   # Public discard/replay/recovery, including complete native day-two endpoint.
   column=CoupledDailyColumn(bundle,reference,out/(name+'-transaction'),project,'release06')
   for day in (0,1):
    trial=column.prepare();budget=trial.budget
    for key,value in budget.items():
     if key not in ('candidate_only','committed','revision','coupling'):assert value==rows[day][key],(name,day,key)
    checkpoint=column.checkpoint;column.discard(trial);assert column.day==day and column.checkpoint==checkpoint
    replay=column.prepare();assert replay.budget==budget;column.accept(replay)
    if day==0:column=CoupledDailyColumn(bundle,reference,out/(name+'-recovered'),project,'release06',origin=column.checkpoint,day=1)
   assert native(column.checkpoint)==native(origin) and sha(origin)==before
   result['applications'].append(dict(project=name,days=last,exact_entire_physical_suffix=True,exact_entire_native_endpoint=True,original_output=output,discard_replay_recovery_exact=True,science=science,cold_science=cold_science,BUILD_sha256=sha(bundle/'BUILD.json'),original_origin_unchanged=True));save()
  result['status']='FULL_PERIODS_OWN_NATIVE_COLD_NONEMPTY_OUTPUT_INDEPENDENT_LEDGERS_PUBLIC_TRANSACTIONS_PASS'
 except Exception as error:result.update(status='FAILED_ORIGINAL_EVIDENCE_RETAINED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()

if __name__=='__main__':main()
