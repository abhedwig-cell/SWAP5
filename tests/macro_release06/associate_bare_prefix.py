"""Explicit execution association, never a new/native-state producer claim."""
import argparse,hashlib,json,os,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--old-build',type=Path,required=True);p.add_argument('--new-build',type=Path,required=True);p.add_argument('--checkpoint',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
old=json.loads((a.old_build/'APPLICATION.json').read_text());new=json.loads((a.new_build/'APPLICATION.json').read_text());assert old['project']==new['project']and old['host_sources']==new['host_sources']
assert old['build']['compiler_sha256']==new['build']['compiler_sha256']and old['build']['optimization']==new['build']['optimization']
old_rows={r['source']:r for r in old['build']['compile']};new_rows={r['source']:r for r in new['build']['compile']};assert set(old_rows)==set(new_rows)
changed=[p for p in old_rows if old_rows[p]['source_sha256']!=new_rows[p]['source_sha256']];assert changed==['src/adapter/mod_fmr_project_sources.f90']
ref=old['build']['source_head'];before=subprocess.check_output(['git','show',ref+':'+changed[0]],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'}).decode();after=(ROOT/changed[0]).read_text()
block="""  if(allocated(crop%forcing%cumulative_root_fraction))then
   f%substep_root%request%cumulative_root_fraction=crop%forcing%cumulative_root_fraction
  else
   ! An inactive calendar view deliberately has no root CDF. Never read an
   ! unallocated array or keep the preceding crop's CDF in the cloned request.
   if(crop%crop_active.or.crop%forcing%rooted_nodes/=0.or.dry%potential_transpiration_cm_per_day/=0d0)return
   if(allocated(f%substep_root%request%cumulative_root_fraction))deallocate(f%substep_root%request%cumulative_root_fraction)
  endif
"""
assert after.count(block)==1 and after.replace(block,'  f%substep_root%request%cumulative_root_fraction=crop%forcing%cumulative_root_fraction\n')==before
for r in(old,new):assert H(Path(r['build']['executable']).read_bytes())==r['build']['executable_sha256']
with zipfile.ZipFile(a.checkpoint)as z:
 assert set(z.namelist())=={'native.bin','record.json'};native=z.read('native.bin');record=json.loads(z.read('record.json'))
assert record['day']==232 and len(record['rows'])==232 and record['binding']==old['binding']and record['native_sha256']==H(native)
# This exact source calendar prefix is entirely inside crop1, ending only after
# its already committed harvest event. No old bare proposal was accepted.
assert new['project']['calendar'][0][:2]==['1998-01-01','1998-08-20']
association=dict(role='ALLOCATION_ONLY_SOURCE_COMPATIBLE_EXECUTION_ASSOCIATION_NOT_RELABELLING_PREFIX',origin_checkpoint_sha256=H(a.checkpoint.read_bytes()),origin_binding=old['binding'],origin_build_source=old['build']['source_head'],origin_executable_sha256=old['build']['executable_sha256'],continuation_binding=new['binding'],continuation_build_source=new['build']['source_head'],continuation_executable_sha256=new['build']['executable_sha256'],native_sha256=H(native),accepted_prefix=[0,232],prefix_scope='Active crop1 and completed first harvest; never entered the absent-CDF branch. Original day233failure stays refused.',all_other_compiled_source_images_literal=True,exact_allocation_guard_inverse=True,physical_state_or_flux_edits=False)
original=json.loads(json.dumps(record));record.update(binding=new['binding'],execution_association=association,original_prefix_record=original)
with zipfile.ZipFile(a.output,'x',compression=zipfile.ZIP_DEFLATED)as z:z.writestr('native.bin',native);z.writestr('record.json',json.dumps(record,sort_keys=True)+'\n')
a.output.with_suffix('.association.json').write_text(json.dumps(association,indent=2)+'\n');print(json.dumps(association))
