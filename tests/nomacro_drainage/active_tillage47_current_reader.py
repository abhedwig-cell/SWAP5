"""Explicit old-producer/current-reader seam; original identities stay immutable."""
from pathlib import Path
import hashlib,json,zipfile
from explicit_bottom9_runtime import m

SHA=lambda b:hashlib.sha256(b).hexdigest()

def guard_inverse(old_bundle,reader_bundle):
 old=json.loads((old_bundle/'BUILD.json').read_bytes())
 changed=[]
 for name in old['identity']['donor_generated']:
  before=(old_bundle/name).read_bytes();after=(reader_bundle/name).read_bytes()
  if before==after:continue
  assert name=='hybrid_tillage_process_state.f90'
  lines=after.splitlines(keepends=True);count=0
  for i,line in enumerate(lines):
   if b"error stop 'Changed immutable tillage event dates'" in line:
    assert line.count(b'Ntill+1)')==2
    lines[i]=line.replace(b'Ntill+1)',b'Ntill)');count+=1
  assert count==2 and b''.join(lines)==before
  changed.append(name)
 assert changed==['hybrid_tillage_process_state.f90']
 return dict(changed_generated_files=changed,exact_two_guard_extensions=True,
             original_BUILD_sha256=SHA((old_bundle/'BUILD.json').read_bytes()),
             reader_BUILD_sha256=SHA((reader_bundle/'BUILD.json').read_bytes()))

def current_origin(inputs,reader,reference,project,prior,full,day,out):
 """Publish one genuinely executed current-build day from verified old native."""
 old=Path(prior['build_root']);old_meta=json.loads((old/'BUILD.json').read_bytes())
 assert SHA((old/'BUILD.json').read_bytes())==prior['actual_BUILD_sha256']
 proof=guard_inverse(old,reader);meta,_=m.validate_bundle(reader,reference,project)
 source=full/f'accepted-column-1-day-{day-1}.zip';source_sha=SHA(source.read_bytes())
 out.mkdir();origin=out/'verified-original'
 receipt=m.h.verify_checkpoint(source,day-1,old_meta['binding'],origin)
 trajectory=out/'current-reader-day';trajectory.mkdir()
 result=m.h.run(m.h.executable(reader,'day_donor'),m.h.executable(reader,'day_kernel'),inputs,trajectory,day,
                checkpoint_day=day-1,origin=origin,origin_receipt=receipt,runtime=True,publish_day=day,
                checkpoint_binding=meta['binding'],model=project.model,project=project)
 assert result['committed_days']==1 and result['first_refusal'] is None
 target=trajectory/f'accepted-column-1-day-{day}.zip'
 with zipfile.ZipFile(target) as z,zipfile.ZipFile(full/f'accepted-column-1-day-{day}.zip') as warm:
  assert json.loads(z.read('checkpoint.json'))['binding']==meta['binding']
  for name in ('macro.bin','result.end'):assert z.read(name)==warm.read(name),name
 assert SHA(source.read_bytes())==source_sha
 proof.update(status='GENUINE_CURRENT_READER_ONE_DAY_POSTIMAGE_EXACT_TO_ORIGINAL_WARM',
              original_producer=prior['actual_binary_producer_source'],original_origin_sha256=source_sha,
              actual_current_origin_sha256=SHA(target.read_bytes()),accepted_reader_days=1,
              full_qualified_periods_reexecuted=0,original_checkpoint_or_BUILD_rebound=False)
 (out/'RESULT.json').write_text(json.dumps(proof,indent=2)+'\n')
 return target,proof
