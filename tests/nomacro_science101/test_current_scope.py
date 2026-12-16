"""Coherent scientific-source, custody, role, count and promotion corruption controls."""
import argparse,copy,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git,blobs
from tests.nomacro_science101 import current_scope as s
def controls(output=None):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');now=s.tree(actor);path_status='integration/nomacro-science101/STATUS.json';path_custody='integration/nomacro-science101/CURRENT_CUSTODY_V1.json';paths=set(s.fixed_source())|s.DISPATCH|{s.CONTRACT,path_custody,path_status,'integration/nomacro-science101/CANONICAL_ADMISSION_RECEIPT.json','integration/nomacro-science101/CI_CUSTODY.json'}
 cases=['src/process/mod_soil_energy08.f90','src/process/mod_cold_root_warm_leaf89.f90','app/hybrid_water/project_window.f90','tests/nomacro_science99/verify.py','tests/nomacro_science99/read_full99.py','tests/nomacro_science100/read_profiles100.py','tests/nomacro_science100/common100.py','tests/nomacro_science101/original_heat_callback101.f90','tests/nomacro_science101/energy_math101.py','tests/nomacro_science101/read_heat101.py','tests/nomacro_science101/native_provider101.py','tests/nomacro_science101/SELECT_NATIVE101.json'];bodies=blobs(actor,sorted(paths|set(cases)));s.validate(now,bodies.__getitem__);refused=[]
 def bad(label,changes):
  altered=dict(now);read=dict(bodies)
  for p,b in changes.items():read[p]=b;altered[p]=s.blob_entry(b)
  try:s.validate(altered,read.__getitem__)
  except AssertionError:refused.append(label)
  else:raise AssertionError(('Accepted corrupted composed101 source, role or custody',label))
 for p in cases:bad('literal-source:'+p,{p:bodies[p]+b'\n! changed\n'})
 for p in sorted(s.DISPATCH):
  chunk=s.insertions()[p][0].encode();assert bodies[p].count(chunk)==1;bad('removed-new-dispatch:'+p,{p:bodies[p].replace(chunk,b'',1)});bad('changed-prior-dispatch:'+p,{p:bodies[p]+b'\n# changed prior body\n'})
 status=json.loads(bodies[path_status])
 for key,value in status.items():
  if isinstance(value,dict):continue
  q=copy.deepcopy(status)
  if type(value) is bool:q[key]=not value
  elif type(value) is int:q[key]=value+1
  elif type(value) is float:q[key]=value+1
  else:q[key]='UNQUALIFIED_CHANGED_IDENTITY_OR_ROLE'
  bad('status:'+key,{path_status:json.dumps(q).encode()})
 for key in ['three_judgments','original_failed_native_attempt']:
  q=copy.deepcopy(status)
  if key=='three_judgments':q[key]['scientific_equivalence']='PASS'
  else:q[key]['role']='QUALIFIED_NUMERICAL_PASS'
  bad('nested-scientific-role:'+key,{path_status:json.dumps(q).encode()})
 q=copy.deepcopy(status);q['selected_unequal_binary_pairs']=False;bad('Boolean-is-not-original-unequal-pair-count',{path_status:json.dumps(q).encode()})
 q=copy.deepcopy(status);q['uncontracted_global_scientific_PASS']=True;bad('uncontracted-global-promotion',{path_status:json.dumps(q).encode()})
 path='tests/nomacro_science101/energy_math101.py';changed=bodies[path].replace(b'EL,ML,TL,CW,CG',b'EL,ML,TL,CW,CG\nEL=1');assert changed!=bodies[path];c=json.loads(bodies[s.CONTRACT]);c['fixed_source_sha256'][path]=s.H(changed);bad('coherent-energy-budget-and-source-hash-forgery',{path:changed,s.CONTRACT:json.dumps(c).encode()})
 q=json.loads(bodies[path_custody]);q['native101']['sha256']='0'*64;c=json.loads(bodies[s.CONTRACT]);c['scientific_custody']=q;bad('coherent-native-custody-and-contract-forgery',{path_custody:json.dumps(q).encode(),s.CONTRACT:json.dumps(c).encode()})
 for p in ['integration/nomacro-science101/CANONICAL_ADMISSION_RECEIPT.json','integration/nomacro-science101/CI_CUSTODY.json']:bad('premature-actual-admission-receipt:'+p,{p:json.dumps(dict(stage='CANONICAL_ADMITTED',whole_SWAP_energy_qualified=True)).encode()})
 assert len(refused)==len(set(refused));assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');r=dict(status='CURRENT101_COHERENT_SOURCE_CUSTODY_FAILURE_ROLE_AND_PREMATURE_PROMOTION_CONTROLS_PASS',actual_head=actor,refused=refused,count=len(refused),source_and_raw_bytes_unchanged=True,Git_objects_written=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 if output is not None:output.write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps(dict(status=r['status'],count=r['count'])));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path);controls(p.parse_args().output)
