"""Two authentic positive-exchange/release full periods on original Ubuntu SDK."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
import daily_host as host
import experimental_project as experimental
from ria12_aquifer_terminal_water import POLICY
from aquifer_exchange29_ledger import audit
SHA=lambda raw:hashlib.sha256(raw).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for name in ['inputs','reference-work','build-root','output','oracle']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--optimization',choices=['O0','O2'],required=True)
 p.add_argument('--water-polish-policy',choices=[POLICY,'ria12-aquifer-complete-terminal-configured-dtmax-trial-v2','ria12-aquifer-complete-water-rejected-bracket-trial-v3'],default=POLICY)
 p.add_argument('--cases',nargs='+',choices=['soil-transfer','box-release'],default=['soil-transfer','box-release'])
 p.add_argument('--reuse-aquifer-oracle',type=Path)
 a=p.parse_args();selected_policy=a.water_polish_policy
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 a.output.mkdir();a.build_root.mkdir();q=dict(status='RUNNING_ACTUAL_TWO_ORIGINAL_FULL_AQUIFER_EXCHANGE_CONTEXTS',actual_source=head,actual_controller_sha256=SHA(Path(__file__).read_bytes()),optimization=a.optimization,water_polish_policy=selected_policy,platform='Ubuntu',contexts=[],canonical_admission=False)
 save=lambda:(a.output/'BATCH.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save();started=time.perf_counter()
 def run(script,args,label,timeout=300):
  command=[sys.executable,'-B',str(R/'tests/nomacro_drainage'/script),*map(str,args)]
  with (a.output/(label+'.stdout')).open('xb') as stdout,(a.output/(label+'.stderr')).open('xb') as stderr:
   child=subprocess.run(command,cwd=R,stdout=stdout,stderr=stderr,timeout=timeout)
  child.check_returncode()
 try:
  if a.reuse_aquifer_oracle:
   oracle=a.reuse_aquifer_oracle;original=json.loads((oracle/'RESULT.json').read_bytes())
   assert original['status']=='ACTUAL_ORIGINAL_TTUTIL_AQUIFER_INPUT_READER_BUILT_ZERO_MODEL_DAYS' and original['optimization']==a.optimization
   assert SHA(Path(original['executable']).read_bytes())==original['executable_sha256']
   assert SHA((a.reference_work/'build/ttutil-obj/libttutil.a').read_bytes())==original['actual_original_ttutil_library_sha256']
   q['reused_original_aquifer_oracle']=dict(actual_record_sha256=SHA((oracle/'RESULT.json').read_bytes()),actual_original_binary_producer=original['actual_source'],original_record_and_executable_paths_rewritten=False);save()
  else:
   oracle=a.output/'original-aquifer-reader'
   run('aquifer_exchange29_input_reference.py',['--reference-work',a.reference_work,'--build-root',a.build_root/'original-aquifer-reader','--output',oracle,'--optimization',a.optimization],'original-aquifer-reader')
  assert len(a.cases)==len(set(a.cases))
  q['selected_original_cases']=a.cases;save()
  for case in a.cases:
   inputs=a.inputs/case;profile=a.output/(case+'-first35');full=a.output/(case+'-full');native=a.output/(case+'-native');transactions=a.output/(case+'-public')
   project=experimental.load(inputs,original_output=True,water_polish_policy=selected_policy)
   emission_root=a.output/(case+'-actual-source-emission');emission_root.mkdir()
   emission=host.build(a.reference_work,emission_root,budget_retry=True,shared_pond_transfer=False,refresh_macro_final=False,runtime_checkpoint=True,donor_opt=a.optimization,kernel_opt=a.optimization,project=project,source_only=True)
   assert emission['compiler_executions']==emission['model_executions']==0 and not list(emission_root.glob('*.o'))
   (emission_root/'RESULT.json').write_text(json.dumps(emission,indent=2)+'\n',encoding='utf8')
   run('aquifer_exchange29_runtime.py',['--input',inputs,'--reference-work',a.reference_work,'--build-root',a.build_root/case,'--output',profile,'--optimization',a.optimization,'--days',35,'--time-step-policy','original-adaptive-day-seed-v1','--water-polish-policy',selected_policy],case+'-first35',600)
   short=json.loads((profile/'RESULT.json').read_bytes());assert short['actual_source']==short['actual_binary_producer_source']==head
   meta=json.loads((Path(short['build_root'])/'BUILD.json').read_bytes())['identity'];assert meta['donor_generated']==emission['generated']
   for field,emitted in [('donor_flags','donor_flags'),('donor_objects','unchanged_donor_objects'),('donor_modules','donor_modules'),('ttutil_modules','ttutil_modules'),('ttutil_library','ttutil_library')]:assert meta[field]==emission[emitted]
   short_budget=audit(profile)
   run('aquifer_exchange29_native.py',['--profile',profile,'--reference-work',a.reference_work,'--oracle',a.oracle,'--aquifer-oracle',oracle,'--output',native],case+'-native',300)
   run('aquifer_exchange29_transactions.py',['--profile',profile,'--reference-work',a.reference_work,'--output',transactions,'--origin-day',15],case+'-public',300)
   run('aquifer_exchange29_continue.py',['--profile',profile,'--reference-work',a.reference_work,'--output',full],case+'-full',1500)
   complete=audit(profile,full)
   (a.output/(case+'-independent-ledgers.json')).write_text(json.dumps(dict(short=short_budget,full=complete),indent=2)+'\n',encoding='utf8')
   observed=json.loads((native/'RESULT.json').read_bytes());public=json.loads((transactions/'RESULT.json').read_bytes());assert observed['actual_compiled_native_refusals']==65 and observed['actual_native_own_positives']==2 and len(public['complete_public_native_endpoints'])==4
   q['contexts'].append(dict(case=case,actual_profile_sha256=SHA((profile/'RESULT.json').read_bytes()),actual_BUILD_sha256=short['actual_BUILD_sha256'],actual_full_result_sha256=SHA((full/'RESULT.json').read_bytes()),actual_native_result_sha256=SHA((native/'RESULT.json').read_bytes()),actual_public_result_sha256=SHA((transactions/'RESULT.json').read_bytes()),actual_original_input_inventory=short['input_inventory'],short_budget=short_budget,complete_budget=complete,exact_cold_windows=8,complete_public_native_endpoints=4,native_own_positives=2,compiled_native_refusals=65));save()
   assert head==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
   print('ACTUAL_ORIGINAL_FULL1096_NATIVE_PUBLIC_COMPLETE_LEDGER_PASS',a.optimization,case,flush=True)
  count=len(a.cases);assert len(q['contexts'])==count
  q.update(status=('TWO_ACTUAL_ORIGINAL1096_AQUIFER_EXCHANGE_FULL_COLD_NATIVE_PUBLIC_AND_INDEPENDENT_LEDGER_CONTEXTS_PASS' if count==2 else 'ONE_ACTUAL_SELECTED_ORIGINAL1096_AQUIFER_FULL_COLD_NATIVE_PUBLIC_AND_INDEPENDENT_LEDGER_CONTEXT_PASS'),actual_primary_days=1096*count,actual_exact_cold_windows=8*count,actual_native_own_positives=2*count,actual_compiled_native_refusals=65*count,actual_complete_public_native_endpoints=4*count)
 except Exception as error:q.update(status='FAILED_ACTUAL_ORIGINAL_AQUIFER_EXCHANGE_PORTABLE_NOT_QUALIFIED',error=repr(error));raise
 finally:q['seconds']=time.perf_counter()-started;save()
 print(q['status'],a.optimization,flush=True)

if __name__=='__main__':main()
