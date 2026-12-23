"""Coherent source, scientific promotion, difference erasure and custody controls."""
import argparse,copy,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git
from tests.nomacro_science92 import current_scope as s
def controls(output=None):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');now=s.tree(actor);paths=set(s.fixed_source())|s.DISPATCH|{s.CONTRACT,'integration/nomacro-science92/CURRENT_CUSTODY_V1.json','integration/nomacro-science92/STATUS.json'}
 cases=['src/process/mod_cold_root_warm_leaf89.f90','src/adapter/mod_reference_root_surface_energy_observer87.f90','app/hybrid_water/project_window.f90','app/hybrid_water/original_output_thermal_domain.f90','tests/nomacro_science90/verify.py','tests/nomacro_science91/verify.py','tests/nomacro_science92/native_read92.py','tests/nomacro_science92/native_build92.py','tests/nomacro_science92/energy_balance92.py','tests/nomacro_science92/native_temporal_driver92.f90']
 bodies={p:git('show',actor+':'+p) for p in paths|set(cases)};s.validate(now,bodies.__getitem__);refused=[]
 def bad(label,changes):
  altered=dict(now);read=dict(bodies)
  for p,b in changes.items():read[p]=b;altered[p]=s.blob_entry(b)
  try:s.validate(altered,read.__getitem__)
  except AssertionError:refused.append(label)
  else:raise AssertionError(('Accepted bad coherent source or role',label))
 for p in cases:bad('literal-source:'+p,{p:bodies[p]+b'\n! changed\n'})
 for p in sorted(s.DISPATCH):
  chunk=s.insertions()[p][0].encode();assert bodies[p].count(chunk)==1;bad('removed-new-dispatch:'+p,{p:bodies[p].replace(chunk,b'',1)});bad('changed-prior-dispatch:'+p,{p:bodies[p]+b'\n# changed prior body\n'})
 status_path='integration/nomacro-science92/STATUS.json';status=json.loads(bodies[status_path])
 for key in s.FALSE_FLAGS+s.TRUE_FLAGS:
  q=copy.deepcopy(status);q[key]=not q[key];bad('status:'+key,{status_path:json.dumps(q).encode()})
 for key,value in s.FACTS.items():
  q=copy.deepcopy(status);q[key]=value+1 if type(value) is int else 'UNQUALIFIED_CHANGED_IDENTITY';bad('fact:'+key,{status_path:json.dumps(q).encode()})
 for key,value in [('candidate_admitted',True),('stage','CANONICAL_ADMITTED'),('excluded_pair_actual_selections',1),('uncontracted_global_scientific_PASS',True)]:
  q=copy.deepcopy(status);q[key]=value;bad('premature-or-uncontracted-promotion:'+key,{status_path:json.dumps(q).encode()})
 path='tests/nomacro_science92/native_temporal_driver92.f90';changed=bodies[path]+b'\n! changed\n';c=json.loads(bodies[s.CONTRACT]);c['fixed_source_sha256'][path]=s.H(changed);bad('coherent-model-and-source-hash-forgery',{path:changed,s.CONTRACT:json.dumps(c).encode()})
 path='integration/nomacro-science92/CURRENT_CUSTODY_V1.json';p=json.loads(bodies[path]);p['native92']['sha256']='0'*64;c=json.loads(bodies[s.CONTRACT]);c['scientific_custody']=p;bad('coherent-native-custody-and-contract-forgery',{path:json.dumps(p).encode(),s.CONTRACT:json.dumps(c).encode()})
 assert len(refused)==len(set(refused));assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 r=dict(status='CURRENT92_COHERENT_SOURCE_CUSTODY_DIFFERENCE_AND_PREMATURE_PROMOTION_CONTROLS_PASS',actual_head=actor,refused=refused,count=len(refused),source_and_raw_bytes_unchanged=True,Git_objects_written=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 if output is not None:output.write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps(r));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path);controls(p.parse_args().output)
