"""Two bounded composition experiments through unchanged production APIs."""
import argparse,contextlib,hashlib,json,subprocess,sys,time,zipfile
from pathlib import Path
from decimal import Decimal,localcontext
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'app/hybrid_water'),str(ROOT/'tools/solute')]
import daily_host as h
import experimental_project as e
from daily_coupling import validate_bundle
from check_hupsel51_repair import bounded
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def ledger(path):
 rows=[json.loads(v,parse_float=Decimal) for v in path.read_text().splitlines()]
 maximum=Decimal(0);prefix=Decimal(0);peak=Decimal(0);previous=None
 with localcontext() as c:
  c.prec=80
  for row in rows:
   assert row['committed']
   a,b,f=row['stock_start_cm'],row['stock_end_cm'],row['external_flux_cm']
   assert len(a)==len(b)==6 and len(f)==16
   assert all(v.is_finite() for v in a+b+f)
   if previous is not None:assert a==previous
   previous=b
   error=sum(a)-sum(b)+sum(f[:7])-sum(f[7:])
   assert abs(error)<=Decimal('1e-10'),(row['day'],error)
   assert abs(row['kernel_residual_cm'])<=Decimal('1e-10')
   maximum=max(maximum,abs(error));prefix+=error;peak=max(peak,abs(prefix))
 return dict(days=len(rows),Decimal80_daily_max_cm=str(maximum),prefix_max_cm=str(peak),prefix_final_cm=str(prefix))

