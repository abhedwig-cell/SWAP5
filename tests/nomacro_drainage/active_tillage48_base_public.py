"""Current public readers of four already qualified water-boundary contexts.

Run one optimization per process. Original full periods and native identities
stay untouched; changed BUILD bindings require a genuine one-day postimage.
"""
from pathlib import Path
import argparse, hashlib, json, os, subprocess, sys, time
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'tests/nomacro_drainage'))
from active_tillage48_transactions import controls as transactions
from active_tillage48_public_refusals import controls as refusals
SHA=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for name in ('work','evidence','reference-work','cleanup','output'):
  p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--task',required=True);p.add_argument('--optimization',choices=('O0','O2'),required=True)
 a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=R)
 a.output.mkdir();q=dict(status='RUNNING_CURRENT48_BASE_PUBLIC_CONTROLS',actual_source=head,optimization=a.optimization,contexts=[],commands=[],full_qualified_periods_reexecuted=0)
 def save():(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
 def run(cmd,label):
  started=time.perf_counter()
  with (a.output/(label+'.stdout')).open('xb') as out,(a.output/(label+'.stderr')).open('xb') as err:
   child=subprocess.run(list(map(str,cmd)),cwd=R,stdout=out,stderr=err,timeout=300)
  q['commands'].append(dict(command=list(map(str,cmd)),returncode=child.returncode,seconds=time.perf_counter()-started,stdout=label+'.stdout',stderr=label+'.stderr'));save();child.check_returncode()
 save()
 try:
  for bottom,depth,base,policy,day,rebuild in [
   (5,5,'tillage48-targeted-water-','strict-water-always-polish-v1',6,True),
   (2,5,'tillage48-pond-policy-v2-','tillage-strict-water-1e-12-pond-jacobian48-v2',32,True),
   (3,3,'tillage48-cauchy-table-','tillage-cauchy-strict-water-1e-12-pond-jacobian48-v3',9,False),
   (4,3,'tillage48-cauchy-table-','tillage-strict-water-1e-12-pond-jacobian48-v2',19,False)]:
   suffix='v1' if bottom in (2,5) else 'v3'
   oldname=f'{base}{a.optimization}-bottom{bottom}-{suffix}'
   profile=a.evidence/(oldname+'-35day');prior=json.loads((profile/'RESULT.json').read_bytes())
   inputs=Path(prior['input_root']);assert inputs.name==f'model1-redist2-calendar-depths{depth}-drain0-bottom{bottom}'
   bundle=Path(prior['build_root'])
   if rebuild:
    label=f'tillage48-current-reader-{a.optimization}-bottom{bottom}-v1'
    allocation=subprocess.run([sys.executable,'-B',str(a.cleanup),'allocate','--task',a.task,'--kind','build','--variant',a.optimization,'--name',label,'--source-ref',head,'--recipe',str(Path(__file__))+' genuine current-reader build; exact retained generated source/provider/flags/input proof; one-day native origin and public transactions; no full period replay'],capture_output=True,check=True)
    root=Path(json.loads(allocation.stdout)['path']);assert root==a.work/label;bundle=root/'bundle'
    run([sys.executable,'-B',R/'tools/solute/run_water.py','--model','HYBRID_NOMACRO_WATER','--experimental-project',inputs,'--original-output','--experimental-tillage-reference','tillage-saturated-redistribution-reference48-v1','--experimental-time-step-policy','configured-dtmax-physical-growth-v2','--experimental-water-polish-policy',policy,'--reference-work',a.reference_work,'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',bundle],f'bottom{bottom}-build')
   t=transactions(inputs,bundle,a.reference_work,profile,a.output/f'bottom{bottom}-transactions',day,policy)
   f=refusals(inputs,bundle,a.reference_work,Path(t['actual_current_reader_checkpoint']),a.output/f'bottom{bottom}-refusals',False,day+1,policy)
   q['contexts'].append(dict(bottom=bottom,depth=depth,policy=policy,actual_original_producer=prior['actual_binary_producer_source'],actual_original_BUILD_sha256=prior['actual_BUILD_sha256'],actual_reader_bundle=str(bundle),actual_reader_BUILD_sha256=SHA((bundle/'BUILD.json').read_bytes()),reader_recompiled=rebuild,transactions=t,refusals=f));save()
   print('CURRENT48_PUBLIC_TRANSACTIONS_AND_EARLY_FORGERY_REFUSALS_PASS',a.optimization,bottom,flush=True)
  q['status']='FOUR_CURRENT48_PUBLIC_CONTEXTS_TRANSACTIONS_AND_EARLY_FORGERY_REFUSALS_PASS';save()
 except Exception as error:q.update(status='FAILED_CURRENT48_BASE_PUBLIC_CONTROLS',error=repr(error));save();raise
 assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()==head

if __name__=='__main__':main()
