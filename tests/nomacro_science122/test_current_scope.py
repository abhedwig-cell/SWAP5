"""Coherent source, caloric/input identity, custody, role and promotion attacks."""
import argparse,copy,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git,blobs
from tests.nomacro_science122 import current_scope as s
def controls(output=None):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');now=s.tree(actor);paths=sorted(set(s.fixed_source())|s.DISPATCH|s.META|{s.CONTRACT,'integration/nomacro-science122/CURRENT_CUSTODY_V1.json'});bodies=blobs(actor,paths);s.validate(now,bodies.__getitem__);refused=[]
 def bad(name,changes,addition=None):
  n=dict(now);b=dict(bodies)
  for p,body in changes.items():n[p]=s.blob_entry(body);b[p]=body
  if addition:p,body=addition;n[p]=s.blob_entry(body);b[p]=body
  try:s.validate(n,b.__getitem__)
  except (AssertionError,KeyError):refused.append(name)
  else:raise AssertionError(('Accepted invalid source, coupling, role or promotion',name))
 for p in sorted(s.fixed_source()):
  changed=bodies[p]+b'\nUNQUALIFIED_COHERENT_SOURCE_CHANGE\n';c=json.loads(bodies[s.CONTRACT]);c['fixed_source_sha256'][p]=s.H(changed);bad('coherent-source-hash-forgery:'+p,{p:changed,s.CONTRACT:json.dumps(c).encode()})
 status='integration/nomacro-science122/STATUS.json'
 for field,value in [('whole_SWAP_energy_qualified',True),('whole_crop_energy_qualified',True),('historical_scientific_equivalence','PASS'),('production_default_B1_patch_selected',True),('joint_native_publication_qualified',False),('selected_compiler_flags_unchanged',False),('same_legacy_worker_private_heap_restored',True),('total_profiles',5),('excluded_pair_actual_selections',1),('root_task_active',1),('canonical_admitted',True)]:
  q=json.loads(bodies[status]);q[field]=value;bad('scientific-fact-role-type-or-promotion:'+field,{status:json.dumps(q).encode()})
 for field in json.loads(bodies[status])['total_counts']:
  for value in [False,-1]:
   q=json.loads(bodies[status]);q['total_counts'][field]=value;bad('aggregate-count-type-or-value:'+field+':'+str(value),{status:json.dumps(q).encode()})
 custody='integration/nomacro-science122/CURRENT_CUSTODY_V1.json'
 for key in ['local_native_publication122','native_original_publication122','previous_actual121_recovery']:
  for field,value in [('sha256','0'*64),('data','0'*40),('bytes',True)]:
   q=copy.deepcopy(s.expected_custody());q[key][field]=value;c=json.loads(bodies[s.CONTRACT]);c['scientific_custody']=q;bad('coherent-custody:'+key+':'+field,{custody:json.dumps(q).encode(),s.CONTRACT:json.dumps(c).encode()})
 for key in ['local_native_publication122','native_original_publication122','previous_actual121_recovery']:
  q=copy.deepcopy(s.expected_custody());q[key]['sha256']='0'*64;c=json.loads(bodies[s.CONTRACT]);c['scientific_custody']=q;bad('coherent-original-role-and-custody:'+key,{custody:json.dumps(q).encode(),s.CONTRACT:json.dumps(c).encode()})
 for p in sorted(s.DISPATCH):bad('changed-prior-dispatch:'+p,{p:bodies[p]+b'\n# FOREIGN_SOURCE_OWNER\n'})
 for p in ['tests/nomacro_science121/verify.py','tests/nomacro_science117/verify.py']:
  bad('project-old-sealed-owner:'+p,{p:git('show',s.BASE+':'+p)+b'\n# NEW_HEAD_PROJECTION\n'})
 for p in ['integration/nomacro-science122/CANONICAL_ADMISSION_RECEIPT.json','integration/nomacro-science122/CI_CUSTODY.json']:
  bad('premature-admission:'+p,{p:json.dumps(dict(stage='CANONICAL_ADMITTED',whole_SWAP_energy_qualified=True)).encode()});q=s.pending_receipt();q['root_task_active']=1;bad('receipt-Boolean-not-integer:'+p,{p:json.dumps(q).encode()})
 bad('uncontracted-recovery-promotion',{'integration/nomacro-science122/RECOVERY.md':b'GENERAL_SCIENTIFIC_EQUIVALENCE_PASS\n'});bad('uncontracted-new-model',{},('src/process/foreign122.f90',b'changed'));assert len(refused)==len(set(refused));assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 q=dict(status='CURRENT122_COHERENT_SOURCE_COUPLING_CALORIC_CUSTODY_TYPE_AND_PROMOTION_CONTROLS_PASS',actual_head=actor,count=len(refused),refused=refused,source_and_raw_bytes_unchanged=True,Git_objects_written=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 if output:output.write_text(json.dumps(q,indent=2)+'\n')
 print(json.dumps(dict(status=q['status'],count=q['count'])));return q
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path);controls(p.parse_args().output)
