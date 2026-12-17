"""Literal same-host O0/O2 full joint trajectories; no cross-platform byte claim."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'));H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--O0-bundle',type=Path,required=True);p.add_argument('--O2-bundle',type=Path,required=True);p.add_argument('--O0-prefix',type=Path,required=True);p.add_argument('--O2-prefix',type=Path,required=True);p.add_argument('--O0-run',type=Path,required=True);p.add_argument('--O2-run',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--original-tsum',action='store_true');p.add_argument('--O2-coherent-equivalent',type=Path);a=p.parse_args();j=dict(status='RUNNING',native_images_compared=0,accepted_rows_compared=0,scope='Same actual compiler platform, explicit profile/parameters/period and full soil/crop images. No universal cross-platform native-byte identity.')
 def save():a.output.write_text(json.dumps(j,indent=2)+'\n')
 save()
 try:
  bundles=[a.O0_bundle,a.O2_bundle];runs=[a.O0_run,a.O2_run];prefixes=[a.O0_prefix,a.O2_prefix];meta=[];allrows=[]
  for opt,bundle,run in zip(('O0','O2'),bundles,runs):
   if opt=='O2'and a.O2_coherent_equivalent:
    from coherent_actor14 import verify_equivalent
    m,authority=verify_equivalent(bundle,a.O2_coherent_equivalent)
   elif a.original_tsum:
    from prior_actor14 import verify_prior
    m,authority=verify_prior(bundle)
   else:
    from macro_biology14 import verify_bundle
    m,_=verify_bundle(bundle)
   assert m['build']['optimization']==opt;meta.append(m);result=json.loads((run/'RESULT.json').read_bytes());assert result['status']=='FULL_ORIGINAL_PERIOD_COMPLETED'and result['accepted_day']==481 and result['binding']==m['binding'];allrows.append([json.loads(s)for s in(run/'daily.jsonl').read_text().splitlines()])
  assert meta[0]['project']==meta[1]['project']and meta[0]['sources']==meta[1]['sources']and len(allrows[0])==len(allrows[1])==481
  for day in range(1,482):
   assert allrows[0][day-1]==allrows[1][day-1],('Actual O0/O2 accepted history differs',day);j['accepted_rows_compared']+=1
   for name in('native.bin','native.bin-initial.bin','native.bin-crop.bin','native.bin-crop-initial.bin'):
    from trajectory14 import folder as actual_folder
    data=[(actual_folder(prefix,run,day)/name).read_bytes()for prefix,run in zip(prefixes,runs)];assert data[0]==data[1],('Actual O0/O2 complete native differs',day,name,H(data[0]),H(data[1]));j['native_images_compared']+=1
  j.update(status='ACTUAL_SAME_HOST_FULL481_O0_O2_COMPLETE_JOINT_NATIVE_AND_HISTORY_EXACT_PASS',bindings=[m['binding']for m in meta],all_complete_native_images_exact=True,all_complete_accepted_history_exact=True,compiler_calls=0,model_calls=0)
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'])
if __name__=='__main__':main()
