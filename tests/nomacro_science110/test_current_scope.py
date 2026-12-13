"""Coherent source, scientific role, type, custody and premature-promotion attacks."""
import argparse,copy,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git,blobs
from tests.nomacro_science110 import current_scope as s

def controls(output=None):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');now=s.tree(actor);path_status='integration/nomacro-science110/STATUS.json';path_custody='integration/nomacro-science110/CURRENT_CUSTODY_V1.json'
 cases=['app/soil_energy08/original_project.py', 'app/soil_energy08/water_acceptance.py', 'app/soil_energy08/original_temperature.f90', 'src/process/mod_soil_energy08.f90', 'src/process/mod_soil_canopy_energy20.f90', 'app/soil_energy24/original_project.py', 'app/hybrid_water/original_output.py', 'reference/swap-4.3.1/source-archives/SWAP.ZIP', 'app/soil_energy105/private_source.py', 'app/soil_energy105/bridge_source.py', 'app/soil_energy105/backend.py', 'tests/nomacro_science110/evidence.py', 'tests/nomacro_science106/ledger.py', 'tests/nomacro_science106/activity.py', 'tests/nomacro_science106/classify.py', 'tests/nomacro_science107/read_callback.py', 'tests/nomacro_science105/evidence.py', 'integration/nomacro-science110/CURRENT_CUSTODY_V1.json', 'tests/nomacro_science105/verify.py']
 cases+=['app/soil_energy107/bridge_source.py','tests/nomacro_science107/callback.py','tests/nomacro_science107/driver_source.py','tests/nomacro_science107/fresh.py','tests/nomacro_science107/native_callback.py']
 cases+=['app/soil_energy108/original_project.py','app/soil_energy108/backend.py','tests/nomacro_science108/application.py','tests/nomacro_science108/rollback.py','tests/nomacro_science108/witness.py','tests/nomacro_science108/inspect.py','tests/nomacro_science108/fresh_native.py','integration/nomacro-science108/INPUT_ROLE_CUSTODY_V1.json']
 cases+=['tests/nomacro_science110/fresh.py','tests/nomacro_energy08/audit.py','reference/soil-energy08/oracle.py']
 cases+=['app/soil_energy110/original_project.py','app/soil_energy110/backend.py','app/soil_energy110/bridge_source.py','tests/nomacro_science110/views.py','tests/nomacro_science110/ledger.py','tests/nomacro_science110/driver_source.py','tests/nomacro_science110/bare_driver_source.py','tests/nomacro_science110/native_reuse.py','tests/nomacro_science110/continue110.py','integration/nomacro-science110/QUALIFIED110_V1.json']
 cases+=git('ls-tree','-r','--name-only',s.BASE,'src').decode().splitlines()[:1]
 paths=sorted(set(s.fixed_source())|s.DISPATCH|s.META|{s.CONTRACT,path_custody}|set(cases));bodies=blobs(actor,paths);s.validate(now,bodies.__getitem__);refused=[]
 def bad(name,changes):
  altered=dict(now);read=dict(bodies)
  for path,body in changes.items():read[path]=body;altered[path]=s.blob_entry(body)
  try:s.validate(altered,read.__getitem__)
  except (AssertionError,ValueError):refused.append(name)
  else:raise AssertionError(('Accepted corrupted composed110 source or scientific role',name))
 for p in cases:bad('literal-source:'+p,{p:bodies[p]+b'\n! changed\n'})
 for p in sorted(s.DISPATCH):
  for i,chunk in enumerate(s.insertions()[p]):bad('removed-new-dispatch:'+p+':'+str(i),{p:bodies[p].replace(chunk.encode(),b'',1)})
  bad('changed-old-dispatch:'+p,{p:bodies[p]+b'\n# changed old body\n'})
 status=json.loads(bodies[path_status])
 for key,value in status.items():
  if isinstance(value,dict):continue
  q=copy.deepcopy(status)
  if type(value) is bool:q[key]=not value
  elif type(value) is int:q[key]=value+1
  elif type(value) is float:q[key]=value+1
  else:q[key]='UNQUALIFIED_CHANGED_IDENTITY_OR_ROLE'
  bad('status:'+key,{path_status:json.dumps(q).encode()})
 for key in ['three_judgments']:
  q=copy.deepcopy(status);q[key]['scientific_equivalence']='PASS';bad('nested-global-scientific-promotion:'+key,{path_status:json.dumps(q).encode()})
 q=copy.deepcopy(status);q['uncontracted_global_scientific_PASS']=True;bad('uncontracted-global-promotion',{path_status:json.dumps(q).encode()})
 q=copy.deepcopy(status);q['actual_private_managed_refusals']=True;bad('Boolean-not-observed-callback-prefix-count',{path_status:json.dumps(q).encode()})
 p='app/soil_energy08/water_acceptance.py';changed=bodies[p].replace(b'> 1d-13',b'> 1d-8');assert changed!=bodies[p];c=json.loads(bodies[s.CONTRACT]);c['fixed_source_sha256'][p]=s.H(changed);bad('coherent-water-budget-and-source-hash-forgery',{p:changed,s.CONTRACT:json.dumps(c).encode()})
 p='tests/nomacro_science106/ledger.py';changed=bodies[p].replace(b"D('1e-12')",b"D('1e-6')");assert changed!=bodies[p];c=json.loads(bodies[s.CONTRACT]);c['fixed_source_sha256'][p]=s.H(changed);bad('coherent-independent-mass-budget-forgery',{p:changed,s.CONTRACT:json.dumps(c).encode()})
 p='app/soil_energy105/bridge_source.py';changed=bodies[p].replace(b'call put_b1_private105(private_before105,private_status105)',b'! omitted private restore');assert changed!=bodies[p];c=json.loads(bodies[s.CONTRACT]);c['fixed_source_sha256'][p]=s.H(changed);bad('coherent-private-restore-and-source-hash-forgery',{p:changed,s.CONTRACT:json.dumps(c).encode()})
 p='tests/nomacro_science106/ledger.py';changed=bodies[p].replace(b"D('1e-9')",b"D('1e-6')");assert changed!=bodies[p];c=json.loads(bodies[s.CONTRACT]);c['fixed_source_sha256'][p]=s.H(changed);bad('coherent-fixed-energy-prefix-budget-forgery',{p:changed,s.CONTRACT:json.dumps(c).encode()})
 p='tests/nomacro_science106/activity.py';changed=bodies[p].replace(b'all_original_gross_rain_volumes_zero=Rsum==Isum==0',b'all_original_gross_rain_volumes_zero=True');assert changed!=bodies[p];c=json.loads(bodies[s.CONTRACT]);c['fixed_source_sha256'][p]=s.H(changed);bad('coherent-unconditional-zero-rain-NA-forgery',{p:changed,s.CONTRACT:json.dumps(c).encode()})
 p='app/soil_energy107/bridge_source.py';changed=bodies[p].replace(b'call put_b1_private105(private_before107,private_status107)',b'! omitted finite-canopy private restore');assert changed!=bodies[p];c=json.loads(bodies[s.CONTRACT]);c['fixed_source_sha256'][p]=s.H(changed);bad('coherent-finite-canopy-private-restore-forgery',{p:changed,s.CONTRACT:json.dumps(c).encode()})
 p='tests/nomacro_science110/fresh.py';changed=bodies[p].replace(b'book=warm_audit(directory)',b'book=dict()');assert changed!=bodies[p];c=json.loads(bodies[s.CONTRACT]);c['fixed_source_sha256'][p]=s.H(changed);bad('coherent-local-cell-auditor-omission-and-hash-forgery',{p:changed,s.CONTRACT:json.dumps(c).encode()})
 p='app/soil_energy110/bridge_source.py';changed=bodies[p].replace(b'call put_b1_private105(private_before110,private_status110)',b'! omitted instantaneous private restore');assert changed!=bodies[p];c=json.loads(bodies[s.CONTRACT]);c['fixed_source_sha256'][p]=s.H(changed);bad('coherent-instantaneous-private-restore-forgery',{p:changed,s.CONTRACT:json.dumps(c).encode()})
 p='tests/nomacro_science110/views.py';changed=bodies[p].replace(b"assert H(raw)==pin['sha256'] and len(raw)==pin['bytes']",b'assert True');assert changed!=bodies[p];c=json.loads(bodies[s.CONTRACT]);c['fixed_source_sha256'][p]=s.H(changed);bad('coherent-view-part-custody-omission',{p:changed,s.CONTRACT:json.dumps(c).encode()})
 p='tests/nomacro_science110/ledger.py';changed=bodies[p].replace(b"D('1e-12')",b"D('1e-6')");assert changed!=bodies[p];c=json.loads(bodies[s.CONTRACT]);c['fixed_source_sha256'][p]=s.H(changed);bad('coherent-instantaneous-prefix-mass-budget-forgery',{p:changed,s.CONTRACT:json.dumps(c).encode()})
 q=copy.deepcopy(s.expected_custody());q['selected110']['parts'][0]['sha256']='0'*64;c=json.loads(bodies[s.CONTRACT]);c['scientific_custody']=q;bad('coherent-scientific-view-byte-part-forgery',{path_custody:json.dumps(q).encode(),s.CONTRACT:json.dumps(c).encode()})
 for field,value in [('sha256','0'*64),('canonical_admitted',1),('whole_SWAP_energy_qualified',0)]:
  q=copy.deepcopy(s.expected_custody());q['selected110'][field]=value;c=json.loads(bodies[s.CONTRACT]);c['scientific_custody']=q;bad('coherent-native-custody-or-type-forgery:'+field,{path_custody:json.dumps(q).encode(),s.CONTRACT:json.dumps(c).encode()})
 for p in ['integration/nomacro-science110/CANONICAL_ADMISSION_RECEIPT.json','integration/nomacro-science110/CI_CUSTODY.json']:
  bad('premature-admission:'+p,{p:json.dumps(dict(stage='CANONICAL_ADMITTED',whole_SWAP_energy_qualified=True)).encode()});q=s.pending_receipt();q['root_task_active']=1;bad('receipt-Boolean-not-integer:'+p,{p:json.dumps(q).encode()})
 bad('uncontracted-recovery-promotion',{'integration/nomacro-science110/RECOVERY.md':b'GENERAL_SCIENTIFIC_EQUIVALENCE_PASS\n'})
 assert len(refused)==len(set(refused));assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');r=dict(status='CURRENT110_COHERENT_SOURCE_CUSTODY_TYPE_FAILURE_ROLE_AND_PREMATURE_PROMOTION_CONTROLS_PASS',actual_head=actor,count=len(refused),refused=refused,source_and_raw_bytes_unchanged=True,Git_objects_written=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 if output is not None:output.write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps(dict(status=r['status'],count=r['count'])));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path);controls(p.parse_args().output)
