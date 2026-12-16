"""Coherent scientific-source, private-state, custody and promotion attacks."""
import argparse,copy,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git,blobs
from tests.nomacro_science116 import current_scope as s

def controls(output=None):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');now=s.tree(actor);paths=sorted(set(s.fixed_source())|s.DISPATCH|s.META|{s.CONTRACT,'integration/nomacro-science116/CURRENT_CUSTODY_V1.json'});bodies=blobs(actor,paths);s.validate(now,bodies.__getitem__);refused=[]
 def bad(name,changes,addition=None):
  n=dict(now);b=dict(bodies)
  for p,body in changes.items():n[p]=s.blob_entry(body);b[p]=body
  if addition:p,body=addition;n[p]=s.blob_entry(body);b[p]=body
  try:s.validate(n,b.__getitem__)
  except (AssertionError,KeyError):refused.append(name)
  else:raise AssertionError(('Accepted invalid scientific source/role',name))
 def coherent(path,old,new,name):
  changed=bodies[path].replace(old,new);assert changed!=bodies[path];c=json.loads(bodies[s.CONTRACT]);c['fixed_source_sha256'][path]=s.H(changed);bad('coherent-'+name,{path:changed,s.CONTRACT:json.dumps(c).encode()})
 for p in sorted(s.fixed_source()):
  changed=bodies[p]+b'\nUNQUALIFIED_COHERENT_SOURCE_CHANGE\n';c=json.loads(bodies[s.CONTRACT]);c['fixed_source_sha256'][p]=s.H(changed);bad('coherent-source-hash-forgery:'+p,{p:changed,s.CONTRACT:json.dumps(c).encode()})
 for old,new,name in [(b"D('1e-9')",b"D('1e-6')",'loosen-inherited-fixed-prefix-gate'),(b'observed_external=-independent',b'observed_external=independent','reverse-inherited-physical-export'),(b'origin=initial+',b'origin=stock-net+','hide-inherited-initial-stock')]:coherent('tests/nomacro_science111/ledger.py',old,new,name)
 coherent('tests/nomacro_science113/inspect.py',b"before==read(path+'/PRIVATE_AFTER_REFUSAL.bin')",b'True','omit-private-before-after-check')
 coherent('tests/nomacro_science113/inspect.py',b"h[4]==8 and h[5]==34",b"h[4]>=0 and h[5]>=0",'omit-allocated-extent-check')
 coherent('tests/nomacro_science113/inspect.py',b'b!=reader(target)',b'True','omit-actual-missing-restore-witness')
 coherent('tests/nomacro_science113/fresh_native.py',b"H(read(key))==sha",b'True','omit-prelink-input-object-binding')
 coherent('tests/nomacro_science113/fresh_native.py',b"H(read(key))==event['executable_sha256']",b'True','omit-actual-executed-binary-binding')
 coherent('tests/nomacro_science113/evidence.py',b"fresh=inspect_native(z.read,custody['actual_source'],host,pins)",b"fresh=before['hosts'][host]",'replace-independent-native-read-by-expected-report')
 coherent('tests/nomacro_science112/custody.py',b"assert len(raw)==pin['bytes'] and H(raw)==pin['sha256']",b'assert True','omit-inherited-actual-Git-byte-part-check')
 coherent('app/soil_energy112/bridge_source.py',b'call put_b1_private105',b'call skip_private_restore112','omit-inherited-production-private-restore')
 coherent('tests/nomacro_science114/audit.py',b"not re.search(r'\\b(theta|thetm1|heacap|latent|ice_mass|heat)\\b',frozen)",b'True','reinterpret-hydraulic-reduction-as-ice')
 coherent('tests/nomacro_science115/inspect_matrix.py',b"assert all(exact)",b"assert True",'omit-actual-original-bitwise-Newton-reconstruction')
 coherent('tests/nomacro_science115/inspect_current.py',b"assert last['censored'] and last['returncode'] is None",b'assert True','promote-current-censor-to-completion')
 coherent('tests/nomacro_science115/inspect_current.py',b"assert abs(delta)<D('1e-18')",b"assert True",'omit-independent-boundary-telescoping')
 coherent('tests/nomacro_science115/retained_current.py',b"assert source==a.read('actual-current-source-emission/headcalc.f90')",b'assert True','omit-complete-current-parent-inverse')
 coherent('tests/nomacro_science115/evidence.py',b"assert normalize(now)==normalize(before)",b'assert True','replace-original-independent-cause-by-claim')
 coherent('tests/nomacro_science116/evidence.py',b'fresh=inspect(z.read,head,host)',b"fresh=original['hosts'][host]",'replace-independent-current-native-read-by-expected-report')
 status='integration/nomacro-science116/STATUS.json'
 for field,value in [('whole_SWAP_energy_qualified',True),('historical_scientific_equivalence','PASS'),('production_default_B1_patch_selected',True),('production_default_E26_modified',True),('selected_new_physical_model',True),('current_strict_completed_day_prefix',True),('current_full_period_censored',False),('current_day9_independent_mass_decompositions',0),('new_B1_physical_correction_justified',True),('excluded_pair_actual_selections',1),('root_task_active',1)]:
  q=json.loads(bodies[status]);q[field]=value;bad('scientific-fact-role-type-or-promotion:'+field,{status:json.dumps(q).encode()})
 custody='integration/nomacro-science116/CURRENT_CUSTODY_V1.json'
 for key in ['unchanged_science115_code_admission','unchanged_science115_metadata_admission','local_actual_coupled_recovery116','native_actual_coupled_recovery116']:
  for field,value in [('sha256','0'*64),('data','0'*40),('bytes',True)]:
   q=copy.deepcopy(s.expected_custody());q[key][field]=value;c=json.loads(bodies[s.CONTRACT]);c['scientific_custody']=q;bad('coherent-custody:'+key+':'+field,{custody:json.dumps(q).encode(),s.CONTRACT:json.dumps(c).encode()})
 for p in sorted(s.DISPATCH):bad('changed-prior-dispatch:'+p,{p:bodies[p]+b'\n# FOREIGN_SOURCE_OWNER\n'})
 for p in ['tests/nomacro_science115/verify.py','tests/nomacro_science113/verify.py']:
  original=git('show',s.BASE+':'+p);bad('project-old-sealed-owner:'+p,{p:original+b'\n# NEW_HEAD_PROJECTION\n'})
 for p in ['integration/nomacro-science116/CANONICAL_ADMISSION_RECEIPT.json','integration/nomacro-science116/CI_CUSTODY.json']:
  bad('premature-admission:'+p,{p:json.dumps(dict(stage='CANONICAL_ADMITTED',whole_SWAP_energy_qualified=True)).encode()});q=s.pending_receipt();q['root_task_active']=1;bad('receipt-Boolean-not-integer:'+p,{p:json.dumps(q).encode()})
 bad('uncontracted-recovery-promotion',{'integration/nomacro-science116/RECOVERY.md':b'GENERAL_SCIENTIFIC_EQUIVALENCE_PASS\n'});bad('uncontracted-new-model',{},('tests/nomacro_science115/foreign.f90',b'changed'))
 assert len(refused)==len(set(refused));assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 r=dict(status='CURRENT116_COHERENT_SOURCE_CUSTODY_PRIVATE_STATE_TYPE_FAILURE_ROLE_AND_PREMATURE_PROMOTION_CONTROLS_PASS',actual_head=actor,count=len(refused),refused=refused,source_and_raw_bytes_unchanged=True,Git_objects_written=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 if output:output.write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps(dict(status=r['status'],count=r['count'])));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path);controls(p.parse_args().output)
