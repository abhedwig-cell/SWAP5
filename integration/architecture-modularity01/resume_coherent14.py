"""One explicit, source/image-proved scientific test resumption after censoring.

Produces a distinct test capsule and retains the original refusal and bindings.
The public application itself continues to reject all wrong-build checkpoints.
"""
import argparse,hashlib,json,os,subprocess,sys,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
from macro_biology14 import verify_bundle,joint_checkpoint
from coherent_actor14 import verify_equivalent
from audit_biology14 import audit
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for name in('previous','current','previous-prefix','current-prefix','run','output'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();old,proof=verify_equivalent(a.previous,a.current);new,_=verify_bundle(a.current)
 assert not a.output.exists()
 for day in(1,2):
  for name in('native.bin','native.bin-initial.bin','native.bin-crop.bin','native.bin-crop-initial.bin'):
   assert(a.previous_prefix/f'day-{day:04d}'/name).read_bytes()==(a.current_prefix/f'day-{day:04d}'/name).read_bytes()
 assert(a.previous_prefix/'daily.jsonl').read_bytes()==(a.current_prefix/'daily.jsonl').read_bytes()
 result=json.loads((a.run/'RESULT.json').read_bytes());assert result['status']=='NATIVE_CENSORED'and result['binding']==old['binding']
 audited=audit(a.previous,a.previous_prefix,a.run,False,False,a.current);assert audited['status']=='ACTUAL_PREFIX_READBACK_PASS'
 with zipfile.ZipFile(a.run/'latest-accepted.zip')as z:base=json.loads(z.read('record.json'));soil=z.read('native.bin');crop=z.read('biology.bin')
 assert base['day']==result['accepted_day']==len(base['rows'])and base['binding']==old['binding']
 last=a.run/f"day-{base['day']:04d}";assert soil==(last/'native.bin').read_bytes()and crop==(last/'native.bin-crop.bin').read_bytes()
 seed=a.output.with_suffix('.seed.zip');record=dict(base,binding=new['binding']);joint_checkpoint(seed,last/'native.bin',last/'native.bin-crop.bin',record)
 receipt=dict(role='EXACT_IMAGE_TEST_ONLY_WOFOST_RESUMPTION_NOT_NEW_FULL_RUN',through_day=base['day'],previous_run=str(a.run.resolve()),previous_prefix=str(a.previous_prefix.resolve()),source_and_execution_image_authority=proof,all_accepted_prior_days_readback=audited,original_capsule_sha256=H((a.run/'latest-accepted.zip').read_bytes()),distinct_test_seed_sha256=H(seed.read_bytes()),current_first_two_complete_joint_native_days_and_history_exact=True,original_capsule_unchanged=True,public_wrong_build_fence_unchanged=True)
 authority=a.output.with_suffix('.authority.json');authority.write_text(json.dumps(receipt,indent=2)+'\n')
 argv=[sys.executable,'-B',R/'tools/solute/run_water.py','--macro-v5-crop-project','--full-seasons','--macro-biology','wofost','--build-bundle',a.current,'--restart',seed,'--output',a.output]
 with a.output.with_suffix('.stdout').open('wb')as so,a.output.with_suffix('.stderr').open('wb')as se:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=so,stderr=se,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
 receipt['actual_resumption_returncode']=q.returncode
 if a.output.exists():(a.output/'INHERITED_SEGMENT14.json').write_text(json.dumps(receipt,indent=2)+'\n')
 authority.write_text(json.dumps(receipt,indent=2)+'\n');raise SystemExit(q.returncode)
if __name__=='__main__':main()
