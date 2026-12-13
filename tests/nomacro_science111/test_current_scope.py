"""Coherent scientific-source, custody, role, count and promotion attacks."""
import argparse,copy,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git,blobs
from tests.nomacro_science111 import current_scope as s

def controls(output=None):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');now=s.tree(actor);paths=sorted(set(s.fixed_source())|s.DISPATCH|s.META|{s.CONTRACT,'integration/nomacro-science111/CURRENT_CUSTODY_V1.json'});bodies=blobs(actor,paths);s.validate(now,bodies.__getitem__);refused=[]
 def bad(name,changes,addition=None):
  n=dict(now);b=dict(bodies)
  for p,body in changes.items():n[p]=s.blob_entry(body);b[p]=body
  if addition:p,body=addition;n[p]=s.blob_entry(body);b[p]=body
  try:s.validate(n,b.__getitem__)
  except (AssertionError,KeyError):refused.append(name)
  else:raise AssertionError(('Accepted invalid scientific source/role',name))
 for p in sorted(s.fixed_source()):
  changed=bodies[p]+b'\nUNQUALIFIED_COHERENT_SOURCE_CHANGE\n';c=json.loads(bodies[s.CONTRACT]);c['fixed_source_sha256'][p]=s.H(changed);bad('coherent-source-hash-forgery:'+p,{p:changed,s.CONTRACT:json.dumps(c).encode()})
 p='tests/nomacro_science111/ledger.py'
 for old,new,name in [(b"D('1e-9')",b"D('1e-6')",'loosen-fixed-prefix-gate'),(b'observed_external=-independent',b'observed_external=independent','reverse-physical-export'),(b'origin=initial+',b'origin=stock-net+','hide-initial-stock')]:
  changed=bodies[p].replace(old,new);assert changed!=bodies[p];c=json.loads(bodies[s.CONTRACT]);c['fixed_source_sha256'][p]=s.H(changed);bad('coherent-'+name,{p:changed,s.CONTRACT:json.dumps(c).encode()})
 p='tests/nomacro_science111/fresh.py';changed=bodies[p].replace(b'book=audit(directory,origin,final)',b'book=expected');assert changed!=bodies[p];c=json.loads(bodies[s.CONTRACT]);c['fixed_source_sha256'][p]=s.H(changed);bad('coherent-independent-reader-omission',{p:changed,s.CONTRACT:json.dumps(c).encode()})
 p='tests/nomacro_science111/original.py';changed=bodies[p].replace(b"assert len(body)==index['bytes'] and H(body)==index['sha256']",b'assert True');assert changed!=bodies[p];c=json.loads(bodies[s.CONTRACT]);c['fixed_source_sha256'][p]=s.H(changed);bad('coherent-original-byte-part-custody-omission',{p:changed,s.CONTRACT:json.dumps(c).encode()})
 status='integration/nomacro-science111/STATUS.json'
 for field,value in [('whole_SWAP_energy_qualified',True),('scientific_equivalence','PASS'),('current_E26_runtime_qualified',True),('strict_private_B1_rollback_qualified',True),('actual_thermal_prefixes',True),('actual_completed_export_prefixes',False),('active_interpretation_refusals',1),('zero_export_NOT_APPLICABLE_nonPASS',0),('excluded_pair_actual_selections',1),('root_task_active',1)]:
  q=json.loads(bodies[status]);q[field]=value;bad('scientific-fact-role-type-or-promotion:'+field,{status:json.dumps(q).encode()})
 custody='integration/nomacro-science111/CURRENT_CUSTODY_V1.json'
 for key in ['original111','unchanged_science110_metadata_admission']:
  for field,value in [('sha256','0'*64),('data','0'*40),('bytes',True)]:
   q=copy.deepcopy(s.expected_custody());q[key][field]=value;c=json.loads(bodies[s.CONTRACT]);c['scientific_custody']=q;bad('coherent-custody:'+key+':'+field,{custody:json.dumps(q).encode(),s.CONTRACT:json.dumps(c).encode()})
 for p in sorted(s.DISPATCH):bad('changed-prior-dispatch:'+p,{p:bodies[p]+b'\n# FOREIGN_SOURCE_OWNER\n'})
 for p in ['integration/nomacro-science111/CANONICAL_ADMISSION_RECEIPT.json','integration/nomacro-science111/CI_CUSTODY.json']:
  bad('premature-admission:'+p,{p:json.dumps(dict(stage='CANONICAL_ADMITTED',whole_SWAP_energy_qualified=True)).encode()});q=s.pending_receipt();q['root_task_active']=1;bad('receipt-Boolean-not-integer:'+p,{p:json.dumps(q).encode()})
 bad('uncontracted-recovery-promotion',{'integration/nomacro-science111/RECOVERY.md':b'GENERAL_SCIENTIFIC_EQUIVALENCE_PASS\n'});bad('uncontracted-new-model',{},('tests/nomacro_science111/foreign.f90',b'changed'))
 assert len(refused)==len(set(refused));assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 r=dict(status='CURRENT111_COHERENT_SOURCE_CUSTODY_TYPE_FAILURE_ROLE_AND_PREMATURE_PROMOTION_CONTROLS_PASS',actual_head=actor,count=len(refused),refused=refused,source_and_raw_bytes_unchanged=True,Git_objects_written=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 if output:output.write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps(dict(status=r['status'],count=r['count'])));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path);controls(p.parse_args().output)
