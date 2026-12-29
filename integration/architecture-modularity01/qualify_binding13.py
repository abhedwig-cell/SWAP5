"""Qualify the stricter source fingerprint without replaying identical seasons."""
import argparse,hashlib,json,os,shutil,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=R/'integration/architecture-modularity01';sys.path.insert(0,str(R/'app/hybrid_water'))
import macro_season13 as season
from binding_impact13 import verify_previous,verify_compiled_identity
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('--previous-bundle',type=Path,required=True);p.add_argument('--previous-prefix',type=Path,required=True);p.add_argument('--previous-work',type=Path,required=True);p.add_argument('--input',type=Path,required=True);p.add_argument('--reference-root',type=Path);p.add_argument('--reference-zip',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(exist_ok=True);out=a.output;report=out/'BINDING_REPORT13.json';assert not report.exists();old,proof=verify_previous(a.previous_bundle);opt=old['build']['optimization'];j=dict(status='RUNNING',opt=opt,head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),impact=proof,events=[],full_model_replays=0)
 def save():report.write_text(json.dumps(j,indent=2)+'\n')
 def call(label,argv):
  tick=time.monotonic()
  with(out/(label+'.stdout')).open('wb')as stdout,(out/(label+'.stderr')).open('wb')as stderr:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=stdout,stderr=stderr,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'})
  j['events'].append(dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,orchestration_seconds=time.monotonic()-tick));save();assert q.returncode==0,label
 save()
 try:
  bundle=out/'bundle';call('normal-current-binding-build',[sys.executable,'-B',R/'tools/solute/run_water.py','--macro-v5-crop-project','--full-seasons','--build-only','--input',a.input,'--output',bundle,'--kernel-opt',opt,'--reuse-record',a.previous_bundle/'native-build/BUILD.json'])
  j['compiled_identity']=verify_compiled_identity(a.previous_bundle,bundle);new,_=season.verify_bundle(bundle);assert new['binding']!=old['binding'];j['current_binding']=new['binding'];save()
  # A separate exact source installation image tests the real hash validator;
  # never edit a live producer/validator during another qualification run.
  image=out/'source-installation-image';image.mkdir();paths=set(new['host_sources'])|{r['source']for r in new['build']['compile']}
  for name in paths:
   target=image/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((R/name).read_bytes())
  actual_root=season.ROOT
  try:
   season.ROOT=image;season.verify_bundle(bundle);target=image/'app/hybrid_water/native_inventory.py';target.write_bytes(target.read_bytes()+b'\n# actual isolated source mutation negative13\n')
   try:season.verify_bundle(bundle)
   except ValueError as e:
    assert str(e)=='Changed normalized host app/hybrid_water/native_inventory.py';(out/'ALTERED_RUNTIME_INVENTORY13.py').write_bytes(target.read_bytes());j['new_validator_mutation_refusal']=dict(reason=str(e),native_calls=0,compiler_calls=0,positive_installation_verified_first=True,mutated_body_sha256=H(target.read_bytes()))
   else:raise AssertionError('Changed inventory validator accepted')
  finally:season.ROOT=actual_root
  # Old incomplete source fingerprints are rejected, not silently rewritten.
  target=out/'old-fingerprint-output';argv=[sys.executable,'-B',R/'tools/solute/run_water.py','--macro-v5-crop-phase','--full-seasons','--build-bundle',a.previous_bundle,'--days',2,'--output',target];q=subprocess.run(list(map(str,argv)),cwd=R,capture_output=True,timeout=20);(out/'old-fingerprint.stdout').write_bytes(q.stdout);(out/'old-fingerprint.stderr').write_bytes(q.stderr);assert q.returncode!=0 and not target.exists();j['old_incomplete_fingerprint_refused']=dict(returncode=q.returncode,native_calls=0);save()
  call('current-normal-binding-focus',[sys.executable,'-B',D/'focus_normalized13.py','--bundle',bundle,'--input',a.input,'--work',out])
  for day in(1,2):
   for name in('native.bin','native.bin-initial.bin'):assert(out/'pilot-two-days'/f'day-{day:04d}'/name).read_bytes()==(a.previous_prefix/f'day-{day:04d}'/name).read_bytes()
  audit=out/'INHERITED_FULL_REVALIDATION13.json';args=['--reference-root',a.reference_root]if a.reference_root else['--reference-zip',a.reference_zip];assert args[1]
  call('all-retained-full481-current-validator-readback',[sys.executable,'-B',D/'audit_normalized13.py','--bundle',bundle,'--previous-bundle',a.previous_bundle,'--prefix',a.previous_prefix,'--work',a.previous_work,*args,'--output',audit,'--views-output',out/'INHERITED_SEASON_VIEWS13.json'])
  result=json.loads(audit.read_text());assert result['status']=='ACTUAL_FULL_NORMALIZED_ACTIVE_SEASONS_SOURCE_NATIVE_MASS_ROLLBACK_COLD_AUDIT_PASS'and result['current_inventory_validator_full_readback']['native_images']==962;assert result['validation_binding_extension']['fresh_current_head_full_model_claim']==False
  j.update(status='ACTUAL_COMPLETE_RUNTIME_BINDING_EXTENSION_FOCUSED_AND_RETAINED_FULL_SEASON_REVALIDATION_PASS',fresh_two_day_and_own_cold_native_exact_to_actual_full_trajectory=True,all_unchanged_full481_physics_revalidated=True,all_old_raw_bundles_capsules_and_bindings_preserved=True,model_replay_scope='Only actual current first-two-day/own-cold/rollback acceptance seam; no duplicated full481 or fabricated current-head seasonal run.')
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'],opt,flush=True)
if __name__=='__main__':main()