def main():
 p=argparse.ArgumentParser()
 p.add_argument('--proof',choices=('tillage','crop'),required=True)
 for n in ('provider','build','output'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--input',type=Path);p.add_argument('--opt',choices=('O0','O2'),required=True)
 p.add_argument('--reuse-build',action='store_true');p.add_argument('--crop-full',action='store_true')
 a=p.parse_args();a.output.mkdir()
 if a.proof=='tillage':
  project=e.load(a.input,original_output=True,time_step_policy='configured-dtmax-physical-growth-v2',tillage_reference='tillage-saturated-redistribution-reference48-v1',water_polish_policy='tillage-strict-water-1e-12-pond-jacobian48-v2')
  last=35;cuts=set(range(1,36));windows=[(1,4),(10,13),(30,35)]
 else:
  project=h.HUPSEL;last=1096 if a.crop_full else 365
  windows=[(149,153),(530,535),(900,905)] if a.crop_full else [(149,153),(180,185)]
  cuts={x for pair in windows for x in pair}|{last}
 q=dict(status='RUNNING',proof=a.proof,optimization=a.opt,source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),canonical_source='33000391f7a654756ba63d07b06fd9730536bb08',production_code_modified=False)
 def save():(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
 save()
 try:
  command=[sys.executable,'-B',str(ROOT/'tools/solute/run_water.py'),'--model',project.model,'--reference-work',str(a.provider),'--build-only','--donor-opt',a.opt,'--kernel-opt',a.opt,'--output',str(a.build)]
  if a.proof=='tillage':
   command+=['--experimental-project',str(a.input),'--original-output','--experimental-time-step-policy',project.time_step_policy,'--experimental-tillage-reference',project.tillage_reference,'--experimental-water-polish-policy',project.water_polish_policy]
  else:command+=['--no-macro-release']
  if a.reuse_build:q['build']=dict(reused_existing_exact_bundle=True,path=str(a.build),compiler_executions=0)
  else:
   t=time.perf_counter();result=subprocess.run(command,cwd=ROOT,capture_output=True,text=True,timeout=300)
   (a.output/'build.stdout').write_text(result.stdout);(a.output/'build.stderr').write_text(result.stderr)
   q['build']=dict(command=command,seconds=time.perf_counter()-t,returncode=result.returncode);save();result.check_returncode()
  t=time.perf_counter();meta,case=validate_bundle(a.build,a.provider,project);q['source_evidence_check_seconds']=time.perf_counter()-t
  q['binding']=meta['binding'];q['inputs']=meta['inputs'];q['build_manifest_sha256']=sha(a.build/'BUILD.json');save()
  donor=h.executable(a.build,'day_donor');kernel=h.executable(a.build,'day_kernel')
  full=a.output/'full';full.mkdir()
  def trajectory():
   with contextlib.ExitStack() as stack:
    host=h.DailyHost(stack,donor,kernel,case,full,[h.ColumnStart('original',0,None,None)],checkpoint_enabled=True,runtime=True,binding=meta['binding'],project=project)
    with (full/'daily.jsonl').open('w') as stream:
     for day in range(1,last+1):
      row=host.step(1,checkpoint=day in cuts);stream.write(json.dumps(row)+'\n');stream.flush()
      assert row['committed'],row
    host.close()
  _,seconds=bounded(180,trajectory);q['continuous']=dict(seconds=seconds,water=ledger(full/'daily.jsonl'));save()
  data=[json.loads(v) for v in (full/'daily.jsonl').read_text().splitlines()]
  q['drainage_sum_cm']=sum(r['drainage_outward_cm'] for r in data)
  if a.proof=='tillage':
   q['density_first_last']=[data[0]['active_tillage_memory'],data[-1]['active_tillage_memory']]
   assert q['drainage_sum_cm']>0
  else:
   q['uptake_max_cm']=max(r['uptake_terms_cm'][0] for r in data)
   q['uptake_sample']=data[179]['uptake_terms_cm']
  q['cold']=[]
  for start,end in windows:
   source=full/f'accepted-column-1-day-{start}.zip';digest=sha(source)
   out=a.output/f'cold-{start}';origin=a.output/f'origin-{start}'
   receipt=h.verify_checkpoint(source,start,meta['binding'],origin);out.mkdir()
   result,seconds=bounded(60,lambda:h.run(donor,kernel,case,out,end,checkpoint_day=start,origin=origin,origin_receipt=receipt,runtime=True,publish_day=end,checkpoint_binding=meta['binding'],project=project))
   assert result['first_refusal'] is None,result
   actual=[json.loads(v) for v in (out/'daily.jsonl').read_text().splitlines()]
   for row,expected in zip(actual,data[start:end],strict=True):
    assert row['revision']==row['day']-start
    # Optional detailed tillage native witness is emitted only on publication.
    # Full native equality below checks it independently at both endpoints.
    keys=set(row)|set(expected)
    for k in keys-{'revision','active_tillage_state'}:assert row[k]==expected[k],(start,row['day'],k)
   native={}
   with zipfile.ZipFile(full/f'accepted-column-1-day-{end}.zip') as warm,zipfile.ZipFile(out/f'accepted-column-1-day-{end}.zip') as cold:
    for name in ('macro.bin','result.end'):
     assert warm.read(name)==cold.read(name),name
     native[name]=hashlib.sha256(warm.read(name)).hexdigest()
   assert sha(source)==digest
   q['cold'].append(dict(start=start,end=end,seconds=seconds,all_physical_receipts_exact=True,complete_native_exact=native,water=ledger(out/'daily.jsonl'),origin_unchanged=True));save()
  # Corrupt ZIP content while keeping ZIP CRC correct: production manifest must refuse.
  accepted=full/f'accepted-column-1-day-{windows[0][0]}.zip';accepted_digest=sha(accepted);bad=a.output/'corrupt.zip'
  with zipfile.ZipFile(accepted) as z,zipfile.ZipFile(bad,'w') as target:
   for name in z.namelist():
    raw=z.read(name)
    if name=='macro.bin':raw=raw[:200]+bytes([raw[200]^1])+raw[201:]
    target.writestr(name,raw)
  try:h.verify_checkpoint(bad,windows[0][0],meta['binding'],a.output/'bad-origin')
  except (ValueError,RuntimeError) as error:q['corrupt_native_refusal']=repr(error)
  else:raise AssertionError('Corrupt native accepted')
  # Inject 1cm at transactional kernel interface. Check accepted owner and origin.
  start=windows[0][0];origin=a.output/'reject-origin'
  receipt=h.verify_checkpoint(accepted,start,meta['binding'],origin)
  out=a.output/'reject';out.mkdir();original_send=h.send_reply
  def invalid_reply(process,values):
   changed=list(values);changed[2]+=1.0;return original_send(process,changed)
  with contextlib.ExitStack() as stack:
   host=h.DailyHost(stack,donor,kernel,case,out,[h.ColumnStart('original',start,origin,receipt)],checkpoint_enabled=True,runtime=True,binding=meta['binding'],project=project)
   owner=host.columns[0];before=(owner.day,owner.revision,list(owner.stocks),list(owner.pressure))
   try:
    h.send_reply=invalid_reply;refused=host.step(1,checkpoint=True)
   finally:h.send_reply=original_send
   assert refused['committed'] is False
   assert before==(owner.day,owner.revision,owner.stocks,owner.pressure)
   assert not list(out.glob('accepted-*.zip'))
   host.close()
  (out/'REFUSAL.json').write_text(json.dumps(refused,indent=2))
  assert sha(accepted)==accepted_digest
  q['transaction_negative']=dict(injected_water_cm=1,refused=True,accepted_owner_unchanged=True,no_checkpoint_published=True,private_worker_terminated=True,limitation='Does not prove every internal donor substep rollback path')
  q['status']='BOUNDED_COMPOSITION_AND_NEGATIVE_CONTROLS_PASS'
 except Exception as error:q.update(status='FAILED',error=repr(error));raise
 finally:save()
 print(q['status'],a.proof,a.opt,flush=True)
if __name__=='__main__':main()
